import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from notifier import Notifier  # noqa: E402


def test_build_message():
    msg = Notifier.build_message(database="BugList", title="Bug", status="开发中", actor="storm")
    assert "BugList" in msg and "storm" in msg
