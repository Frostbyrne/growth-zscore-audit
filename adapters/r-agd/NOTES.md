# r-agd

- **Library:** AGD (Analysis of Growth Data, Stef van Buuren), `y2z()` with the bundled refs who.wgt, who.hgt, who.bmi, who.hdc, who.wfl, who.wfh
- **Version:** 0.45.0 from CRAN, P3M snapshot 2026-12-01
- **Source:** https://github.com/stefvanbuuren/AGD
- **License:** GPL-2 | GPL-3
- **Language:** R

## Input mapping
- `x` = age_days / 365.25 (refs are in years); `sex` = "M"/"F".
- **No measure parameter.** lenhei is pre-adjusted ±0.7 per the WHO convention (none when measure is blank).
- WFL (who.wfl, 45–110) vs WFH (who.wfh, 65–120) chosen by age < 731 d.
- BMI from the adjusted lenhei.
- Documented defaults kept: `dist="LMS"`, `dec=3`, `tail.adjust=FALSE`.
- The 731-day tests for the ±0.7 cm adjustment and the WFL/WFH choice use the age rounded half-up to a whole day (WHO rule; `who_day()` in r-common). Before 2026-12-07 they used the raw decimal age, which sent the 722 survey children aged exactly 24.0 months (730.5 d) to the length side: an adapter artefact, now fixed.
- BMI is computed by the adapter, so it is set to NA when the (adjusted) length is ≤ 0. Earlier, the adapter's own arithmetic turned length 0 / −75 into BMI = Inf / a positive value.

## Indicators
waz, haz, whz, baz, hcz. Not supported: acz, tsz, ssz (no WHO refs bundled).

## Library behaviour noticed (not judged)
- **Rounds output to 3 decimals by default** (`dec = 3`).
- **The WHO restricted application is off by default.** It exists as `tail.adjust = TRUE`, but a typical call does not get it.
- The LMS formula switches to log(y/M)/S when |L| < 0.01, an approximation used near L≈0 (some WHO weight-for-age L values are in that range).
- The age grid is day/365.25 **rounded to 4 decimals**, so integer-day inputs are linearly interpolated between slightly shifted knots. Expect small differences.
- The tables continue past 5 y with WHO 2007 monthly rows (wgt to 10 y, hgt/bmi to 19 y), so ages > 1856 d get values. The interpolation from 1856 d to the next row spans different references.
- No oedema handling. Missing sex → NA.
