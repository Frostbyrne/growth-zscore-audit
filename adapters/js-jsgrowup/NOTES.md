# js-jsgrowup — jsgrowup (Global Strategies), JS port of pygrowup

- **Library**: `jsgrowup` **0.8.0** (npm, pinned in package-lock.json; last publish 2022). BSD-3-Clause. JavaScript.
- **Source**: https://github.com/GlobalStrategies/jsgrowup (port of https://github.com/ewheeler/pygrowup).
- **Deployment**: Global Strategies' JS port, used in mobile/offline nutrition tools; pygrowup lineage is what
  RapidSMS/UNICEF child-nutrition SMS projects used. No usage figure found.

## How we call it (as `demo.js`)
`new Calculator(adjustHeightData=false, adjustWeightScores=false, tables)` — the demo's defaults (README gives no other
guidance), then `calc.zscoreForMeasurement(indicator, measurement, ageInMonths, sex, height)`.
- sex 1→'M', 2→'F' (library accepts only M/F/m/f).
- ageInMonths = age_days / 30.4375 (decimal; the demo passes 22.45).
- WFL vs WFH indicator: `measure` l→`wfl`, h→`wfh`. **Blank measure**: the library has no default (caller must choose the
  indicator), so we choose by age: age_days/30.4375 < 24 → `wfl`, otherwise `wfh` (unknown age → `wfl`). The library itself then
  re-routes `wfl` with height > 86 cm to the WFH table and `wfh` with height < 65 cm to the WFL table.
- BMI: library expects the caller to pass BMI as the measurement; we pass weight/(lenhei_cm/100)^2, unadjusted.
- hcz from headc_cm. oedema not supported (ignored).

## Indicators
waz, haz, whz, baz, hcz. **Unsupported**: acz, tsz, ssz.

## Quirks (from source + sample run)
- **Restricted application (±3 SD rule) is OFF by default** (`adjustWeightScores=false`): raw LMS z beyond ±3 for WFA/WFL/BMI.
  When enabled it is triggered on the *2-dp rounded* z.
- **Results rounded to 2 dp** (`toDecimalPlaces(2)`), computed with decimal.js.
- **Age < 1 month rejected**: `parseInt(ageInMonths) === 0` → "Invalid age" error → all age-based z blank for infants
  < 30.4 days. (WFL also blank for them because the same check runs for every indicator; we pass age 1 only when age is unknown.)
- Age lookup: no interpolation. ≤ 13 weeks (weeks = months*30.4374/7) → floor(week) row of the 0–13-week tables; else
  floor(month) row of the monthly tables (so a child aged 11.97 months uses month 11).
- WFL/WFH: height rounded to nearest 0.5 cm, no interpolation; heights < 45 or > 120 error.
- `adjustHeightData` (off by default) adds 0.7 to the *weight* for wfh, and the WFL branch subtracts 0.7 from the
  measurement (weight) only if it is between 65.7 and 120.7 — i.e. the length/height adjustment is applied to the wrong
  variable (no effect at default settings for realistic weights).
- HFA uses the combined 0–5 y table with no measure adjustment (no measure argument).

## Verification change (2026-12-07)

WFL/WFH choice changed from `age_days < 731` (unrounded) to `age_days/30.4375 < 24`, which is
exactly WHO's rule (rounded day < 731; 730.5 d = 24.0 months → WFH). The old rule sent 730.5-d
children (722 in survey.csv) to WFL — an adapter artefact. cases + survey re-run.
See verification/_shared/pygrowup-family.md.
