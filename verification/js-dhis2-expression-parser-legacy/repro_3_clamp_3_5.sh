#!/usr/bin/env bash
# L3 - every value beyond +-3 SD is returned as the constant +-3.5 (no WHO restricted application).
# Severity of SAM is lost; WHO-implausible values (|WHZ|>5) are reported as plausible SAM.
# @dhis2/expression-parser 1.4.4 (git 45cf920), https://github.com/dhis2/expression-parser/blob/45cf920d177a23335bab98fb1e2af40a40f3094e/src/commonMain/kotlin/org/hisp/dhis/lib/expression/math/ZScore.kt#L33-L39
set -euo pipefail; cd "$(dirname "$0")"; [ -d node_modules ] || npm ci -q --no-audit --no-fund
R="$(realpath -s ../../reference/.venv/bin/python)"; W=../common/who.py
node d2.mjs "d2:zScoreWFH(90.0, 9.0, 'M')" "d2:zScoreWFH(80.0, 6.0, 'M')"
echo -n "WHO 90.0 cm 9.0 kg boy 3 y: "; $R $W 1 1096 9.0 90.0 h | grep whz
echo -n "WHO 80.0 cm 6.0 kg boy 3 y: "; $R $W 1 1096 6.0 80.0 h | grep whz
