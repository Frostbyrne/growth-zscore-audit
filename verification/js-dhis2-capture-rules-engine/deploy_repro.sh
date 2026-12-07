#!/usr/bin/env bash
# Downloads @dhis2/rule-engine 3.8.7 and 3.8.2 from npm into a fresh temp dir and compares with the web Capture JS engine.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
d="$(mktemp -d)"
for v in 3.8.7 3.8.2; do
  mkdir -p "$d/rule-engine-$v"; (cd "$d/rule-engine-$v" && npm pack -q "@dhis2/rule-engine@$v" >/dev/null && tar xzf ./*.tgz)
  (cd "$d/rule-engine-$v/package" && npm i -q --no-audit --no-fund --ignore-scripts @js-joda/core@3.2.0 >/dev/null 2>&1)
done
node "$here/deploy_repro.mjs" "$d"
