#!/usr/bin/env bash
# Adapter: pygrowup 0.8.2 (ewheeler) -- usage: run.sh <cases.csv> <out.csv>
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
IN="$(realpath "$1")"
OUT="$(realpath -m "$2")"
PY="$HERE/.venv/bin/python"
export PIP_DISABLE_PIP_VERSION_CHECK=1
if [ ! -x "$PY" ] || ! cmp -s "$HERE/requirements.txt" "$HERE/.venv/.req"; then
  rm -rf "$HERE/.venv"
  python3 -m venv "$HERE/.venv"
  # pygrowup's setup.py imports `six` at build time and the sdist does not declare it as a
  # build requirement, so a plain `pip install pygrowup` fails on modern pip (build isolation).
  # Install six+setuptools first and build without isolation.
  "$HERE/.venv/bin/pip" install -q six==1.17.0 setuptools==84.2.1
  "$HERE/.venv/bin/pip" install -q --no-build-isolation -r "$HERE/requirements.txt"
  cp "$HERE/requirements.txt" "$HERE/.venv/.req"
fi
mkdir -p "$(dirname "$OUT")"
cd "$HERE"
exec "$PY" -I "$HERE/run.py" "$IN" "$OUT"
