# r-localgrowth

- **Library:** localgrowth (Aaron Blackwell), `growthRef(x, y, sex, type, pop = "WHO")`
- **Version:** 0.1.2.9000, GitHub commit `81ce799bdc6da90d48e5ad8afd6ad0f3b19494d2` (2020-01-22). Not on CRAN.
- **Source:** https://github.com/adblackwell/localgrowth
- **License:** GPL-3
- **Language:** R

## Input mapping
- `x` = age_days / 365.25 (documented unit: years), or lenhei for type "WFH".
- `sex` = 1/2, passed as a full-length vector.
- Types: Weight, Height, BMI, WFH.
- **No measure parameter.** lenhei is pre-adjusted ±0.7 per the WHO convention (none when measure is blank).
- BMI from the adjusted lenhei.
- Documented defaults kept: `method="fmm"` (cubic spline interpolation of L/M/S), `rule=1`.

## Indicators
waz, haz, whz, baz. Not supported: hcz, acz, tsz, ssz.

## Library behaviour noticed (not judged)
- **WFH is one combined table switching from length to height at 80.5 cm** (documented), not by age. Children ≥ 731 d below 80.5 cm get the length table, and children < 731 d at 80.5–110 cm get the height table. There is no WFL/WFH choice. Biggest source of whz differences (about 2,900 rows on survey.csv).
- Cubic-spline interpolation in age/height. At integer days it reproduces the table exactly. Between knots, and across the 730/731 d and 80.4/80.5 cm steps, it differs from linear interpolation.
- No restricted application (plain LMS).
- No oedema handling.
- The tables continue past 5 y (WHO 2007; weight to 10 y), so ages > 1856 d get values.
- **Bug:** `.matchLMS` uses `ifelse(sex == "Male", ...)`, so a scalar `sex` (which the docs allow) returns L/M/S for the first x only, and other rows come out wrong or NA. The adapter passes a full-length sex vector to avoid this.
- Low-profile package (2 stars, last commit 2020). It is included because it ships WHO 2006 LMS tables.
