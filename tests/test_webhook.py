import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from database import Database  # noqa: E402
from notion_client import NotionClient  # noqa: E402
from notifier import Notifier  # noqa: E402
from webhook import NotionWebhookHandler  # noqa: E402


def test_webhook_dedup(tmp_path):
    db = Database(str(tmp_path / "app.db"))
    client = NotionClient(secret="secret")
    notifier = Notifier(token="token")
    handler = NotionWebhookHandler(db, client, notifier)
    response = handler.handle(event_id="evt", payload={}, signature="bad")
    assert response.status_code == 401
