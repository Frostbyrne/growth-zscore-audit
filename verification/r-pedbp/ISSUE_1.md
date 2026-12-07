**Target:** https://github.com/dewittpe/pedbp/issues

**Title:** Growth-standard z/p functions return a value instead of NA when age or length/height is NA

Hello, and thank you for pedbp. We use its WHO growth-standard functions in a comparison of open-source implementations of the WHO Child Growth Standards.

We noticed that a missing `age` (or `length`/`height`) does not give `NA`. It gives a finite z-score, which is computed from the first row of the lookup table (age 0 or length 45 cm).

**Versions:** pedbp 2.1.0 (CRAN), R 4.4.2 (rocker/r-ver:4.4.2), Linux x86_64.

**Minimal example**
```r
library(pedbp)
z_weight_for_age(10, male = 1, age = NA_real_, source = "WHO")        # 9.128641  (expected NA)
z_weight_for_age(10, male = 1, age = 0,        source = "WHO")        # 9.128641  (same value: age-0 row)
z_length_for_age(80, male = 1, age = NA_real_, source = "WHO")        # 15.9081   (expected NA)
z_bmi_for_age(16, male = 1, age = NA_real_, source = "WHO")           # 1.8005    (expected NA)
z_head_circumference_for_age(46, male = 1, age = NA_real_, source = "WHO")  # 9.0833 (expected NA)
z_weight_for_length(9, male = 1, length = NA_real_, source = "WHO")   # 11.39363  (= value at 45 cm; expected NA)
z_weight_for_age(c(10, 10), male = 1, age = c(12, NA), source = "WHO") # 0.330 9.129 -- no warning
```
The CDC source behaves the same way, since the code path is shared.

**Expected:** `NA`, as `NA` input gives for `q`/`p` and as R's distribution functions do. Without an age, the WHO method defines no age-based z-score (WHO Anthro manual, section 3.2.1).

**Cause (as far as we can tell):** in `cppPGSF1()` ([src/growth_standards.cpp L153–L205](https://github.com/cran/pedbp/blob/2.1.0/src/growth_standards.cpp#L153-L205)):
- The range checks `x < min(LUT.col(0))` and `x > max(LUT.col(0))` are both false when `x` is NaN.
- Every comparison in the binary search is also false, so `left` stays at row 0.
- The z-score is then computed with that row's L, M, S.

**Impact:**
- In data frames with some missing ages, which is common in survey data, these rows get plausible-looking numbers instead of NA. For example, a BMI z of 1.8 cannot be recognised as an error.
- The rows then enter prevalence estimates.
- In our test set this produced 388 spurious WAZ/HAZ/BAZ values and 484 spurious WLZ values (rows with no age or no length).

**Suggested fix:** at the top of `cppPGSF1()`, return `NA_REAL` when `ISNAN(x) || ISNAN(qp)`. Alternatively, do the same check in the R wrappers. A test such as `expect_true(is.na(z_weight_for_age(10, 1, NA, source = "WHO")))` would guard it.

Thank you for considering this.
