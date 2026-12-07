#!/usr/bin/env bash
# Runs every CHT repro against the pinned upstream sources, then prints the WHO-correct values from the reference.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; root="$here/../.."
"$here/fetch_upstream.sh"
W() { "$root/reference/.venv/bin/python" "$root/verification/common/who.py" "$@"; }
for r in "$here"/repro_*.js; do echo "### $(basename "$r")"; node "$r"; done
echo "### WHO reference (reference/who2006.py) for the repro inputs"
echo "-- boy 1096 d 90.0 cm 10.1 kg";  W 1 1096 10.1 90.0 | grep whz
echo "-- boy 1096 d 90.0 cm 11.0 kg";  W 1 1096 11.0 90.0 | grep whz
echo "-- boy 1096 d 112.0 cm 15.0 kg"; W 1 1096 15.0 112.0 | grep whz
echo "-- girl 9 d 3.4 kg";             W 2 9 3.4 | grep waz
echo "-- boy 1096 d 90.0 cm 8.0 kg";   W 1 1096 8.0 90.0 | grep whz
echo "-- boy 1096 d 70.0 cm";          W 1 1096 "" 70.0 | grep haz
echo "-- boy 1096 d 125.0 cm";         W 1 1096 "" 125.0 | grep haz
echo "-- girl 1522 d 24.1 kg";         W 2 1522 24.1 | grep waz
echo "-- boy 300 d 68.95 cm 9.0 kg";   W 1 300 9.0 68.95 | grep whz
