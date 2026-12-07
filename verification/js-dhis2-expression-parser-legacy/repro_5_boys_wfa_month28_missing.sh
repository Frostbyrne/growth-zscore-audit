#!/usr/bin/env bash
# L5 - boys' weight-for-age table has no 28-month row (27 -> 29): every boy aged 28 completed months gets no WAZ.
# @dhis2/expression-parser 1.4.4 (git 45cf920), https://github.com/dhis2/expression-parser/blob/45cf920d177a23335bab98fb1e2af40a40f3094e/src/commonMain/kotlin/org/hisp/dhis/lib/expression/math/ZScoreTable.kt#L123-L124
set -euo pipefail; cd "$(dirname "$0")"; [ -d node_modules ] || npm ci -q --no-audit --no-fund
R="$(realpath -s ../../reference/.venv/bin/python)"; W=../common/who.py
node d2.mjs "d2:zScoreWFA(27, 12.0, 'M')" "d2:zScoreWFA(28, 12.0, 'M')" "d2:zScoreWFA(28, 12.0, 'F')"
echo -n "WHO boy 28.0 months (852.25 d) 12.0 kg: "; $R $W 1 852.25 12.0 "" "" | grep waz
