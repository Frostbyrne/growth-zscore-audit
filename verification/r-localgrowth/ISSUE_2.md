**Target:** https://github.com/adblackwell/localgrowth/issues

**Title:** WHO height-for-age / BMI-for-age: interpolation across the 2-year length/height junction (age 2.0 → midpoint of both tables)

WHO.Height and WHO.BMI combine two WHO tables in one reference: the length table up to day 730 and the height table from day 731. growthRef() interpolates with a spline by default (method = "fmm", [R/functions.R L48–L59](https://github.com/adblackwell/localgrowth/blob/81ce799bdc6da90d48e5ad8afd6ad0f3b19494d2/R/functions.R#L48-L59)). So an age between day 730 and day 731 gets a value between the two tables. Exactly 2.0 years (730.5 d, or 24.0 months) is a common recorded age. Version: localgrowth @ 81ce799, R 4.4.2.

```r
library(localgrowth)
growthRef(2, 81.2, sex = c(1), type = "Height", pop = "WHO")   # -2.0507 (stunted)
```

**Expected:** −1.940 (not stunted). WHO rounds a non-integer age to a whole day and treats 24.0 months as day 731:
- WHO Anthro for PC manual 2011, §3.2.1 p.8
- WHO MGRS 2006, *Methods and development*, p.229

**Impact:** a 22,756-child survey had 722 children at 24.0 months. Of these, 32 change stunting category and 26 change BMI-for-age category.

**Related (documented; mentioned only for awareness):** the WHO weight-for-height table switches at 80.5 cm. WHO instead chooses the table by age: the length table under 731 d, the height table from 731 d.
- This changed the WHZ category of 135 of the 22,756 children.
- Example: a 3-year-old of 78 cm and 8.6 kg gets −1.97, while WHO gives −2.13 (moderate acute malnutrition).
- The spline also over- and undershoots around 80.4/80.5 cm, by up to 0.10 z.

**Suggested fix:** for the WHO tables, round ages to whole days (x × 365.25, halves up) or split the spline at the junction. Optionally, offer an age-based WFL/WFH choice.

Thank you.
