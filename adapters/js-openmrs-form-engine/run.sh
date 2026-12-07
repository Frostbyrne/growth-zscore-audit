#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
in="$(realpath "$1")"; out="$(realpath -m "$2")"
cd "$here"
[ -d node_modules/esbuild ] || npm ci --no-audit --no-fund -q >/dev/null
if [ ! -f vendor/package/src/utils/common-expression-helpers.ts ]; then
  (cd vendor && npm pack -q @openmrs/esm-form-engine-lib@5.0.0 >/dev/null)
fi
echo "bff3be82d09891c31ebfc9591e0e37feb8e56e4da8ca7a3b6134a0d5f1bc010d  vendor/openmrs-esm-form-engine-lib-5.0.0.tgz" | sha256sum -c --quiet
[ -f vendor/package/src/utils/common-expression-helpers.ts ] || (cd vendor && tar xzf openmrs-esm-form-engine-lib-5.0.0.tgz package/src/utils/common-expression-helpers.ts package/src/utils/zscore-service.ts package/src/zscore)
[ -f build/bundle.cjs ] || node build.mjs
TZ=UTC node run.js "$in" "$out"
