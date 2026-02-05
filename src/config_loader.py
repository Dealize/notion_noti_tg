from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


class ConfigLoader:
    def __init__(self, config_dir: str | Path = "config"):
        self.config_dir = Path(config_dir)

    def _read_yaml(self, name: str) -> Any:
        path = self.config_dir / name
        if not path.exists():
            raise FileNotFoundError(f"{path} does not exist")
        with path.open(encoding="utf-8") as fp:
            return yaml.safe_load(fp)

    def notions(self) -> list[dict[str, Any]]:
        data = self._read_yaml("database-schema.yaml")
        return data.get("databases", [])

    def members(self) -> list[dict[str, Any]]:
        data = self._read_yaml("team-mapping.yaml")
        return data.get("members", [])
