#!/usr/bin/env bash
# Adapter: pygrowup-erknet 0.9.4 -- usage: run.sh <cases.csv> <out.csv>
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
IN="$(realpath "$1")"
OUT="$(realpath -m "$2")"
PY="$HERE/.venv/bin/python"
export PIP_DISABLE_PIP_VERSION_CHECK=1
if [ ! -x "$PY" ] || ! cmp -s "$HERE/requirements.txt" "$HERE/.venv/.req"; then
  rm -rf "$HERE/.venv"
  python3 -m venv "$HERE/.venv"
  "$HERE/.venv/bin/pip" install -q -r "$HERE/requirements.txt"
  cp "$HERE/requirements.txt" "$HERE/.venv/.req"
fi
# The library downloads WHO xlsx tables from cdn.who.int on first use and caches them as CSV
# inside its package dir. We pin the cache fetched on 2026-12-06 (who_cache/, SHA256SUMS) so
# runs are reproducible/offline; delete .venv to re-test the live download path.
CACHE="$("$PY" -I -c "import pygrowup_erknet.tables.table as t; print(t.cache_dir)")"
if [ ! -d "$CACHE" ]; then mkdir -p "$CACHE"; cp "$HERE"/who_cache/*.csv "$CACHE"/; fi
mkdir -p "$(dirname "$OUT")"
cd "$HERE"
exec "$PY" -I "$HERE/run.py" "$IN" "$OUT"
