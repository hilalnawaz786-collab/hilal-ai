import sqlite3
from datetime import datetime

DB_PATH = "hilal_ai.db"

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                priority TEXT DEFAULT 'Medium',
                due_date TEXT DEFAULT '',
                status TEXT DEFAULT 'Pending',
                created_at TEXT
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS clients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                service TEXT NOT NULL,
                status TEXT DEFAULT 'Lead',
                next_followup TEXT DEFAULT '',
                created_at TEXT
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                client_name TEXT NOT NULL,
                deadline TEXT DEFAULT '',
                status TEXT DEFAULT 'In Progress',
                created_at TEXT
            )
        """)
        conn.commit()

def add_task(title: str, priority: str = "Medium", due_date: str = "") -> str:
    """Adds a new task to the HILAL AI task manager."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO tasks (title, priority, due_date, status, created_at) VALUES (?, ?, ?, 'Pending', ?)",
            (title, priority, due_date, datetime.now().strftime("%Y-%m-%d %H:%M"))
        )
        conn.commit()
    return f"Task added: '{title}' (Priority: {priority}, Due: {due_date or 'Not set'})."

def list_tasks(status: str = "Pending") -> str:
    """Lists tasks filtered by status (Pending, Completed, or All)."""
    with sqlite3.connect(DB_PATH) as conn:
        if status == "All":
            rows = conn.execute("SELECT id, title, priority, due_date, status FROM tasks ORDER BY id DESC").fetchall()
        else:
            rows = conn.execute("SELECT id, title, priority, due_date, status FROM tasks WHERE status = ? ORDER BY id DESC", (status,)).fetchall()
    if not rows:
        return f"No {status.lower()} tasks found."
    return "\n".join([f"[#{r[0]}] {r[1]} | Priority: {r[2]} | Due: {r[3] or '-'} | Status: {r[4]}" for r in rows])

def complete_task(task_id: int) -> str:
    """Marks a task as Completed using its numeric ID."""
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute("UPDATE tasks SET status = 'Completed' WHERE id = ?", (task_id,))
        conn.commit()
    if cur.rowcount == 0:
        return f"Task #{task_id} not found."
    return f"Task #{task_id} marked as Completed."

def add_client(name: str, service: str, status: str = "Lead", next_followup: str = "") -> str:
    """Adds a new client or lead to the CRM."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO clients (name, service, status, next_followup, created_at) VALUES (?, ?, ?, ?, ?)",
            (name, service, status, next_followup, datetime.now().strftime("%Y-%m-%d %H:%M"))
        )
        conn.commit()
    return f"Client added: {name} ({service}) - Status: {status}, Follow-up: {next_followup or 'Not set'}."

def list_clients() -> str:
    """Returns all clients in the CRM."""
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute("SELECT id, name, service, status, next_followup FROM clients ORDER BY id DESC").fetchall()
    if not rows:
        return "No clients found in database."
    return "\n".join([f"[#{r[0]}] {r[1]} | Service: {r[2]} | Status: {r[3]} | Follow-up: {r[4] or '-'}" for r in rows])

def add_project(name: str, client_name: str, deadline: str = "", status: str = "In Progress") -> str:
    """Adds a new project linked to a client."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO projects (name, client_name, deadline, status, created_at) VALUES (?, ?, ?, ?, ?)",
            (name, client_name, deadline, status, datetime.now().strftime("%Y-%m-%d %H:%M"))
        )
        conn.commit()
    return f"Project added: '{name}' for {client_name} (Deadline: {deadline or 'Not set'}, Status: {status})."

def list_projects() -> str:
    """Returns all projects."""
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute("SELECT id, name, client_name, deadline, status FROM projects ORDER BY id DESC").fetchall()
    if not rows:
        return "No projects found."
    return "\n".join([f"[#{r[0]}] {r[1]} | Client: {r[2]} | Deadline: {r[3] or '-'} | Status: {r[4]}" for r in rows])

def generate_daily_report() -> str:
    """Generates a summary report of pending tasks, clients, and active projects."""
    tasks = list_tasks("Pending")
    clients = list_clients()
    projects = list_projects()
    return f"=== PENDING TASKS ===\n{tasks}\n\n=== CLIENTS ===\n{clients}\n\n=== PROJECTS ===\n{projects}"
