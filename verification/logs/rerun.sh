#!/usr/bin/env bash
cd /home/frost/growth-audit
for impl in "$@"; do
  bash adapters/$impl/run.sh cases/cases.csv results/$impl.csv > verification/logs/$impl.cases.log 2>&1 && echo "$impl cases ok" || echo "$impl cases FAIL"
  bash adapters/$impl/run.sh cases/survey.csv results-survey/$impl.csv > verification/logs/$impl.survey.log 2>&1 && echo "$impl survey ok" || echo "$impl survey FAIL"
done
