from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class NotificationPayload:
    database: str
    title: str
    status: str | None = None
    actor: str | None = None
    url: str | None = None

    def lines(self) -> list[str]:
        lines = [
            f"数据库：{self.database}",
            f"标题：{self.title}",
        ]
        if self.status:
            lines.append(f"状态：{self.status}")
        if self.actor:
            lines.append(f"操作人：{self.actor}")
        if self.url:
            lines.append(f"链接：{self.url}")
        return lines


class Notifier:
    def __init__(self, token: str):
        self.token = token

    @staticmethod
    def build_message(**kwargs: Any) -> str:
        payload = NotificationPayload(
            database=kwargs.get("database", "未知"),
            title=kwargs.get("title", "无标题"),
            status=kwargs.get("status"),
            actor=kwargs.get("actor"),
            url=kwargs.get("url"),
        )
        return "\n".join(payload.lines())
