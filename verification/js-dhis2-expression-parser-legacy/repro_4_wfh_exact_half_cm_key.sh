#!/usr/bin/env bash
# L4 - d2:zScoreWFH looks the height up as an exact Float key on 0.5 cm rows: any other height errors
# ("No key exist for provided parameters") and the program rule assigns nothing.
# @dhis2/expression-parser 1.4.4 (git 45cf920), https://github.com/dhis2/expression-parser/blob/45cf920d177a23335bab98fb1e2af40a40f3094e/src/commonMain/kotlin/org/hisp/dhis/lib/expression/math/ZScore.kt#L22-L24
set -euo pipefail; cd "$(dirname "$0")"; [ -d node_modules ] || npm ci -q --no-audit --no-fund
R="$(realpath -s ../../reference/.venv/bin/python)"; W=../common/who.py
node d2.mjs "d2:zScoreWFH(85.0, 9.0, 'F')" "d2:zScoreWFH(85.3, 9.0, 'F')" "d2:zScoreWFH(85.5, 9.0, 'F')"
echo -n "WHO 85.3 cm 9.0 kg girl, age unknown: "; $R $W 2 "" 9.0 85.3 "" | grep whz
