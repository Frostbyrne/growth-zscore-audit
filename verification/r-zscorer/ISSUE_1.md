**Target:** https://github.com/nutriverse/zscorer/issues

**Title:** Age of exactly x.5 days is rounded to the even day (24.0 months = 730.5 d → day 730), so length-based standards are used where WHO uses height-based ones

Thank you for zscorer. We have been comparing implementations of the WHO Child Growth Standards with WHO's published tables and with WHO's own software (Anthro, the igrowup SAS macros, the `anthro` R package). We found a difference at ages that end in exactly half a day.

**Versions:** zscorer 0.3.1 (CRAN), R 4.4.2. GitHub main (c9ae0c9) and branch v0.3.1.9000 have the same code.

**What happens:**
- `getWGSR()` rounds age with `round()` ([R/addWGSR.R L294–L300](https://github.com/cran/zscorer/blob/0.3.1/R/addWGSR.R#L294-L300)). R's `round()` rounds an exact .5 to the even neighbour.
- `?addWGSR` suggests converting months to days with `agemons * (365.25 / 12)`. For a child of 24.0 months that gives exactly 730.5 days, which `round()` turns into 730.
- The child is then scored on the length-for-age and length-based BMI tables, and the ±0.7 cm switch at 731 days is not applied.
- The same happens at 1704.5 days. At 90.5 days, MUAC- and skinfold-for-age become NA.

**Repro:**
```r
library(zscorer)  # 0.3.1
d <- data.frame(sex = 1, age = 24 * (365.25 / 12), weight = 13.9, height = 88.7)
addWGSR(d, "sex", "height", "age", index = "hfa")$hfaz                        # 0.29
addWGSR(d, "sex", "weight", "height", thirdPart = "age", index = "bfa")$bfaz  # 1.44
```

**Expected:** HAZ 0.51 and BAZ 1.22. These are the values zscorer itself gives with `age = 731`. The WHO Anthro manual (2011), §3.2.1 p.8, says that for an age of exactly 24 months "the software will derive 731 days and not 730.5". igrowup (`round()` in SAS, which rounds halves away from zero) and `anthro` (`round_up()`) both round half up.

**Impact:** we ran a real survey of 22,756 children whose ages were recorded in months. 722 of them (3.2 %) were exactly 24.0 months old. Compared with WHO, 74 of these children change stunting category and 57 change BMI-for-age category.

**Suggested fix:** round half up, e.g. `floor(x + 0.5)`, in the places where age is rounded.

Thank you for considering this.
