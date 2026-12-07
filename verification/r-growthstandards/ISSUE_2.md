**Target:** https://github.com/ki-tools/growthstandards/issues

**Title:** WHO MUAC-, triceps- and subscapular-skinfold-for-age z-scores: restricted application beyond ±3 SD not applied

Hello. This is a second observation from our comparison of WHO Child Growth Standards implementations.

**Version:** growthstandards 0.1.7 (commit d06a4898c286a3ab9111a5e3525c3b9d0e9ae8aa), R 4.4.2.

`who_value2zscore()` applies WHO's "restricted application of the LMS method" (z beyond ±3 computed from the SD2–SD3 distance) only when `y_var %in% c("wtkg", "bmi")`. See [R/standard_who.R L297–L309](https://github.com/ki-tools/growthstandards/blob/d06a4898c286a3ab9111a5e3525c3b9d0e9ae8aa/R/standard_who.R#L297-L309); the same restriction appears in `who_centile2value()` at L103.

The WHO standards prescribe the same procedure for **arm-circumference-, triceps-skinfold- and subscapular-skinfold-for-age** (WHO MGRS 2007, *Head circumference-for-age, arm circumference-for-age, triceps skinfold-for-age and subscapular skinfold-for-age: Methods and development*, ch.7 pp.210–212). WHO's published ±4 SD tables for these indicators can only be reproduced with the restricted rule. `anthro` and igrowup both apply it.

```r
library(growthstandards)
who_muaccm2zscore(365, 11.0, sex = "Male")   # -3.6555   WHO: -3.6190
who_tsftmm2zscore(365, 4.0,  sex = "Male")   # -3.7715   WHO: -3.6440
who_ssftmm2zscore(365, 3.5,  sex = "Male")   # -4.0500   WHO: -3.8490
```

**Impact:**
- The ±3 category cannot change, because both values are on the same side of −3/+3.
- Numeric z-scores beyond ±3 are off by 0.04–0.2 at realistic values (above: a MUAC of 11 cm is a common SAM-range value).
- At extreme inputs they are off by many z units: up to 37 z in our survey data. This affects plausibility flagging (|z| > 5) and any analysis that uses the continuous z.

**Suggested fix:** extend the condition to `y_var %in% c("wtkg", "bmi", "muaccm", "tsftmm", "ssftmm")`, in both `who_value2zscore()` and `who_centile2value()`.

Thanks!
