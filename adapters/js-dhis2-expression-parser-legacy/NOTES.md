# js-dhis2-expression-parser-legacy — DHIS2 d2:zScore* before the LMS rewrite (SD-line interpolation)

- **Library**: `@dhis2/expression-parser` **1.4.4** (last release before the LMS method), git tag v1.4.4 =
  commit `45cf920d177a23335bab98fb1e2af40a40f3094e`. Pinned in package-lock.json.
- **Source**: https://github.com/dhis2/expression-parser/blob/v1.4.4/src/commonMain/kotlin/org/hisp/dhis/lib/expression/math/ZScore.kt
  (header: "@author Zubair Asghar (original in rule engine)" — i.e. this is the Kotlin port of the original Java rule-engine
  algorithm that DHIS2 server/Android used for years).
- **License**: BSD-3-Clause. **Language**: Kotlin → JS.
- **Deployment**: bundled by `dhis2-rule-engine` up to v3.8.4 (expression-parser 1.4.4; v3.4.0 used 1.3.0 — same
  algorithm); i.e. every DHIS2 release/Android Capture build using rule-engine ≤ 3.8.4 (all versions before Oct 2026).
  This is the implementation that has been in the field.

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
  WFL used < 87 cm, WFH ≥ 87 cm by height alone.
- Sex: anything not in the male code list is treated as female (no validation).
- Result truncated (not rounded) to 2 decimals via a custom string formatter (`simpleFormat`).
- **Boys' WFA table is missing the 28-month row** (`ZScoreTable.kt` v1.4.4 jumps 27 → 29): every boy aged 28 completed
  months gets an error (blank) for d2:zScoreWFA. All other tables are complete (checked programmatically).
- Effect on survey.csv (heights recorded to 0.1 cm): only 5,577 of 22,162 children with a usable height get a WFH value
  — the rest hit the 0.5 cm exact-key lookup and return no result.
