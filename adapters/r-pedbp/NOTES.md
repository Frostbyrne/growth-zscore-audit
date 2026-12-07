# r-pedbp

- **Library:** pedbp (Pediatric Blood Pressure; it also ships CDC and WHO growth-standard distribution functions)
- **Functions:** `z_weight_for_age`, `z_length_for_age`, `z_weight_for_length`, `z_weight_for_height`, `z_bmi_for_age`, `z_head_circumference_for_age`, all with `source = "WHO"`
- **Version:** 2.1.0 from CRAN, P3M snapshot 2026-12-01
- **Source:** https://github.com/dewittpe/pedbp
- **License:** GPL-2
- **Language:** R + C++ (Rcpp)

## Input mapping
- `male` = 1/0; `age` = age_days / 30.4375 (the documented unit is months, and the WHO daily rows are stored at day/30.4375).
- haz uses `z_length_for_age`. With the WHO source it covers 0–61 months (length < 24 mo, height after). `z_height_for_age` with the WHO source starts at 61 months, so it is not usable under 5.
- **No measure parameter.** lenhei is pre-adjusted ±0.7 per the WHO convention (none when measure is blank).
- WFL/WFH table chosen by age (< 731 d).
- BMI from the adjusted lenhei; NA when lenhei <= 0.

## Indicators
waz, haz, whz, baz, hcz. Not supported: acz, tsz, ssz.

## Library behaviour noticed (not judged)
- **Step-function lookup, no interpolation:** x is matched to the tabulated row at or below it. For example, 70.05 cm uses the 70.0 row, and 334.8125 d uses day 334. Integer days map exactly; this was checked for all days 0–1856.
- **No restricted application.** Plain LMS everywhere, so waz/whz/baz diverge for |z| > 3.
- **NA x returns a non-NA z-score.** For example, `z_weight_for_length(9, 1, NA, source="WHO")` gives 11.39, and `z_weight_for_age(10,1,NA)` gives 9.13. In survey.csv, id 18338 (lenhei blank) gets whz = 10.59. The adapter passes this through as the library's output.
- Out-of-range x → NaN plus a warning (written blank). Negative age → NaN.
- No upper age cutoff at 1856 d: WFA continues on WHO 2007 monthly rows to 120 months, and BMI to 228 months.
- No oedema handling.
- The default `source` is "CDC" (option `pedbp_pgs_source`). A user who forgets `source="WHO"` gets CDC 2000.

## Verification
See `verification/r-pedbp/` (NA-x bug, step lookup, repros, issue drafts).
