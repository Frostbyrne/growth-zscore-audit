#!/usr/bin/env bash
# RC3 - d2:zScoreHFA has no measurement-position input: a child under 2 measured standing (or over 2
# measured lying) is scored without WHO's 0.7 cm length/height conversion, and the docs do not tell
# implementers to convert before calling the function.
# Library: @dhis2/expression-parser 1.7.0 (git 81dd57b), ZScore.kt L16-32 (signature: parameter, measurement, gender only)
set -euo pipefail; cd "$(dirname "$0")"; [ -d node_modules ] || npm ci -q --no-audit --no-fund
R="$(realpath -s ../../reference/.venv/bin/python)"; W=../common/who.py
echo "Boy 12 months (exactly 12.0 months = 365.25 days), measured STANDING 70.4 cm:"
node d2.mjs "d2:zScoreHFA(12, 70.4, 'M')"
echo -n "WHO (365.25 d = 12.0 mo, measure=h -> length 71.1): "; $R $W 1 365.25 "" 70.4 h | grep haz
echo -n "WHO, same child measured lying (no conversion needed): "; $R $W 1 365.25 "" 70.4 l | grep haz
