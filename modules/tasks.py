
import sqlite3
from pathlib import Path
from datetime import date

DB_PATH = Path(__file__).resolve().parents[1] / "database" / "dayflow.db"


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def initialize():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                due_date TEXT NOT NULL,
                priority TEXT DEFAULT 'Medium',
                status TEXT DEFAULT 'Pending',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


def add_task(title, description, due_date, priority):
    with connect() as conn:
        conn.execute("""
            INSERT INTO tasks
            (title, description, due_date, priority)
            VALUES (?, ?, ?, ?)
        """, (
            title.strip(),
            description.strip(),
            str(due_date),
            priority
        ))


def get_tasks():
    with connect() as conn:
        return conn.execute("""
            SELECT * FROM tasks ORDER BY due_date ASC, id DESC
        """).fetchall()


def complete_task(task_id):
    with connect() as conn:
        conn.execute("""
            UPDATE tasks SET status = 'Completed'
            WHERE id = ?
        """, (task_id,))


def delete_task(task_id):
    with connect() as conn:
        conn.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )


def update_task(task_id, title, description, due_date, priority):
    with connect() as conn:
        conn.execute("""
            UPDATE tasks
            SET title = ?, description = ?,
                due_date = ?, priority = ?
            WHERE id = ?
        """, (
            title.strip(),
            description.strip(),
            str(due_date),
            priority,
            task_id
        ))



def get_task_statistics():
    tasks = get_tasks()
    today = str(date.today())

    total = len(tasks)
    completed = sum(t[5] == "Completed" for t in tasks)
    pending = total - completed

    overdue = sum(
        t[3] < today and t[5] == "Pending"
        for t in tasks
    )

    due_today = sum(
        t[3] == today and t[5] == "Pending"
        for t in tasks
    )

    return {
        "total": total,
        "completed": completed,
        "pending": pending,
        "overdue": overdue,
        "due_today": due_today
    }



initialize()
