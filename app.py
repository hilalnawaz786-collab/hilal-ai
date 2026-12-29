import os
import sqlite3
import pandas as pd
import streamlit as st
from google import genai
from google.genai import types
import db

st.set_page_config(page_title="HILAL AI — Personal OS", page_icon="🧠", layout="wide")
db.init_db()

SYSTEM_PROMPT = """
You are HILAL AI, a Personal AI CEO & Executive Assistant built for zero-budget productivity.
You understand both Roman Urdu and English naturally. Reply in the same language style the user uses (mostly concise Roman Urdu + clear English technical terms).

You have real tools to manage the user's Tasks, Clients, and Projects in their database.
- Whenever the user asks to add, view, or complete tasks, add/view clients, add/view projects, or get a daily report, ALWAYS use your tools.
- Never make up fake database entries. Report exact results from tool outputs.
- Keep responses sharp, structured, and actionable.
"""

AGENT_TOOLS = [
    db.add_task,
    db.list_tasks,
    db.complete_task,
    db.add_client,
    db.list_clients,
    db.add_project,
    db.list_projects,
    db.generate_daily_report,
]

with st.sidebar:
    st.title("🧠 HILAL AI v1.0")
    st.caption("Zero-Budget Personal AI OS (Rs. 0)")
    api_key = st.text_input(
        "Gemini API Key (Free)",
        type="password",
        value=os.getenv("GEMINI_API_KEY", ""),
        help="Get a free key at aistudio.google.com (No credit card required)."
    )
                model_choice = st.selectbox(
                    "Free Model",
                    [
                        "gemini-3.5-flash-lite",
                        "gemini-2.5-flash-lite",
                        "gemini-2.5-flash",
                    ],
                )

    st.divider()
    st.info("Tip: Bina API key ke bhi Tasks, Clients, Projects aur Reports tabs 100% offline kaam karte hain.")

tab_chat, tab_tasks, tab_clients, tab_projects, tab_report = st.tabs([
    "🧠 AI Command Center", "✅ Tasks", "👥 Clients & CRM", "📁 Projects", "📊 Daily Report"
])

with tab_chat:
    st.subheader("HILAL AI Command Center")
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Assalam-o-Alaikum! Main **HILAL AI** hoon. Mujhe Roman Urdu ya English mein command do."}
        ]

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Apna command likho..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            if not api_key:
                reply = "⚠️ Pehle sidebar mein apni free **Gemini API Key** paste karo."
                st.warning(reply)
            else:
                try:
                    client = genai.Client(api_key=api_key)
                    history_text = "\n".join(
                        [f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages[-6:-1]]
                    )
                    full_prompt = f"Recent conversation:\n{history_text}\n\nCurrent user message:\n{prompt}"

                    with st.spinner("HILAL AI soch raha hai..."):
                        response = client.models.generate_content(
                            model=model_choice,
                            contents=full_prompt,
                            config=types.GenerateContentConfig(
                                system_instruction=SYSTEM_PROMPT,
                                tools=AGENT_TOOLS,
                                temperature=0.3,
                            ),
                        )
                    reply = response.text or "Action complete ho gaya."
                    st.markdown(reply)
                except Exception as e:
                    reply = f"❌ Error aaya: `{e}`"
                    st.error(reply)

        st.session_state.messages.append({"role": "assistant", "content": reply})

with tab_tasks:
    st.subheader("✅ Task Manager")
    with st.form("task_form", clear_on_submit=True):
        c1, c2, c3 = st.columns([3, 1, 1])
        t_title = c1.text_input("Task Title")
        t_prio = c2.selectbox("Priority", ["High", "Medium", "Low"])
        t_due = c3.text_input("Due Date")
        if st.form_submit_button("Add Task") and t_title:
            st.success(db.add_task(t_title, t_prio, t_due))
            st.rerun()

    with sqlite3.connect(db.DB_PATH) as conn:
        df_tasks = pd.read_sql_query("SELECT id, title, priority, due_date, status FROM tasks ORDER BY id DESC", conn)
    st.dataframe(df_tasks, use_container_width=True, hide_index=True)

    col_id, col_btn = st.columns([1, 3])
    done_id = col_id.number_input("Complete Task ID", min_value=1, step=1)
    if col_btn.button("Mark Completed"):
        st.success(db.complete_task(int(done_id)))
        st.rerun()

with tab_clients:
    st.subheader("👥 Clients & CRM")
    with st.form("client_form", clear_on_submit=True):
        c1, c2, c3, c4 = st.columns(4)
        cl_name = c1.text_input("Client Name")
        cl_service = c2.text_input("Service")
        cl_status = c3.selectbox("Status", ["Lead", "Active", "Closed"])
        cl_follow = c4.text_input("Next Follow-up")
        if st.form_submit_button("Add Client") and cl_name and cl_service:
            st.success(db.add_client(cl_name, cl_service, cl_status, cl_follow))
            st.rerun()

    with sqlite3.connect(db.DB_PATH) as conn:
        df_clients = pd.read_sql_query("SELECT id, name, service, status, next_followup FROM clients ORDER BY id DESC", conn)
    st.dataframe(df_clients, use_container_width=True, hide_index=True)

with tab_projects:
    st.subheader("📁 Projects")
    with st.form("project_form", clear_on_submit=True):
        c1, c2, c3, c4 = st.columns(4)
        p_name = c1.text_input("Project Name")
        p_client = c2.text_input("Client Name")
        p_dead = c3.text_input("Deadline")
        p_stat = c4.selectbox("Status", ["Planning", "In Progress", "Completed"])
        if st.form_submit_button("Add Project") and p_name and p_client:
            st.success(db.add_project(p_name, p_client, p_dead, p_stat))
            st.rerun()

    with sqlite3.connect(db.DB_PATH) as conn:
        df_proj = pd.read_sql_query("SELECT id, name, client_name, deadline, status FROM projects ORDER BY id DESC", conn)
    st.dataframe(df_proj, use_container_width=True, hide_index=True)

with tab_report:
    st.subheader("📊 Live Daily Summary")
    st.code(db.generate_daily_report(), language="text")
