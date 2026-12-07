# r-growthstandards

- **Library:** growthstandards (ki-tools, formerly HBGDki/hbgd), `who_value2zscore()`
- **Version:** 0.1.7, GitHub commit `d06a4898c286a3ab9111a5e3525c3b9d0e9ae8aa` (2025-07-21). Not on CRAN.
- **Source:** https://github.com/ki-tools/growthstandards
- **License:** MIT
- **Language:** R

## Input mapping
- `sex` = "Male"/"Female".
- Age/value pairs use x_var "agedays", with y_var wtkg / bmi / hcircm / muaccm / tsftmm / ssftmm. Age is in days and may be decimal.
- **haz:** the library takes measure through y_var: "lencm" (measured lying), "htcm" (measured standing) or "lenhtcm" (unknown). It applies the ±0.7 switch at 730/731 itself. Raw lenhei is passed.
- **Blank measure → "lenhtcm"**: length table < 731 d, height table ≥ 731 d, no adjustment.
- **whz:** `who_value2zscore(x=lenhei, y=weight, x_var="lencm"|"htcm", y_var="wtkg")`. The table is chosen by age (< 731 → wtkg_lencm, 45–110; else wtkg_htcm, 65–120). The library does no measure handling for these, so lenhei is pre-adjusted ±0.7 (none when measure is blank).
- BMI = weight / (adjusted lenhei)^2; NA when lenhei <= 0.

## Indicators
All 8.

## Library behaviour noticed (not judged)
- Restricted application beyond ±3 only for y_var wtkg and bmi (waz, whz, baz). **Not for MUAC, triceps or subscapular**, which differ from gigs/anthro for |z| > 3.
- **No upper age cutoff at 1856 d.** `who_coefs` splices the WHO 2007 reference on (wtkg to 3683 d, htcm/bmi to 6970 d), so z-scores are returned for ages > 1856 d.
- Decimal ages: linear interpolation between daily rows, including across the 730/731 d length→height step.
- Values differ from anthro/cdcanthro/childsds by about 1e-7 (e.g. waz −0.639588285 vs −0.639588404). The library is exact for its own table (L 0.0913, M 8.9109, S 0.10881 at day 275 M), so the other packages must carry slightly different LMS digits. Worth checking against the reference.
- Prints an "outside the range of the standard" message for out-of-range x (suppressed).
- No oedema handling.

## Verification
See `verification/r-growthstandards/`. Note: for y_var "lenhtcm" at 730 < age < 731 the library itself subtracts 0.7 cm (inconsistent day thresholds), see ISSUE_1 there.
