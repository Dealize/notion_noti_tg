import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from notion_client import NotionClient  # noqa: E402


def test_signature_validation_fails():
    client = NotionClient(secret="secret")
    assert not client.verify_signature(b"payload", "bad")
