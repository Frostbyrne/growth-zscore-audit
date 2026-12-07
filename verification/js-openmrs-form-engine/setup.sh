#!/usr/bin/env bash
# Fetches the published npm tarballs of @openmrs/esm-form-engine-lib and bundles the unmodified
# z-score helper sources (src/utils/common-expression-helpers.ts, src/utils/zscore-service.ts, src/zscore/*.json)
# with esbuild. Versions:
#   5.0.0           npm "latest"  = git tag v5.0.0 (8f4fd2677aae1d8a8c522f710059b0f26b22d4bb); z-score code identical
#                   to 5.0.1-pre.2729, the build shipped in O3 Reference Application 3.8.0
#   5.0.1-pre.2830  npm "next" (built from main incl. #852 / 0e0d6d8, O3-6083 fix; main HEAD 0a1f823f)
set -euo pipefail
cd "$(dirname "$0")"
[ -d node_modules/esbuild ] || npm install --no-audit --no-fund -q >/dev/null
declare -A SHA=(
  [5.0.0]=bff3be82d09891c31ebfc9591e0e37feb8e56e4da8ca7a3b6134a0d5f1bc010d
)
for v in 5.0.0 5.0.1-pre.2830; do
  d=pkg/$v; mkdir -p $d
  if [ ! -f $d/package/src/utils/common-expression-helpers.ts ]; then
    (cd $d && npm pack -q @openmrs/esm-form-engine-lib@$v >/dev/null && tar xzf openmrs-esm-form-engine-lib-$v.tgz package/src/utils/common-expression-helpers.ts package/src/utils/zscore-service.ts package/src/zscore)
  fi
  [ -n "${SHA[$v]:-}" ] && echo "${SHA[$v]}  $d/openmrs-esm-form-engine-lib-$v.tgz" | sha256sum -c --quiet
  [ -f build/$v.cjs ] || node build.mjs $v
done
