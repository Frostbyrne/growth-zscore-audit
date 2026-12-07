#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
in="$(realpath "$1")"; out="$(realpath -m "$2")"
JDK="${JDK:-/usr/lib/jvm/java-26-openjdk}"
[ -x "$JDK/bin/javac" ] || JDK="$(dirname "$(dirname "$(readlink -f "$(command -v javac)")")")"
cd "$here"
sha256sum -c --quiet vendor.sha256
if [ ! -f build/Harness.class ] || [ src/Harness.java -nt build/Harness.class ]; then
  mkdir -p build
  "$JDK/bin/javac" -d build src/org/opensrp/api/constants/Gender.java vendor/org/smartregister/growthmonitoring/domain/ZScore.java src/Harness.java
fi
"$JDK/bin/java" ${OPENSRP_JAVA_OPTS:-} -cp build Harness "$in" "$out" vendor/assets
