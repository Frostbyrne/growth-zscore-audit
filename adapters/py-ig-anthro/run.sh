#!/usr/bin/env bash
# Adapter: mattschoenbauer/Intergrowth_Anthro_AnthroPlus (GitHub app) -- usage: run.sh <cases.csv> <out.csv>
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
IN="$(realpath "$1")"
OUT="$(realpath -m "$2")"
PY="$HERE/.venv/bin/python"
REPO="https://github.com/mattschoenbauer/Intergrowth_Anthro_AnthroPlus"
COMMIT="54c86277a932c76c086249764f9695f00847c158"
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
