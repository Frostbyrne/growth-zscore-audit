#!/usr/bin/env bash
# L2 - SD-line method: 7 WHO SD values rounded to 0.1 kg/cm, linear interpolation between them, and a
# weight exactly equal to a rounded SD value returns that integer SD (so "z < -2" never fires for it).
# @dhis2/expression-parser 1.4.4 (git 45cf920), https://github.com/dhis2/expression-parser/blob/45cf920d177a23335bab98fb1e2af40a40f3094e/src/commonMain/kotlin/org/hisp/dhis/lib/expression/math/ZScore.kt#L27-L31 (tie), #L40-L67 (interpolation)
set -euo pipefail; cd "$(dirname "$0")"; [ -d node_modules ] || npm ci -q --no-audit --no-fund
R="$(realpath -s ../../reference/.venv/bin/python)"; W=../common/who.py
echo "Girl 24 completed months (age 730.5 d), 9.0 kg = the rounded -2 SD weight in the table:"
node d2.mjs "d2:zScoreWFA(24, 9.0, 'F')"
echo -n "WHO: "; $R $W 2 730.5 9.0 "" "" | grep waz
echo "Boy, age unknown, 45.0 cm, 2.03 kg (between rounded SD lines; WFL table is the right one here):"
node d2.mjs "d2:zScoreWFH(45.0, 2.03, 'M')"
echo -n "WHO (age unknown, 45.0 cm -> WFL): "; $R $W 1 "" 2.03 45.0 "" | grep whz
