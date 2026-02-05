#!/usr/bin/env bash
set -euo pipefail

# Run notion-cli with NOTION_API_KEY from environment; if it fails due to
# permission/visibility errors, retry once with NOTION_API_KEY_FALLBACK.
#
# Usage:
#   export NOTION_API_KEY="ntn_..."
#   export NOTION_API_KEY_FALLBACK="ntn_..."   # optional
#   skills/im-project-management/scripts/notion_cli_fallback.sh db get <db_id>

if [[ $# -lt 1 ]]; then
  echo "usage: $0 <notion-cli args...>" >&2
  exit 2
fi

if [[ -z "${NOTION_API_KEY:-}" ]]; then
  echo "[ERR] NOTION_API_KEY is not set" >&2
  exit 2
fi

run_once() {
  local token="$1"
  shift
  # Ensure we don't leak the token in the process list by using env var only.
  NOTION_API_KEY="$token" notion-cli "$@"
}

errfile="$(mktemp)"
trap 'rm -f "$errfile"' EXIT

set +e
run_once "$NOTION_API_KEY" "$@" 2>"$errfile"
rc=$?
set -e

if [[ $rc -eq 0 ]]; then
  exit 0
fi

if [[ -z "${NOTION_API_KEY_FALLBACK:-}" ]]; then
  cat "$errfile" >&2
  exit $rc
fi

if grep -Eiq '(unauthorized|restricted|object_not_found|not found|permission)' "$errfile" >/dev/null 2>&1; then
  run_once "$NOTION_API_KEY_FALLBACK" "$@"
  exit 0
fi

cat "$errfile" >&2
exit $rc
