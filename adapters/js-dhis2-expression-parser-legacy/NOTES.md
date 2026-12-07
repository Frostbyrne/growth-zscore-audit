# js-dhis2-expression-parser-legacy — DHIS2 d2:zScore* before the LMS rewrite (SD-line interpolation)

- **Library**: `@dhis2/expression-parser` **1.4.4** (last release before the LMS method), git tag v1.4.4 =
  commit `45cf920d177a23335bab98fb1e2af40a40f3094e`. Pinned in package-lock.json.
- **Source**: https://github.com/dhis2/expression-parser/blob/v1.4.4/src/commonMain/kotlin/org/hisp/dhis/lib/expression/math/ZScore.kt
  (header: "@author Zubair Asghar (original in rule engine)" — i.e. this is the Kotlin port of the original Java rule-engine
  algorithm that DHIS2 server/Android used for years).
- **License**: BSD-3-Clause. **Language**: Kotlin → JS.
- **Deployment**: bundled by `dhis2-rule-engine` 3.4.0–3.8.4 (expression-parser 1.3.0–1.4.4, ZScore.kt/ZScoreTable.kt
  byte-identical); the older Java rule-engine 2.1.8.3 (DHIS2 2.39/2.40, expression-parser 1.0.1 Java) has the same tables
  and algorithm but rounds instead of truncating. In the field: DHIS2 ≤ 2.40.12 (all), 2.41.0–2.41.10.1, 2.42.0–2.42.6,
  2.43.0–2.43.2.1; Android Capture ≤ 3.4.2; web Capture < 107.8.3 on 2.42+. Full matrix: verification/DHIS2_DEPLOYMENT.md.

## How we call it
Identical harness to `js-dhis2-expression-parser` (program-rule expression string, `RULE_ENGINE_ACTION` mode, sex `'M'`/`'F'`,
ageInMonths = floor(age_days/30.4375), raw lenhei_cm to d2:zScoreWFH).

## Indicators
waz, haz, whz. **Unsupported**: baz, hcz, acz, tsz, ssz.

## Quirks (from source)
- Not LMS: uses WHO **simplified SD-line tables with values rounded to 0.1 kg / 0.1 cm** (−3..+3 SD), and linearly
  interpolates between neighbouring SD lines (|SD| of the nearer-to-median line + fractional gap, then signed by
  comparing the weight to the median). Arithmetic in 32-bit Float (weight/height converted with toFloat()).
- **Beyond ±3 SD returns the constant ±3.5** (no restricted-application extrapolation) — severe wasting at −5 reads −3.5.
- Weight exactly on an SD line returns that integer SD.
- WFA/HFA tables 0–60 months only (integer months; others → error → blank).
- **WFH lookup is an exact Float-key match on 0.5 cm rows (45.0, 45.5, …, 120.0)**; no rounding, no interpolation. Any
  height not a multiple of 0.5 cm → "No key exist" error → blank. (The docs of the time did not tell users to round.)
- **Correction (verified 2026-12-07 against WHO LMS)**: the WFH table does NOT switch at 87 cm. Rows 45.0–110.0 cm hold WHO
  weight-for-**length** SD lines (all 131 rows/sex within 0.05 kg of WFL; up to 0.4 kg off WFH), rows 110.5–120 cm hold
  weight-for-height. So every child 87–110 cm (incl. 2–5-year-olds measured standing) is scored on WFL. The 87 cm switch
  only exists from v1.5.0 (PR #103 describes this bug).
- **Girls' WFH row 112.0 cm is corrupted** (`ZScoreTable.kt` L427: S value 0.09507 as −3 SD, other columns shifted one
  place) → z ≈ 1 SD too high for girls at 112.0 cm.
- **HFA month 24**: girls' row holds length-for-age SD lines, boys' row height-for-age (L185 vs L251).
- Sex: anything not in the male code list is treated as female (no validation).
- Result truncated (not rounded) to 2 decimals via a custom string formatter (`simpleFormat`).
- **Boys' WFA table is missing the 28-month row** (`ZScoreTable.kt` v1.4.4 jumps 27 → 29): every boy aged 28 completed
  months gets an error (blank) for d2:zScoreWFA. All other tables are complete (checked programmatically).
- Effect on survey.csv (heights recorded to 0.1 cm): only 5,577 of 22,162 children with a usable height get a WFH value
  — the rest hit the 0.5 cm exact-key lookup and return no result.
