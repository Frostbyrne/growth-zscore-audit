#!/usr/bin/env bash
# RC1 - d2:zScoreWFA / d2:zScoreHFA use WHO *monthly* LMS rows indexed by completed months
# (d2:monthsBetween), so a child is always compared with the reference for a younger age.
# Library: @dhis2/expression-parser 1.7.0 (git 81dd57b), ZScore.kt L72-73 (getRow on the month key), L52-55 (whole months only)
set -euo pipefail; cd "$(dirname "$0")"; [ -d node_modules ] || npm ci -q --no-audit --no-fund
R="$(realpath -s ../../reference/.venv/bin/python)"; W=../common/who.py
echo "Girl born 2026-01-01, seen 2026-03-30 (88 days), 3.9 kg:"
node d2.mjs "d2:zScoreWFA(d2:monthsBetween('2026-01-01','2026-03-30'), 3.9, 'F')"
echo -n "WHO (age 88 d): "; $R $W 2 88 3.9 "" "" | grep waz
echo "Boy born 2026-01-01, seen 2026-06-29 (179 days), length 61.0 cm:"
node d2.mjs "d2:zScoreHFA(d2:monthsBetween('2026-01-01','2026-06-29'), 61.0, 'M')"
echo -n "WHO (age 179 d): "; $R $W 1 179 "" 61.0 "" | grep haz
