#!/usr/bin/env bash
# Fetches the library's ZScore.java and bundled LMS assets at the pinned commit, checks sha256, compiles and runs Repro.java,
# then the SQLite demonstration and the WHO-correct values.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; root="$(cd "$here/../.." && pwd)"
C=7f97c0a431bd6bfea5fd8149d620fa8ac8802425
R=https://raw.githubusercontent.com/OpenSRP/opensrp-client-growth-monitoring/$C/opensrp-growth-monitoring/src/main
W="$here/work"; mkdir -p "$W/src/org/smartregister/growthmonitoring/domain" "$W/src/org/opensrp/api/constants" "$W/assets" "$W/build"
[ -f "$W/src/org/smartregister/growthmonitoring/domain/ZScore.java" ] || curl -fsSL "$R/java/org/smartregister/growthmonitoring/domain/ZScore.java" -o "$W/src/org/smartregister/growthmonitoring/domain/ZScore.java"
for a in weight_z_scores_male.csv weight_z_scores_female.csv height_z_scores_male.csv height_z_scores_female.csv weight_for_height.csv; do
  [ -f "$W/assets/$a" ] || curl -fsSL "$R/assets/$a" -o "$W/assets/$a"; done
(cd "$W" && sha256sum -c --quiet <<'SUMS'
e0c926666157abb1b393180a837e067b7866ee9bb2034625ef6f99ec356a253a  src/org/smartregister/growthmonitoring/domain/ZScore.java
86290a4b7d255366840839b1b3a7a28b7284a2850f409c229472f21c8561cb07  assets/height_z_scores_female.csv
0625a2ac453ff4625dafa379dd518f6715f58be524f76b114a3dffbff9c128da  assets/height_z_scores_male.csv
0050d31041c2f7d4f8a34f27e8066fd73a24806835b9e4a0de1a7ee46d54d582  assets/weight_for_height.csv
9df3b28ac2ce8e1588171578a95a5f7d7c1ddac65c889b09cc777acbe1c15398  assets/weight_z_scores_female.csv
70416631b57ab7391b56436a759f6109f64f51913d44477c41ccf0da2812a22c  assets/weight_z_scores_male.csv
SUMS
)
printf 'package org.opensrp.api.constants;\npublic enum Gender { MALE, FEMALE, UNKNOWN }\n' > "$W/src/org/opensrp/api/constants/Gender.java"
JDK="${JDK:-/usr/lib/jvm/java-26-openjdk}"; [ -x "$JDK/bin/javac" ] || JDK="$(dirname "$(dirname "$(readlink -f "$(command -v javac)")")")"
"$JDK/bin/javac" -d "$W/build" "$W/src/org/opensrp/api/constants/Gender.java" "$W/src/org/smartregister/growthmonitoring/domain/ZScore.java" "$here/Repro.java"
echo "### library (Repro.java)"; "$JDK/bin/java" -cp "$W/build" Repro "$W/assets"
echo; echo "### SQLite REAL-affinity lookup, library SQL verbatim (repro_sqlite.py)"; python3 "$here/repro_sqlite.py" "$W/assets/weight_for_height.csv"
echo; echo "### WHO-correct (reference/who2006.py)"
P="$root/reference/.venv/bin/python"; X="$root/verification/common/who.py"
while read -r lab s a w h m; do echo "-- $lab: sex=$s age_days=$a weight=$w lenhei=$h measure=$m"; "$P" "$X" "$s" "$a" "$w" "$h" "$m" | grep -E "^(waz|haz|whz)"; done <<'CASES'
RC1 1 548 7.9 78.3 l
RC2a 1 365 7.5 75.0 l
RC2b 2 91 3.6 58.0 l
RC3-15d 2 15 3.0 50 l
RC3-16d 2 16 3.0 50 l
RC3-42d 2 42 3.0 50 l
RC3-45d 2 45 3.0 50 l
RC3-46d 2 46 3.0 50 l
RC4 1 1850 13.0 100.0 h
RC5 1 913 8.0 85.0 h
RC6 1 1460 13.0 99.3 l
CASES
