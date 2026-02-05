#!/usr/bin/env python3
"""
Check access to Notion databases/pages referenced by this skill.

Security:
- Reads token from env only (NOTION_API_KEY / NOTION_API_KEY_FALLBACK).
- Never prints the token.

Usage:
  export NOTION_API_KEY="ntn_..."   # do this in your shell, not in git
  export NOTION_API_KEY_FALLBACK="ntn_..."  # optional
  python3 skills/im-project-management/scripts/check_notion_access.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any, Optional

import yaml

try:
    from notion_client import Client
    from notion_client.errors import APIResponseError
except Exception as e:  # pragma: no cover
    print(f"[ERR] notion-client import failed: {e}")
    print("      Install: pip install notion-client")
    sys.exit(2)


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "config" / "database-schema.yaml"


def _load_yaml(path: Path) -> dict[str, Any]:
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}

def _get_token_pair() -> tuple[Optional[str], Optional[str]]:
    primary = os.environ.get("NOTION_API_KEY")
    fallback = os.environ.get("NOTION_API_KEY_FALLBACK")
    primary = primary.strip() if primary else None
    fallback = fallback.strip() if fallback else None
    if fallback == primary:
        fallback = None
    return primary, fallback


_FALLBACK_CODES = {"unauthorized", "restricted_resource", "object_not_found"}


def _check_db(client: Client, name: str, db_id: str) -> tuple[bool, str]:
    try:
        obj = client.databases.retrieve(database_id=db_id)
        got = (obj or {}).get("id")
        if got:
            return True, "ok"
        return False, "unexpected response (missing id)"
    except APIResponseError as e:
        # Do not print request details; keep it minimal.
        return False, f"{e.code}: {e.message}"
    except Exception as e:  # pragma: no cover
        return False, f"error: {type(e).__name__}: {e}"


def _check_page(client: Client, name: str, page_id: str) -> tuple[bool, str]:
    try:
        obj = client.pages.retrieve(page_id=page_id)
        got = (obj or {}).get("id")
        if got:
            return True, "ok"
        return False, "unexpected response (missing id)"
    except APIResponseError as e:
        return False, f"{e.code}: {e.message}"
    except Exception as e:  # pragma: no cover
        return False, f"error: {type(e).__name__}: {e}"


def main() -> int:
    primary, fallback = _get_token_pair()
    if not primary:
        print("[ERR] NOTION_API_KEY not set (or empty).")
        print("      Set it in your shell before running this script.")
        return 2

    if not SCHEMA_PATH.exists():
        print(f"[ERR] Missing schema file: {SCHEMA_PATH}")
        return 2

    cfg = _load_yaml(SCHEMA_PATH)
    client_primary = Client(auth=primary)
    client_fallback = Client(auth=fallback) if fallback else None

    any_fail = False

    dbs = cfg.get("databases") or []
    print(f"[INFO] Checking {len(dbs)} databases from {SCHEMA_PATH.relative_to(ROOT)}")
    for db in dbs:
        name = str(db.get("name") or "(unnamed)")
        db_id = db.get("id")
        if not db_id:
            print(f"[SKIP] db: {name}: missing id")
            continue
        ok, msg = _check_db(client_primary, name, str(db_id))
        if (not ok) and client_fallback and any(code in msg for code in _FALLBACK_CODES):
            ok2, msg2 = _check_db(client_fallback, name, str(db_id))
            if ok2:
                print(f"[OK] db: {name}: ok (fallback)")
            else:
                print(f"[FAIL] db: {name}: primary={msg} ; fallback={msg2}")
                any_fail = True
        else:
            status = "OK" if ok else "FAIL"
            print(f"[{status}] db: {name}: {msg}")
            any_fail = any_fail or (not ok)

    pages = cfg.get("pages") or []
    if pages:
        print(f"[INFO] Checking {len(pages)} pages from {SCHEMA_PATH.relative_to(ROOT)}")
    for page in pages:
        name = str(page.get("name") or "(unnamed)")
        page_id = page.get("id")
        if not page_id:
            print(f"[SKIP] page: {name}: missing id")
            continue
        ok, msg = _check_page(client_primary, name, str(page_id))
        if (not ok) and client_fallback and any(code in msg for code in _FALLBACK_CODES):
            ok2, msg2 = _check_page(client_fallback, name, str(page_id))
            if ok2:
                print(f"[OK] page: {name}: ok (fallback)")
            else:
                print(f"[FAIL] page: {name}: primary={msg} ; fallback={msg2}")
                any_fail = True
        else:
            status = "OK" if ok else "FAIL"
            print(f"[{status}] page: {name}: {msg}")
            any_fail = any_fail or (not ok)

    return 1 if any_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
