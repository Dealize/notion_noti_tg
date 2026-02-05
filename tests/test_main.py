import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from main import create_app  # noqa: E402


def test_app_includes_routes():
    app = create_app()
    paths = {route.path for route in app.routes}
    assert "/webhook/notion" in paths
