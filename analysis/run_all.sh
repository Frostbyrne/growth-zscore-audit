#!/usr/bin/env bash
# Recompute all comparisons. Acceptable WHO readings: exact, 2-dp rounded, anthro-compat (± rounding),
# and half-day ages rounded down (± rounding) — see reference/AMBIGUITIES.md.
set -euo pipefail
cd "$(dirname "$0")/.."
R=reference/out
python3 analysis/compare.py cases/cases.csv $R/cases_who.csv results/ analysis/out/cases_vs_who.json \
  --alts $R/cases_who_r2.csv,$R/cases_compat.csv,$R/cases_compat_r2.csv,$R/cases_who_halfdown.csv,$R/cases_who_halfdown-r2.csv \
  ${EXCLUDE:+--exclude $EXCLUDE} > analysis/out/cases_vs_who.txt
S=results-survey
python3 analysis/prevalence.py cases/survey.csv $S/reference.csv $S/ analysis/out/survey_prev.json \
  --alts $S/reference-r2.csv,$S/reference-anthrocompat.csv,$S/reference-anthrocompat-r2.csv,$S/reference-halfdown.csv,$S/reference-halfdown-r2.csv \
  > analysis/out/survey_prev.txt
python3 site/build.py
