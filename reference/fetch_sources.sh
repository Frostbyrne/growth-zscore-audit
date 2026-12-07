#!/usr/bin/env bash
# Download every primary source used to build reference/tables into reference/sources/.
# Each file's sha256 is recorded in SOURCES.md; run `sha256sum -c sources.sha256` after fetching.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p sources/who sources/anthro
ANTHRO_TAG_FULL=v1.0.1          # last release whose data-raw tables run to 1856 days
ANTHRO_HEAD=b776d8a12b1c97369c748b561159fd2ec4f4db58   # v1.1.0 + docs (tables truncated at 1826)
if [ ! -d sources/anthro/repo ]; then
  git clone -q https://github.com/WorldHealthOrganization/anthro.git sources/anthro/repo
fi
git -C sources/anthro/repo fetch -q --tags
for t in $ANTHRO_TAG_FULL $ANTHRO_HEAD; do
  d=sources/anthro/$( [ "$t" = "$ANTHRO_HEAD" ] && echo head || echo "$t" )
  mkdir -p "$d"
  for f in weianthro lenanthro bmianthro hcanthro acanthro tsanthro ssanthro wflanthro wfhanthro; do
    git -C sources/anthro/repo show "$t:data-raw/growthstandards/$f.txt" > "$d/$f.txt"
  done
  git -C sources/anthro/repo show "$t:R/sysdata.rda" > "$d/sysdata.rda"
done
B=https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards
while read -r rel; do
  [ -f "sources/who/$(basename "$rel")" ] || curl -fsSL -o "sources/who/$(basename "$rel")" "$B/$rel"
done <<'LIST'
indicators/weight-for-age/expanded-tables/wfa-boys-zscore-expanded-tables.xlsx
indicators/weight-for-age/expanded-tables/wfa-girls-zscore-expanded-tables.xlsx
indicators/length-height-for-age/expandable-tables/lhfa-boys-zscore-expanded-tables.xlsx
indicators/length-height-for-age/expandable-tables/lhfa-girls-zscore-expanded-tables.xlsx
indicators/weight-for-length-height/expanded-tables/wfl-boys-zscore-expanded-table.xlsx
indicators/weight-for-length-height/expanded-tables/wfl-girls-zscore-expanded-table.xlsx
indicators/weight-for-length-height/expanded-tables/wfh-boys-zscore-expanded-tables.xlsx
indicators/weight-for-length-height/expanded-tables/wfh-girls-zscore-expanded-tables.xlsx
indicators/body-mass-index-for-age/expanded-tables/bfa-boys-zscore-expanded-tables.xlsx
indicators/body-mass-index-for-age/expanded-tables/bfa-girls-zscore-expanded-tables.xlsx
indicators/head-circumference-for-age/expanded-tables/hcfa-boys-zscore-expanded-tables.xlsx
indicators/head-circumference-for-age/expanded-tables/hcfa-girls-zscore-expanded-tables.xlsx
indicators/arm-circumference-for-age/expanded-tables/acfa-boys-zscore-expanded-tables.xlsx
indicators/arm-circumference-for-age/expanded-tables/acfa-girls-zscore-expanded-tables.xlsx
indicators/triceps-skinfold-for-age/expanded-tables/tsfa-boys-zscore-expanded-tables.xlsx
indicators/triceps-skinfold-for-age/expanded-tables/tsfa-girls-zscore-expanded-tables.xlsx
indicators/subscapular-skinfold-for-age/expanded-tables/ssfa-boys-zscore-expanded-table.xlsx
indicators/subscapular-skinfold-for-age/expanded-tables/ssfa-girls-zscore-expanded-table.xlsx
software/igrowup-sas.zip
software/igrowup-spss.zip
software/anthro-pc-manual-v322.pdf
LIST
[ -f sources/who/technical_report_2006.pdf ] || curl -fsSL -o sources/who/technical_report_2006.pdf \
  "https://web.archive.org/web/2019/https://www.who.int/childgrowth/standards/Technical_report.pdf"
[ -f sources/who/technical_report_2_2007.pdf ] || curl -fsSL -o sources/who/technical_report_2_2007.pdf \
  "https://web.archive.org/web/2019/https://www.who.int/childgrowth/standards/second_set/technical_report_2.pdf"
mkdir -p sources/who/igrowup-sas sources/who/igrowup-spss
unzip -o -q sources/who/igrowup-sas.zip -d sources/who/igrowup-sas
unzip -o -q sources/who/igrowup-spss.zip -d sources/who/igrowup-spss
echo "sources fetched"
