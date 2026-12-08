
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "database" / "dayflow.db"


def connect():
    return sqlite3.connect(DB_PATH)


def initialize():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                event_date TEXT NOT NULL,
                event_time TEXT NOT NULL,
                description TEXT DEFAULT ''
            )
        """)


def add_event(title, event_date, event_time, description):
    with connect() as conn:
        conn.execute("""
            INSERT INTO events
            (title, event_date, event_time, description)
            VALUES (?, ?, ?, ?)
        """, (
            title.strip(),
            str(event_date),
            str(event_time),
            description.strip()
        ))


def get_events():
    with connect() as conn:
        return conn.execute("""
            SELECT * FROM events
            ORDER BY event_date ASC, event_time ASC
        """).fetchall()


def get_today_events(today):
    with connect() as conn:
        return conn.execute("""
            SELECT * FROM events
            WHERE event_date = ?
            ORDER BY event_time ASC
        """, (str(today),)).fetchall()


def delete_event(event_id):
    with connect() as conn:
        conn.execute(
            "DELETE FROM events WHERE id = ?",
            (event_id,)
        )


initialize()
