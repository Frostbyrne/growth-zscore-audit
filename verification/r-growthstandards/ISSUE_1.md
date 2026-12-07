**Target:** https://github.com/ki-tools/growthstandards/issues

**Title:** who_value2zscore(): length/height adjustment between 730 and 731 days uses inconsistent thresholds ("lenhtcm" at 730.5 d gets −0.7 cm)

Hello, and thank you for growthstandards. We are comparing open-source implementations of the WHO Child Growth Standards against a high-precision reference. That reference is validated against WHO's published SD tables, WHO igrowup SAS output and the WHO `anthro` package. We found an inconsistency in the length/height handling for ages between 730 and 731 days.

**Version:** growthstandards 0.1.7, GitHub commit d06a4898c286a3ab9111a5e3525c3b9d0e9ae8aa; R 4.4.2.

In `who_value2zscore()` ([R/standard_who.R L243–L264](https://github.com/ki-tools/growthstandards/blob/d06a4898c286a3ab9111a5e3525c3b9d0e9ae8aa/R/standard_who.R#L243-L264)), three different tests are applied to the unrounded age:
- `y_var == "lenhtcm" & x < 731` → treated as `"lencm"`
- `y_var == "htcm" & x <= 730` → +0.7 cm
- `y_var == "lencm" & x > 730` → −0.7 cm

For 730 < x < 731, a measurement of unknown position (`"lenhtcm"`) is first classed as a length. It then has 0.7 cm subtracted, as if it were a length taken at ≥ 731 days. Any age recorded as exactly 24.0 months gives x = 24 × 30.4375 = 730.5, so this affects every child recorded at 24 months.

```r
library(growthstandards)
who_lenhtcm2zscore(730.5, 81.3, sex = "Male")  # -2.2470   WHO: -1.9075
who_htcm2zscore(730.5, 81.3, sex = "Male")     # -2.0179   WHO: -1.9075
who_htcm2zscore(730.4, 81.3, sex = "Male")     # -2.0400   WHO: -1.8993 (day 730: +0.7 cm expected)
who_lencm2zscore(730.4, 81.3, sex = "Male")    # -2.2691   WHO: -2.1285 (day 730: no adjustment expected)
```

**WHO convention:**
- Age is rounded to the nearest whole day, halves up. The WHO Anthro manual (v3.2.2, section 3.2.1 p.8) says that "when age is imported as exactly 24 months [730.5 d], the software will derive 731 days". The igrowup SAS macro uses `round()`, and `anthro` uses `round_up()`.
- The rounded day then decides length (< 731) versus height (≥ 731) and the ±0.7 cm conversion (Anthro manual 3.2.3).
- When the position is unknown, no conversion is made.

**Interpolation across the step:**
- The second line above shows the lookup itself interpolates L, M, S between day 730, which is the length reference, and day 731, the height reference, via `approx()` (L283–L293).
- At 730.5 days that blends the two references, giving a median halfway between the length and height medians.
- WHO software uses one day's row and does not interpolate.

**Impact:** on a real survey file of 22,756 children whose ages were recorded in months, all 722 children aged exactly 24.0 months are affected.
- HAZ is up to 0.34 z too low.
- Stunting category (< −2 / < −3) changes for 122 children. 32 of these changes come from the interpolation alone; the rest come from the extra −0.7 cm.
- BMI-for-age (`y_var = "bmi"`) is not affected by the ±0.7 cm logic, but at 730.5 d its interpolation across the length/height step changes the category for 26 children.

**Suggested fix:**
- Round `agedays` once, to the nearest day with halves up, and use a single threshold: day < 731 means the length side. Base both the `"lenhtcm"` table choice and the ±0.7 cm adjustment on that rounded day.
- Apply no adjustment to `"lenhtcm"` at all.
- Optionally, avoid interpolating `htcm_agedays` coefficients between day 730 and day 731.

Thank you for considering this.
