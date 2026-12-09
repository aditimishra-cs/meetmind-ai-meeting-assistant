import sqlite3
from pathlib import Path

def initialize_database(database_path: Path) -> None:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(database_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS meetings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                transcript TEXT NOT NULL,
                summary TEXT NOT NULL DEFAULT ''
            )
            """
        )

def save_meeting(database_path: Path, *, title: str, transcript: str, summary: str) -> int:
    with sqlite3.connect(database_path) as connection:
        cursor = connection.execute(
            "INSERT INTO meetings (title, transcript, summary) VALUES (?, ?, ?)",
            (title, transcript, summary),
        )
        return int(cursor.lastrowid)

def get_meetings(database_path: Path) -> list[dict]:
    with sqlite3.connect(database_path) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            "SELECT id, title, date, transcript, summary FROM meetings ORDER BY date DESC, id DESC"
        ).fetchall()
    return [dict(row) for row in rows]

def get_meeting(database_path: Path, meeting_id: int) -> dict | None:
    with sqlite3.connect(database_path) as connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            "SELECT id, title, date, transcript, summary FROM meetings WHERE id = ?",
            (meeting_id,),
        ).fetchone()
    return dict(row) if row else None
