**Target:** https://github.com/stefvanbuuren/AGD/issues

**Title:** y2z() with who.hgt / who.bmi interpolates across the WHO length/height step at 2 years (age 2.0 → midpoint of the two tables)

Thank you for AGD. NEWS says the package is no longer developed. We are recording this anyway so that users of the bundled WHO references know about it.

In who.hgt and who.bmi, x = 1.9986 (day 730) is the last length-based row and x = 2.0014 (day 731) is the first height-based row. y2z() interpolates L/M/S between rows with approx() ([R/agd.r L418–L421](https://github.com/cran/AGD/blob/0.45.0/R/agd.r#L418-L421)). A child aged exactly 2.0 years (730.5 d, or 24.0 months) therefore gets the midpoint of the length and height references:

```r
library(AGD)                                   # 0.45.0, R 4.4.2
y2z(y = 81.2, x = 2, sex = "M", ref = who.hgt) # -2.051 (stunted)
```

**Expected:** −1.940 (WHO software: −1.94, not stunted). WHO rounds a non-integer age to a whole day and treats 24.0 months as day 731:
- WHO Anthro for PC manual 2011, §3.2.1 p.8.
- WHO MGRS 2006, *Methods and development*, p.229: "the height-based interval starts at 731 days".

**Impact:** 722 of 22,756 children in a real survey were recorded at 24.0 months. Of these, 32 change stunting category and 26 change BMI-for-age category.

**Possible fix:** for the WHO references, round age to whole days (x × 365.25, halves up), or do not interpolate between x = 1.9986 and x = 2.0014. If no code change is planned, a note in the documentation would also help.

**Related, documented:** `tail.adjust = FALSE` is the default, so WHO's restricted application beyond ±3 SD is off unless users ask for it. For example, WFH for a 2-year-old boy of 85 cm and 8.0 kg is −4.952 by default and −4.684 with `tail.adjust = TRUE`; the WHO value is −4.684. A sentence in `?y2z` recommending `tail.adjust = TRUE` for the WHO references would help.

Thank you.
