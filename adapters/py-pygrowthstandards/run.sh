#!/usr/bin/env bash
# Adapter: pygrowthstandards -- usage: run.sh <cases.csv> <out.csv>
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
mkdir -p "$(dirname "$OUT")"
cd "$HERE"
exec "$PY" -I "$HERE/run.py" "$IN" "$OUT"
