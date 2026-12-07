#!/usr/bin/env bash
# L7 - HFA month 24: girls' row holds LENGTH-for-age SD lines, boys' row HEIGHT-for-age (0.7 cm apart):
# girls aged 24 completed months get HAZ ~0.2 too low.
# @dhis2/expression-parser 1.4.4 (git 45cf920), https://github.com/dhis2/expression-parser/blob/45cf920d177a23335bab98fb1e2af40a40f3094e/src/commonMain/kotlin/org/hisp/dhis/lib/expression/math/ZScoreTable.kt#L185 (girls) vs #L251 (boys)
set -euo pipefail; cd "$(dirname "$0")"; [ -d node_modules ] || npm ci -q --no-audit --no-fund
R="$(realpath -s ../../reference/.venv/bin/python)"; W=../common/who.py
node d2.mjs "d2:zScoreHFA(24, 82.0, 'F')" "d2:zScoreHFA(24, 82.0, 'M')"
echo -n "WHO girl 24.0 mo (730.5 d -> day 731, height) 82.0 cm: "; $R $W 2 730.5 "" 82.0 "" | grep haz
echo -n "WHO boy  24.0 mo 82.0 cm: "; $R $W 1 730.5 "" 82.0 "" | grep haz
