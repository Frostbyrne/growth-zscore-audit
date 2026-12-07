#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
in="$(realpath "$1")"; out="$(realpath -m "$2")"
COMMIT=0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d
SHA=2ccd5b2f0a1504245ab0d11b275bf42a8e7d3693f60c29d502675e2a136481e3
f="$here/vendor/zScoreFunctions.ts"
if [ ! -f "$f" ]; then mkdir -p "$here/vendor"; curl -sfL "https://raw.githubusercontent.com/dhis2/capture-app/$COMMIT/packages/rules-engine/src/d2Functions/zScoreFunctions.ts" -o "$f"; fi
echo "$SHA  $f" | sha256sum -c --quiet
node "$here/run.mjs" "$in" "$out"
