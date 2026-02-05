import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from bot import BotHandler  # noqa: E402
from database import Database  # noqa: E402


def test_start_flow_records_user(tmp_path):
    db_path = tmp_path / "app.db"
    db = Database(str(db_path))
    handler = BotHandler(db)
    response = handler.handle_start(123, "door@example.com")
    assert "绑定成功" in response
