# js-dhis2-expression-parser-legacy (`@dhis2/expression-parser` 1.4.4, git 45cf920) — findings

- **History:** Kotlin port of the 2019 SD-line algorithm (dhis2-rule-engine PRs #15/#17). Byte-identical in 1.3.0–1.4.4.
  The Java engine of DHIS2 2.39/2.40 (rule-engine 2.1.8.3 → expression-parser 1.0.1) has the same tables and bugs but
  rounds instead of truncating.
- **Status:** every root cause below is FIXED in 1.5.0 (PR #103, merge c8a394b, 2026-10-07; DHIS2-22201). No new upstream
  issues are needed; what matters is where it is **still deployed** — see ../DHIS2_DEPLOYMENT.md (all DHIS2 2.41.0–2.41.10.1,
  2.42.0–2.42.6, 2.43.0–2.43.2.1 servers; Android Capture ≤ 3.4.2; web Capture ≤ 107.8.2 incl. the Capture bundled in
  2.42.7/2.42.7.1 — see ../js-dhis2-capture-rules-engine/ISSUE_2.md).
- **Fairness:** same harness as 1.7.0 (documented `d2:monthsBetween` whole months, sex `M`/`F`, raw cm). The docs of the
  time (dhis2-docs before 498230e) only say the value "varies between −3.5 to 3.5" and link a 0.5 cm table; they never
  tell users to round height to 0.5 cm, so passing the measured height is the typical use. The resulting no-result rows
  are counted as *missing results*, not classification errors. Adapter NOTES claim "WFL < 87 cm, WFH ≥ 87 cm" was wrong
  (see L1) and is corrected; no computation change, no rerun.

| # | cause | sev | status | cases | survey |
|---|---|---|---|---|---|
| L1 | "WFH" table holds WFL values for 45–110 cm and WFH only from 110.5 cm (all 131 rows/sex within 0.05 kg of WFL). Children 87–110 cm (≥ 2 y, standing) get z too high | HIGH | KNOWN, FIXED 1.5.0 (DHIS2-22201, PR #102/#103; CoP 77159, 76679) | WHZ 167 of 257 flips | WHZ 157 of 225 flips |
| L2 | SD-line method: 7 SD values rounded to 0.1, linear interpolation; a value exactly on a rounded SD line returns the integer SD, so "z < −2" never fires for it | HIGH | KNOWN in general (PR #103); tie mechanism never named. FIXED 1.5.0 | in-range \|Δ\| mean 0.02, max 0.23. On exactly −2/−3 while WHO is below: WAZ 97, HAZ 112, WHZ 15 | in-range \|Δ\| mean 0.02, p95 0.04–0.06. Missed at cut-off: WAZ 321, HAZ 180, WHZ 74 children |
| L3 | Constant ±3.5 beyond ±3 SD | MEDIUM | KNOWN (documented then; CoP 71052). FIXED 1.5.0 | WHZ 2,258 rows at ±3.5, 1,073 with WHO \|z\| > 5 | WHZ 152 at ±3.5 (33 WHO \|z\| > 5, i.e. WHO-implausible kept as SAM); WAZ 1,558; HAZ 3,743 |
| L4 | WFH = exact Float key on 0.5 cm rows; any other height → error, no value | MEDIUM | KNOWN (ANDROAPP-5063, CoP 50435). FIXED 1.5.0 | 18,731 no-results | **16,559 of 22,162 (75 %) no WHZ** |
| L5 | Boys' WFA has no 28-month row (`ZScoreTable.kt#L123-L124`) | MEDIUM | KNOWN (PR #103). FIXED 1.5.0 | 201 no-results | 218 boys no WAZ |
| L6 | Girls' WFH 112.0 cm row corrupted (`#L427`: 0.09507 as −3 SD, columns shifted) | HIGH (narrow input) | KNOWN (PR #102/#103). FIXED 1.5.0 | 15 rows, 6 flips | 7 rows, 0 flips |
| L7 | HFA month 24: girls' row is the length row, boys' the height row (`#L185` vs `#L251`) | MEDIUM | KNOWN (PR #103). FIXED 1.5.0 | 287 girls | 387 girls, mean −0.13 (max −0.21) |
| L8 | Monthly row by completed month (= RC1 of 1.7.0) | HIGH | KNOWN, open: DHIS2-22321 | WAZ 525, HAZ 707 flips | 0 |
| L9 | Result truncated (not rounded) to 2 dp (`ZScore.kt#L67`, `#L89-L99`) | LOW | KNOWN, FIXED (PR #102) | – | – |

Survey WHZ prevalence cannot be computed (25 % coverage). Stunting 37.14 % vs WHO 37.66 %; underweight 22.00 % vs 23.08 %.

## Repros (run from repo root)
```
bash verification/js-dhis2-expression-parser-legacy/repro_1_wfl_table_up_to_110cm.sh
bash verification/js-dhis2-expression-parser-legacy/repro_2_sd_line_ties_and_interpolation.sh
bash verification/js-dhis2-expression-parser-legacy/repro_3_clamp_3_5.sh
bash verification/js-dhis2-expression-parser-legacy/repro_4_wfh_exact_half_cm_key.sh
bash verification/js-dhis2-expression-parser-legacy/repro_5_boys_wfa_month28_missing.sh
bash verification/js-dhis2-expression-parser-legacy/repro_6_girls_112cm_row_corrupted.sh
bash verification/js-dhis2-expression-parser-legacy/repro_7_girls_hfa_month24_length_row.sh
python3 verification/js-dhis2-expression-parser-legacy/legacy_causes.py cases|survey
reference/.venv/bin/python verification/js-dhis2-expression-parser-legacy/check_tables.py <ZScoreTable.kt>
```

| repro | input | 1.4.4 | WHO | consequence |
|---|---|---|---|---|
| L1 | girl 3 y, 95.0 cm, 11.6 kg (the DHIS2-22201 example) | −1.90 | −2.08 | MAM → normal |
| L1 | boy 1025 d, 94.5 cm, 11 kg | −2.88 | −3.06 | **SAM → MAM** |
| L2 | girl 24 months, 9.0 kg | −2 (exact) | −2.04 | underweight → normal |
| L2 | boy, age unknown, 45.0 cm, 2.03 kg | −1.85 | −2.07 | MAM → normal |
| L3 | boy 3 y, 90 cm, 9 kg | −3.5 | −4.54 | severity lost |
| L3 | boy 3 y, 80 cm, 6 kg | −3.5 | −6.48 | WHO-implausible value accepted as SAM |
| L4 | girl, 85.3 cm, 9.0 kg | error | −2.67 | no result (85.0 and 85.5 work) |
| L5 | boy 28 months, 12 kg | error | −0.64 | no result |
| L6 | girl 112.0 cm, 14.5 kg | −2.02 | −3.23 | **SAM → MAM** |
| L6 | girl 112.0 cm, 15.5 kg | −1.50 | −2.47 | MAM → normal |
| L6 | girl 112.0 cm, 23.7 kg | +3.5 | +2.02 | overweight → obese |
| L7 | girl 24 months, 82.0 cm | −1.37 | −1.16 | – |

Source base: `https://github.com/dhis2/expression-parser/blob/45cf920d177a23335bab98fb1e2af40a40f3094e/src/commonMain/kotlin/org/hisp/dhis/lib/expression/math/`
- `ZScore.kt#L22-L24` exact key lookup; `#L27-L31` tie → integer SD; `#L33-L39` ±3.5; `#L40-L67` interpolation.
- `ZScoreTable.kt#L291-L446` (girls WFH), `#L447-L602` (boys WFH): WFL values up to 110.0 (L423/L579), WFH from 110.5 (L424/L580).

## Prior reports
DHIS2-22201 (Done), ANDROAPP-5063, expression-parser PR #102/#103; CoP 77159, 76679, 77684, 71052, 50435.
