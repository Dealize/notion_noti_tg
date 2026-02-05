from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse

from database import Database
from notion_client import NotionClient
from notifier import Notifier

router = APIRouter()


@dataclass
class WebhookResponse:
    status_code: int
    detail: str | None = None
    payload: dict[str, Any] | None = None


class NotionWebhookHandler:
    def __init__(self, db: Database, notion_client: NotionClient, notifier: Notifier):
        self.db = db
        self.notion_client = notion_client
        self.notifier = notifier

    def handle(self, event_id: str, payload: dict[str, Any], signature: str) -> WebhookResponse:
        body = self._serialize(payload)
        if not self.notion_client.verify_signature(body, signature):
            return WebhookResponse(status_code=401, detail="signature invalid")
        if self.is_duplicate(event_id):
            return WebhookResponse(status_code=200, detail="event ignored")
        message = self.notifier.build_message(
            database=payload.get("database", "未知"),
            title=payload.get("title", "无标题"),
            status=payload.get("status"),
            actor=payload.get("actor"),
            url=payload.get("url"),
        )
        self.db.record_event(event_id, self._extract_page(payload))
        return WebhookResponse(status_code=200, detail="notified", payload={"message": message})

    def is_duplicate(self, event_id: str) -> bool:
        return self.db.is_event_processed(event_id)

    @staticmethod
    def _serialize(payload: dict[str, Any]) -> bytes:
        return json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

    @staticmethod
    def _extract_page(payload: dict[str, Any]) -> str:
        page_id = payload.get("page_id")
        if isinstance(page_id, str):
            return page_id
        return str(payload.get("page", {}).get("id", ""))


def get_database() -> Database:
    data_dir = Path(os.getenv("DATA_DIR", "data"))
    data_dir.mkdir(parents=True, exist_ok=True)
    db_path = Path(os.getenv("APP_DB", data_dir / "app.db"))
    return Database(str(db_path))


def get_notion_client() -> NotionClient:
    secret = os.getenv("NOTION_WEBHOOK_SECRET", "")
    return NotionClient(secret=secret)


def get_notifier() -> Notifier:
    token = os.getenv("TG_BOT_TOKEN", "")
    return Notifier(token=token)


def get_webhook_handler(
    db: Database = Depends(get_database),
    client: NotionClient = Depends(get_notion_client),
    notifier: Notifier = Depends(get_notifier),
) -> NotionWebhookHandler:
    return NotionWebhookHandler(db, client, notifier)


@router.post("/webhook/notion")
async def notion_webhook(
    request: Request,
    handler: NotionWebhookHandler = Depends(get_webhook_handler),
) -> JSONResponse:
    body = await request.body()
    signature = request.headers.get("Notion-Signature", "")
    if not handler.notion_client.verify_signature(body, signature):
        raise HTTPException(status_code=401, detail="invalid signature")
    payload = await request.json()
    event_id = request.headers.get("Notion-Event-Id", str(payload.get("event_id", "")))
    response = handler.handle(event_id, payload, signature)
    return JSONResponse(content={"detail": response.detail or "ok"}, status_code=response.status_code)
