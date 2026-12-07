**Target:** https://git.sc.uni-leipzig.de/my221hepi/childsds/-/issues (the BugReports field in DESCRIPTION; this host was unreachable from our machine on 2026-12-07, so please check it before filing). GitHub mirror: https://github.com/mvogel78/childsds/issues

**Title:** who.ref: sds() interpolates across the WHO length/height step, so a child aged exactly 2.0 years gets a reference halfway between the two tables

Thank you for childsds. We have been cross-checking implementations of the WHO Child Growth Standards and noticed the following for the who.ref items "height" and "bmi". Versions: childsds 0.9.11, gamlss.dist 6.1.11, R 4.4.2.

`sds()` interpolates the parameters linearly in age with `approx()` ([R/sdsvals.r L59–L68](https://github.com/cran/childsds/blob/0.9.11/R/sdsvals.r#L59-L68)).
- In the WHO tables, day 730 (x = 1.998631) is the last length-based row, with M = 87.8018.
- Day 731 (x = 2.001369) is the first height-based row, with M = 87.1303.
- An age of exactly 2.0 years (730.5 days, or 24.0 months, a very common recorded age) therefore receives the average of the length and height references. No WHO tool defines such a reference.

**Minimal example:**
```r
library(childsds); data(who.ref)
sds(81.2, age = 2, sex = "male", male = "male", female = "female", item = "height", ref = who.ref)
# -2.0507  (stunted)
sds(81.2, age = 731/365.25, sex = "male", male = "male", female = "female", item = "height", ref = who.ref)
# -1.9402
```

**Expected:** −1.9402. WHO software reports −1.94, i.e. not stunted.
- WHO rounds a non-integer age to a whole day. The WHO Anthro for PC manual (2011, §3.2.1 p.8) says: "when age is imported as exactly 24 months [730.5 d], the software will derive 731 days and not 730.5".
- The 2006 *Methods and development* report says (p.229): "the length-based interval ends at 730 days and the height-based interval starts at 731 days".
- WHO's igrowup macros and the `anthro` R package do the same.

**Impact:** in a real survey of 22,756 children, 722 were recorded at 24.0 months. For these children HAZ is about 0.11 too low and BMI-for-age is off by about 0.13. 32 of them change stunting category and 26 change BMI category.

**Suggested fix:** for who.ref, round the age to a whole day (age × 365.25, halves up) before interpolating. At a minimum, do not interpolate across the 730/731-day boundary.

Thank you for considering this.
