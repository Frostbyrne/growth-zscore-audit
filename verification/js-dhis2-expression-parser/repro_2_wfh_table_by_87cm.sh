#!/usr/bin/env bash
# RC2 - d2:zScoreWFH has no age / measurement-position input and picks the WHO table by height alone
# (WFL < 87 cm, WFH >= 87 cm, no 0.7 cm length/height conversion). WHO Anthro picks by age
# (< 731 days WFL, >= 731 days WFH) when age is known.
# Library: @dhis2/expression-parser 1.7.0 (git 81dd57b), ZScore.kt L68 (WFH_HEIGHT_STANDARD_FROM = 87.0) and table rows ZScoreTable.kt
set -euo pipefail; cd "$(dirname "$0")"; [ -d node_modules ] || npm ci -q --no-audit --no-fund
R="$(realpath -s ../../reference/.venv/bin/python)"; W=../common/who.py
echo "Stunted girl, 30 months (913 days), 85.0 cm standing, 8.8 kg:"
node d2.mjs "d2:zScoreWFH(85.0, 8.8, 'F')"
echo -n "WHO (age 913 d, measured standing): "; $R $W 2 913 8.8 85.0 h | grep whz
echo "Same girl at 9.5 kg:"
node d2.mjs "d2:zScoreWFH(85.0, 9.5, 'F')"
echo -n "WHO: "; $R $W 2 913 9.5 85.0 h | grep whz
echo "Tall boy, 20 months (610 days), 88.0 cm lying, 9.8 kg:"
node d2.mjs "d2:zScoreWFH(88.0, 9.8, 'M')"
echo -n "WHO (age 610 d, measured lying): "; $R $W 1 610 9.8 88.0 l | grep whz
