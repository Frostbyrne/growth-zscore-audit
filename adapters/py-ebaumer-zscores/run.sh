#!/usr/bin/env bash
# Adapter: e-baumer/zscores (GitHub, not on PyPI) -- usage: run.sh <cases.csv> <out.csv>
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
IN="$(realpath "$1")"
OUT="$(realpath -m "$2")"
PY="$HERE/.venv/bin/python"
REPO="https://github.com/e-baumer/zscores"
COMMIT="c3462a5e4d8bbc93b94ec3b75bc16b20ba7dc503"
export PIP_DISABLE_PIP_VERSION_CHECK=1
if [ ! -d "$HERE/src/.git" ]; then
  git clone -q "$REPO" "$HERE/src"
fi
git -C "$HERE/src" -c advice.detachedHead=false checkout -q "$COMMIT"
if [ ! -x "$PY" ] || ! cmp -s "$HERE/requirements.txt" "$HERE/.venv/.req"; then
  rm -rf "$HERE/.venv"
  python3 -m venv "$HERE/.venv"
  "$HERE/.venv/bin/pip" install -q -r "$HERE/requirements.txt"
  cp "$HERE/requirements.txt" "$HERE/.venv/.req"
fi
mkdir -p "$(dirname "$OUT")"
cd "$HERE"
exec "$PY" -I "$HERE/run.py" "$IN" "$OUT"
