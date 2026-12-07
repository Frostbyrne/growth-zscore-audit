#!/usr/bin/env bash
# L6 - girls' WFH row 112.0 cm holds an S parameter (0.09507) as the -3 SD weight; all SD columns are
# shifted one place, so z is ~1 SD too high (and +2 SD is read as +3).
# @dhis2/expression-parser 1.4.4 (git 45cf920), https://github.com/dhis2/expression-parser/blob/45cf920d177a23335bab98fb1e2af40a40f3094e/src/commonMain/kotlin/org/hisp/dhis/lib/expression/math/ZScoreTable.kt#L427
set -euo pipefail; cd "$(dirname "$0")"; [ -d node_modules ] || npm ci -q --no-audit --no-fund
R="$(realpath -s ../../reference/.venv/bin/python)"; W=../common/who.py
for w in 14.5 15.5 23.7; do node d2.mjs "d2:zScoreWFH(112.0, $w, 'F')"; echo -n "  WHO (girl 4y4m, standing): "; $R $W 2 1600 $w 112.0 h | grep whz; done
