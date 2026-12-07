#!/usr/bin/env bash
# Recompute the WHO-correct values quoted in repro.mjs from reference/who2006.py
cd "$(dirname "$0")/../.."
P=reference/.venv/bin/python
for a in "1 274 7.1 70.0" "1 60 3.7 55.0" "1 761 7.9 77.5" "2 548 7.0 74.3" "1 396 6.6 75.0" "1 396 4.0 75.0"; do
  echo "== sex age_days kg cm: $a"; $P verification/common/who.py $a 2>/dev/null | grep -E "^(waz|whz|table)"
done
