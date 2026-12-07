# r-cdcanthro

- **Library:** cdcanthro (CDC DNPAO), `who_z()`, the package's WHO Child Growth Standards function. `cdc_z()` is CDC 2000 and is out of scope.
- **Version:** 0.6.0 from CRAN, P3M snapshot 2026-12-01
- **Source:** https://github.com/CDC-DNPAO/cdcanthro
- **License:** GPL-3
- **Language:** R (data.table)

## Input mapping
- `data.frame(sex=1/2, agedays=age_days, wt, lenhei, headc)` → `who_z(df, agedays=agedays, wt=wt, lenhei=lenhei, headc=headc)`.
- BMI is left for the library to compute.
- **No measure parameter.** The docs say lenhei must be length at ≤ 730 d and height after, so lenhei is pre-adjusted ±0.7 per the WHO convention. Blank measure → none. The 731-day test uses `round(age_days)`, the same day that `who_z()` itself uses after rounding (R `round()`, half to even). This keeps a length-adjusted value from reaching a height table, or the reverse, at x.5 days (2026-12-07; it changed 31 cases.csv rows, all at 730.5 d, and no survey rows).
- The adapter checks that row order is preserved.

## Indicators
waz, haz, whz (**weight-for-length only, ≤ 730 d**), baz, hcz.
Not supported: acz, tsz, ssz, and weight-for-height (whz is NA for age > 730 d).

## Library behaviour noticed (not judged)
- Non-integer agedays are rounded with R `round()` (half to even, e.g. 730.5 → 730), with a warning.
- **Every metric is NA for age > 1826 d** (documented). The WHO table goes to 1856.
- WFL only for ≤ 730 d and 45–110 cm. The WFL table is pre-interpolated to 0.01 cm, and other lengths are linearly interpolated.
- Restricted application for waz/wfl/bmi only.
- No oedema handling. Zero or negative measurements → NA.
