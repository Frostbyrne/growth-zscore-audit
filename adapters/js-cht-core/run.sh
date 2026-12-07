#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
in="$(realpath "$1")"; out="$(realpath -m "$2")"
cd "$here"
[ -d node_modules/xlsx ] || npm ci --no-audit --no-fund -q >/dev/null
B=https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators
while read -r rel; do
  f="data/$(basename "$rel")"; [ -f "$f" ] || curl -fsSL -o "$f" "$B/$rel"
done <<'LIST'
weight-for-age/expanded-tables/wfa-boys-zscore-expanded-tables.xlsx
weight-for-age/expanded-tables/wfa-girls-zscore-expanded-tables.xlsx
length-height-for-age/expandable-tables/lhfa-boys-zscore-expanded-tables.xlsx
length-height-for-age/expandable-tables/lhfa-girls-zscore-expanded-tables.xlsx
weight-for-length-height/expanded-tables/wfl-boys-zscore-expanded-table.xlsx
weight-for-length-height/expanded-tables/wfl-girls-zscore-expanded-table.xlsx
LIST
sha256sum -c --quiet vendor.sha256
[ -f data/zscore-charts.json ] || node build_charts.js
node test_e2e.js >/dev/null
node run.js "$in" "$out"
