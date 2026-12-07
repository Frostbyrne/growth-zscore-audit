**Target:** https://github.com/adblackwell/localgrowth/issues

**Title:** growthRef()/getZ(): a single `sex` value returns NA (rule = 1) or wrong z-scores (rule = 2) for every observation after the first

Thanks for localgrowth. The docs say `sex` may be "a single value or vector of sexes". With a single (scalar) sex, though, only the first observation is scored correctly. Version: localgrowth @ 81ce799bdc6da90d48e5ad8afd6ad0f3b19494d2, R 4.4.2.

```r
library(localgrowth)
age <- c(365, 1461)/365.25; wt <- c(9.6, 16.3)
growthRef(age, wt, sex = c(1,1), type = "Weight", pop = "WHO")           # -0.0437 -0.0235 (correct)
growthRef(age, wt, sex = 1,      type = "Weight", pop = "WHO")           # -0.0437 NA
growthRef(age, wt, sex = 1,      type = "Weight", pop = "WHO", rule = 2) # -0.0437 4.8842
```

**Cause:** in `.matchLMS()` ([R/functions.R L57–L68](https://github.com/adblackwell/localgrowth/blob/81ce799bdc6da90d48e5ad8afd6ad0f3b19494d2/R/functions.R#L57-L68)), `L <- ifelse(sex == "Male", L.M(x), L.F(x))` returns a result of length(sex), which is 1 here.
- With rule = 1, the next statement, `M[sex == "Male" & x < rangeM[1]] <- NA`, uses a logical index of length(x) and pads M with NA.
- With rule = 2, the first child's L/M/S are recycled for every observation.

`getLMS()` already does `if(length(sex)==1) sex <- rep(sex, length(x))` (L204), but `getZ()` and `growthRef()` do not.

**Expected:** −0.0437, −0.0235, the same values WHO software gives.

**Impact:** a silent NA or, with rule = 2, a wrong value. In the example, a normal-weight 4-year-old is reported at +4.9 SD.

**Suggested fix:** add `if (length(sex) == 1) sex <- rep(sex, length(x))` in `getZ()` (or in `.matchLMS()`).

Thank you.
