from google import genai

FALLBACK_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash-lite",
    "gemini-2.5-flash",
]

AGENT_PROFILES = {
    "ops": "Tum Ops Agent ho. Sirf tasks, priorities aur daily reports par focus karo.",
    "crm": "Tum CRM Agent ho. Sirf clients, leads aur projects ke next steps do.",
    "growth": "Tum Growth Agent ho. Short hooks, SEO titles, aur e-commerce ideas do.",
}


def route_agents(prompt: str) -> list[str]:
    text = (prompt or "").lower()
    selected = []
    if any(k in text for k in ["task", "plan", "report", "todo", "aaj"]):
        selected.append("ops")
    if any(k in text for k in ["client", "crm", "project", "lead"]):
        selected.append("crm")
    if any(k in text for k in ["seo", "ad", "hook", "store", "product", "content"]):
        selected.append("growth")
    return selected or ["ops", "growth"]


def run_agent_with_fallback(api_key: str, preferred_model: str, prompt: str, db_context: str = "") -> tuple[str, str]:
    client = genai.Client(api_key=api_key)
    agents = route_agents(prompt)
    roles_text = "\n".join(f"- {name}: {AGENT_PROFILES[name]}" for name in agents)

    full_prompt = (
        "Tum HILAL AI Ultimate Multi-Agent Supervisor ho. Roman Urdu mein crisp jawab do.\n"
        f"Active Agents:\n{roles_text}\n\n"
        f"Live DB Context:\n{db_context}\n\n"
        f"User Command:\n{prompt}"
    )

    models = [preferred_model] + [m for m in FALLBACK_MODELS if m != preferred_model]
    last_err = None

    for model in models:
        try:
            res = client.models.generate_content(model=model, contents=full_prompt)
            return res.text or "Koi response nahi aaya.", model
        except Exception as e:
            last_err = e
            continue

    raise RuntimeError(f"Sab models fail ho gaye: {last_err}")
