#!/usr/bin/env bash
# L1 - d2:zScoreWFH table holds WHO weight-for-LENGTH SD lines for 45-110 cm (all heights, all ages) and
# weight-for-height only for 110.5-120 cm. Children 87-110 cm (i.e. most 2-5 year olds) are compared
# with a reference 0.1-0.4 kg too light -> z too high.
# @dhis2/expression-parser 1.4.4 (git 45cf920), https://github.com/dhis2/expression-parser/blob/45cf920d177a23335bab98fb1e2af40a40f3094e/src/commonMain/kotlin/org/hisp/dhis/lib/expression/math/ZScoreTable.kt#L291-L446 (girls), #L447-L602 (boys)
set -euo pipefail; cd "$(dirname "$0")"; [ -d node_modules ] || npm ci -q --no-audit --no-fund
R="$(realpath -s ../../reference/.venv/bin/python)"; W=../common/who.py
echo "Girl, 3 years, 95.0 cm standing, 11.6 kg (DHIS2-22201 example):"
node d2.mjs "d2:zScoreWFH(95.0, 11.6, 'F')"
echo -n "WHO (1096 d, standing): "; $R $W 2 1096 11.6 95.0 h | grep whz
echo "Boy born 2023-09-10, measured 2026-07-01 (1025 d), 94.5 cm, 11 kg (CoP topic 76679 example):"
node d2.mjs "d2:zScoreWFH(94.5, 11, 'M')"
echo -n "WHO (1025 d, standing): "; $R $W 1 1025 11 94.5 h | grep whz
