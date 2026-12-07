# js-anthro-js — anthro-js (JS adaptation of the WHO `anthro` R package)

- **Library**: `anthro-js` **0.0.7** (npm, pinned in package-lock.json; last publish 2022-04). ISC. TypeScript→JS.
- **Source**: https://github.com/andersonad/anthro-js — port of z-score part of https://github.com/dirkschumacher/anthro.
- **Deployment**: no usage evidence found (small package).

## How we call it (README)
`require('anthro-js').default({ sex, age, is_age_in_month:false, weight, lenhei, measure, headc, armc, triskin, subskin, oedema })`
— element-wise, one call per case. Note the default export is actually `ena_zscores` (adds an optional clothing-weight
adjustment, off unless `clothing:'y'`), which forwards to `anthro_zscores`.
- sex 1/2 passed as number; age = age_days (days, decimal kept — library rounds with Math.round); oedema passed.
- measure l/h passed; **blank measure → argument omitted → library imputes** (documented): age known → length if
  age < 731 d else height (it then uses WFL/WFH table purely by age, and adjusts ±0.7 only when measure was given and
  contradicts age); age unknown → length if lenhei < 87 cm else height.
- Library also discards measure 'h' for age < 9 months (treated as unknown).

## Indicators
waz, haz, whz, baz, hcz, acz, tsz, ssz (all eight).

## Quirks
- **z-scores rounded to 3 dp** (`round(z, 3)`), and the BMI computed from clenhei is also rounded to 3 dp before use.
- Restricted application ±3 SD rule applied (as in anthro) to weight-based indicators.
- **Age 0 (day of birth) treated as missing** (`age ? … : undefined`, JS falsiness) → all age-based z blank at day 0;
  and because `clenhei` requires a truthy age, **WFL/WFH and BMI are also blank whenever age is 0 or missing**
  (unlike the R package, which computes WFL/H without age).
- Age-in-days rounded to integer to pick the daily row (no interpolation); z set NA when age_in_months ≥ 60.
- WFL/WFH linearly interpolated at 0.1 cm (as anthro).
- Warnings printed to console are suppressed in the adapter.
