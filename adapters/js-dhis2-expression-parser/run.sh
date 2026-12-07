#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
in="$(realpath "$1")"; out="$(realpath -m "$2")"
cd "$here"
[ -d node_modules/@dhis2/expression-parser ] || npm ci --no-audit --no-fund -q >/dev/null
node run.mjs "$in" "$out"
