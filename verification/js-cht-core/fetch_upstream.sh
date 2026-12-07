#!/usr/bin/env bash
# Fetch the two cht-core source files exercised by the repros, pinned to a commit, and verify sha256.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$here/upstream"
C=4f275112a5bb045194646ecc6dc9b2748ba26d1e
R=https://raw.githubusercontent.com/medic/cht-core/$C
for p in webapp/src/ts/services/z-score.service.ts webapp/src/js/enketo/medic-xpath-extensions.js scripts/zscore-table-to-json.js; do
  f="$here/upstream/$(basename "$p")"; [ -f "$f" ] || curl -fsSL "$R/$p" -o "$f"
done
(cd "$here/upstream" && sha256sum -c --quiet ../upstream.sha256)
