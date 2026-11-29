import os
import sqlite3
from pathlib import Path


def _database_path() -> Path:
    data_dir = Path(os.getenv("ULTRA_DATA_DIR", Path(__file__).resolve().parent / "data"))
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir / "ultra.sqlite3"


def _connect():
    connection = sqlite3.connect(_database_path(), timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute(
        """CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            due_at TEXT,
            priority TEXT NOT NULL DEFAULT 'normal',
            completed INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )"""
    )
    return connection


def get_tasks():
    with _connect() as connection:
        rows = connection.execute(
            "SELECT id, title, due_at, priority, completed, created_at FROM tasks ORDER BY completed, id DESC"
        ).fetchall()
        return [dict(row) for row in rows]


def add_task(task: dict):
    with _connect() as connection:
        cursor = connection.execute(
            "INSERT INTO tasks (title, due_at, priority) VALUES (?, ?, ?)",
            (task["title"].strip(), task.get("due_at"), task.get("priority", "normal")),
        )
        row = connection.execute(
            "SELECT id, title, due_at, priority, completed, created_at FROM tasks WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()
        return dict(row)


def complete_task(task_id: int):
    with _connect() as connection:
        connection.execute("UPDATE tasks SET completed = 1 WHERE id = ?", (task_id,))
        row = connection.execute(
            "SELECT id, title, due_at, priority, completed, created_at FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()
        return dict(row) if row else None
