**Target:** https://github.com/ropensci/gigs/issues

**Title:** WHO standards at fractional ages near 24 months: LMS interpolated across the length/height step, and WFL/WFH split on unrounded age (730.5 d)

Hello, and thank you for gigs. We are comparing open-source implementations of the WHO Child Growth Standards against a high-precision reference. That reference is validated against WHO's published SD tables, WHO igrowup SAS output and the WHO `anthro` package. gigs agrees with it to floating-point precision at integer ages. Fractional ages are where the two differ, and the difference is clinically relevant only around 730/731 days.

**Version:** gigs 0.5.2.9000, GitHub commit fb58fe6596d4b289d5362c5efe00f882984d3186; R 4.4.2.

An age recorded as exactly 24.0 months converts to 24 × 30.4375 = **730.5 days**. In our test survey of 22,756 children, 722 are at exactly that age. At that age gigs does two things that differ from WHO software:

1. **`value2zscore(..., acronym = "lhfa")`, `gigs_lhaz()` and `"bfa"` interpolate L, M, S between day 730 and day 731.**
   - The interpolation is done with `approx()` in `retrieve_coefficients()` ([R/coefficients.R L42–L55](https://github.com/ropensci/gigs/blob/fb58fe6596d4b289d5362c5efe00f882984d3186/R/coefficients.R#L42-L55)).
   - Day 730 is the *length* reference and day 731 the *height* reference. Their medians differ by about 0.7 cm, because of the standards' length–height offset.
   - The interpolated value therefore corresponds to neither measurement position.
2. **`gigs_wlz()` and `classify_wasting()` choose weight-for-length when `age_days < 731`**, on the unrounded age ([R/gigs_zscoring.R L245–L246](https://github.com/ropensci/gigs/blob/fb58fe6596d4b289d5362c5efe00f882984d3186/R/gigs_zscoring.R#L245-L246)). So 730.5 d gives WFL.

WHO software rounds age to the nearest whole day, with halves going up, before any lookup. The WHO Anthro manual (v3.2.2, section 3.2.1 p.8) says: "when age is imported as exactly 24 months, the software will derive 731 days and not 730.5". igrowup SAS uses `round()`, and `anthro` uses `round_up()`. Day 731 means the height reference and WFH.

```r
library(gigs)
value2zscore(81.3, 730.5, sex = "M", family = "who_gs", acronym = "lhfa")  # -2.0179  WHO: -1.9075
value2zscore(81.3, 730,   sex = "M", family = "who_gs", acronym = "lhfa")  # -2.1285  (length ref)
value2zscore(81.3, 731,   sex = "M", family = "who_gs", acronym = "lhfa")  # -1.9075  (height ref)
gigs_wlz(weight_kg = 9.9, lenht_cm = 85, age_days = 730.5, gest_days = 280, sex = "M")
#  -1.8812 (WFL)   WHO: -2.0771 (WFH) -> not wasted vs. moderately wasted
```

**Impact** in the survey above (722 children at 730.5 d):
- Stunting category changes for 32 children.
- BMI-for-age category changes for 26 children.
- Wasting category changes for 39 children via the WFL/WFH split.

Away from 730/731, interpolating between days changes z by at most about 0.05. We regard that as a legitimate choice, since the WHO report is silent and your note cites Kiger & Taylor (2015).

**Suggested fix** (any of these):
- For the WHO Child Growth Standards, round `age_days` to the nearest day, halves up, before looking up coefficients, as WHO software does.
- At minimum, do not interpolate `lhfa`/`bfa` coefficients across the day-730/731 boundary, and base the WFL/WFH split in `gigs_wlz()`/`classify_wasting()` on the rounded day.
- If the current behaviour is intended, a note in `?value2zscore` / `?gigs_wlz` about fractional ages around 731 days would help users who convert ages from months.

Thank you for considering this.
