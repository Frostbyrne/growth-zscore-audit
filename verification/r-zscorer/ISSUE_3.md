**Target:** https://github.com/nutriverse/zscorer/issues

**Title:** MUAC-for-age: duplicate reference rows at 1825 and 1855 days give wrong z-scores on those two days

**Versions:** zscorer 0.3.1 (CRAN), R 4.4.2.

Version 0.3.1 added the Berkley et al. MUAC-for-age extension up to 19 years. Since then, the internal `wgsrData` has two rows per sex for `index == "mfa"` at `given` = 1825 and at `given` = 1855: the WHO row and the extension row.

`approx(..., ties = "ordered")` ([R/addWGSR.R L360–L364](https://github.com/cran/zscorer/blob/0.3.1/R/addWGSR.R#L360-L364)) then uses the extension's L/M/S for children whose rounded age is exactly 1825 or 1855 days. Neighbouring days are not affected.

**Repro:**
```r
library(zscorer)  # 0.3.1
w <- zscorer:::wgsrData; w[w$index == "mfa" & w$given %in% c(1825, 1855), ]
getWGSR(1, 12.91, 1824, index = "mfa")  # -3.002
getWGSR(1, 12.91, 1825, index = "mfa")  # -3.107  (WHO: -3.003)
getWGSR(1, 12.91, 1826, index = "mfa")  # -3.003
getWGSR(1, 11.70, 1825, index = "mfa")  # -4.302  (WHO: -4.136)
```

**Expected:** −3.003 and −4.136. These come from the WHO MUAC-for-age row for boys at day 1825 (L −0.3978, M 16.5178, S 0.08623) in WHO's expanded tables. They match `anthro` and WHO's published SD tables.

**Impact:**
- The error is about 0.05 z at −2 SD and about 0.1 z at −3 SD, and up to 0.37 at extreme values.
- That is enough to change a SAM/MAM classification by MUAC-for-age.
- Only children aged exactly 1825 or 1855 days are affected.

**Suggested fix:** drop the extension rows that duplicate WHO ages (≤ 1856 days), or de-duplicate `wgsrData` before calling `approx()`.

Thank you for considering this.
