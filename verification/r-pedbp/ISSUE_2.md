**Target:** https://github.com/dewittpe/pedbp/issues

**Title:** WHO growth standards: lookup uses the table row at or below x (no rounding/interpolation); 24.0 months selects the length reference

Hello. This is a second observation from our comparison of WHO Child Growth Standards implementations. The first was the NA-input report.

**Versions:** pedbp 2.1.0 (CRAN), R 4.4.2.

**What happens:**
- `cppPGSF1()` selects the LMS row whose x is the largest value ≤ the input, and uses it unchanged ([src/growth_standards.cpp L153–L205](https://github.com/cran/pedbp/blob/2.1.0/src/growth_standards.cpp#L153-L205)).
- The WHO tables are indexed by whole days, stored at day/30.4375 months, and by 0.1 cm.
- Non-integer ages therefore take the previous day, and lengths with 2 decimals take the previous 0.1 cm row.
- WHO's software instead rounds age to the nearest day, with halves going up. The WHO Anthro manual, section 3.2.1 p.8, says that when age is "exactly 24 months [730.5 d], the software will derive 731 days". The igrowup SAS macros and the WHO `anthro` R package do the same. WHO's software also interpolates L, M and S linearly between 0.1 cm rows.

This matters most at **exactly 24.0 months**, which is how any age recorded in months converts:
- 24 × 30.4375 = 730.5 days, which falls on the day-730 row.
- That row is the **length** reference. WHO uses day 731, the **height** reference, whose median is 0.67 cm lower.

```r
library(pedbp)
z_length_for_age(81.3, male = 1, age = 24, source = "WHO")         # -2.1285 (WHO: -1.9075)
z_bmi_for_age(9.5 / 0.813^2, male = 1, age = 24, source = "WHO")   # -1.2005 (WHO: -1.4406)
z_weight_for_length(8, male = 1, length = 70.05, source = "WHO")   # -0.6314 (= 70.0 cm; WHO: -0.6480)
```
Expected values come from a high-precision implementation of the WHO method. That implementation is validated against WHO's published SD tables, WHO igrowup SAS output and the WHO `anthro` package.

**Impact:**
- We tested a real survey file of 22,756 children with ages in months. 722 of them are aged exactly 24.0 months.
- Among those 722, the lookup changes the stunting category (HAZ < −2 / −3) for 74 children and the BMI-for-age category for 58.
- Elsewhere the differences are small: |Δz| ≤ 0.03 for ages, and up to 0.07 for 2-decimal lengths.

**Suggested fix:**
- For the WHO source, round age in days to the nearest whole day, halves up, before the lookup. Alternatively, interpolate between rows, but not across the day-730/731 length→height step.
- Interpolate L, M and S between the 0.1 cm rows for weight-for-length/height.
- If the step lookup is intended, a sentence in `?growth-standards` would help users.

**Related, documented:** the WHO standards prescribe a "restricted application" of the LMS method beyond ±3 SD for weight-for-age, weight-for-length/height and BMI-for-age (WHO 2006 *Methods and development*, ch.7 pp.302–303). pedbp uses the plain LMS formula, as the vignette states. Results for |z| > 3 therefore differ from WHO software. For example, WAZ for a 365-day-old boy weighing 6 kg is −4.28 in pedbp and −4.14 per WHO, and WLZ for 5.5 kg at 70 cm is −5.59 versus −5.16. This does not change the ±3 classification, but it does change which values pass the WHO plausibility flags. You may want to offer the restricted formula as an option for `source = "WHO"`, or note it in the docs.

Thanks again for maintaining the package.
