from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from config_loader import ConfigLoader  # noqa: E402


@dataclass
class DatabaseSchema:
    id: str
    name: str
    purpose: str | None
    properties: dict[str, dict[str, str | None]]


class ImProjectManagementImporter:
    def __init__(self, config_dir: str | Path = "im-project-management/config"):
        self.loader = ConfigLoader(config_dir)

    def databases(self) -> list[DatabaseSchema]:
        raw = self.loader.notions()
        return [
            DatabaseSchema(
                id=db.get("id"),
                name=db.get("name", ""),
                purpose=db.get("purpose"),
                properties=db.get("properties", {}),
            )
            for db in raw
        ]

    def members(self) -> list[dict[str, str | None]]:
        return self.loader.members()
