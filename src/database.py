from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable, Sequence, Any


class Database:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.conn = sqlite3.connect(self.path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row

    def ensure_tables(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                tg_id INTEGER UNIQUE NOT NULL,
                tg_username TEXT,
                notion_email TEXT NOT NULL,
                notion_user_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sent_events (
                id INTEGER PRIMARY KEY,
                event_id TEXT UNIQUE NOT NULL,
                page_id TEXT NOT NULL,
                sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        self.conn.commit()

    def fetch(self, sql: str, params: Sequence[Any] | None = None) -> list[sqlite3.Row]:
        cursor = self.conn.cursor()
        cursor.execute(sql, params or ())
        return cursor.fetchall()

    def upsert_user(self, tg_id: int, notion_email: str, notion_user_id: str | None = None) -> None:
        self.conn.execute(
            """
            INSERT INTO users (tg_id, notion_email, notion_user_id)
            VALUES (?, ?, ?)
            ON CONFLICT(tg_id) DO UPDATE SET
                notion_email=excluded.notion_email,
                notion_user_id=excluded.notion_user_id
            """,
            (tg_id, notion_email, notion_user_id),
        )
        self.conn.commit()

    def is_event_processed(self, event_id: str) -> bool:
        row = self.conn.execute("SELECT 1 FROM sent_events WHERE event_id = ?", (event_id,)).fetchone()
        return row is not None

    def record_event(self, event_id: str, page_id: str) -> None:
        self.conn.execute(
            "INSERT OR IGNORE INTO sent_events (event_id, page_id) VALUES (?, ?)",
            (event_id, page_id),
        )
        self.conn.commit()
