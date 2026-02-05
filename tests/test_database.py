import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from database import Database  # noqa: E402


def test_database_ensure_tables_creates_tables(tmp_path):
    db_path = tmp_path / "app.db"
    db = Database(str(db_path))
    db.ensure_tables()
    tables = db.fetch("SELECT name FROM sqlite_master WHERE type='table'")
    assert {row[0] for row in tables} >= {"users", "sent_events"}
