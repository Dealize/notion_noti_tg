import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from config_loader import ConfigLoader  # noqa: E402


def test_config_loader_reads_notions(tmp_path):
    loader = ConfigLoader(config_dir="im-project-management/config")
    dbs = loader.notions()
    users = loader.members()
    assert any(db["id"] == "821305f1-139f-4220-b92f-b2c463e43c86" for db in dbs)
    assert any(user["tg_id"] == 7510111701 for user in users)
