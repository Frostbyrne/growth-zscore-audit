**Target:** same as ISSUE_1. The BugReports field points to https://git.sc.uni-leipzig.de/my221hepi/childsds/-/issues; the GitHub mirror is https://github.com/mvogel78/childsds/issues.

**Title:** who.ref z-scores beyond ±3 SD do not follow WHO's restricted LMS method (and become ±Inf beyond ~8.3 SD)

childsds 0.9.11 computes z = qnorm(pBCCG(y)) for who.ref ([R/sdsvals.r L68–L74](https://github.com/cran/childsds/blob/0.9.11/R/sdsvals.r#L68-L74)). WHO defines z-scores beyond ±3 SD differently for these indicators: weight-for-age, weight-for-length/height, BMI-for-age, and MUAC-, triceps- and subscapular-skinfold-for-age. For them WHO uses the "restricted application of the LMS method":
- WHO MGRS 2006, *Methods and development*, ch.7 pp.302–303
- WHO MGRS 2007, ch.7 pp.210–212

WHO's published ±4 SD tables follow that rule. Versions tested: childsds 0.9.11, gamlss.dist 6.1.11, R 4.4.2.

**Examples:**
```r
library(childsds); data(who.ref)
sds(8.0, age = 85.0, sex = 1, male = 1, female = 2, item = "wfl", ref = who.ref)
# -4.952; WHO -4.684
sds(45.5, age = 1766/365.25, sex = 2, male = 1, female = 2, item = "sfsubscap", ref = who.ref)
# 4.031; WHO 6.953
sds(77.4, age = 1826/365.25, sex = 1, male = 1, female = 2, item = "weight", ref = who.ref)
# Inf; WHO 16.39
```

**Impact:**
- Categories at −3/−2/+2/+3 are unaffected, because both methods agree on which side of ±3 a value falls.
- The z-scores of severely wasted children, and survey statistics such as the mean and SD, differ from WHO software. In our test survey, 1,667 of 22,756 children had a different WAZ.
- Values beyond about 8.3 SD come out as ±Inf.

**Suggestion:** apply the WHO restricted rule for these items, with SD3/SD2 computed from the interpolated L, M, S. Alternatively, document that who.ref z-scores beyond ±3 SD differ from WHO's.

**Side note:** the printed titles of the who.ref items "wfl" and "wfl2" are both "Weight for length (65-120 cm)", but "wfl2" covers 45–110 cm.

Thank you.
