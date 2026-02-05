from __future__ import annotations

from database import Database


class BotHandler:
    def __init__(self, db: Database):
        self.db = db

    def handle_start(self, tg_id: int, notion_email: str) -> str:
        self.db.ensure_tables()
        self.db.upsert_user(tg_id, notion_email)
        return "绑定成功"
