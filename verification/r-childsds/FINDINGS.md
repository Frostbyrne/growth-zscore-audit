# r-childsds — verification findings

- **Package:** childsds 0.9.11 (CRAN P3M 2026-12-01), `sds()` with who.ref; gamlss.dist 6.1.11. Source: https://github.com/cran/childsds/tree/0.9.11. BugReports: https://git.sc.uni-leipzig.de/my221hepi/childsds/-/issues (unreachable 2026-12-07 — check by hand before filing).
- **Fairness:** the call matches the man-page example. No measure/oedema/WFL-WFH logic in the package, so the adapter applies WHO rules. Age in years (who.ref knots at day/365.25).
- **Model:** with RC1–RC7 on, reproduces childsds to ≤ 2.1e-6 for |z| < 6.

| # | root cause | ind | cases rows/fx/fb | survey rows/fx/fb | sev | status | repro |
|---|---|---|---|---|---|---|---|
| 1 | Linear interpolation in age across the 730→731 length/height step: 2.0 y = 730.5 d gets the mean of two references (WHO: day 731) | haz baz | haz 168/7/7, baz 168/11/11 (max 0.111/0.134) | haz 722/32/32, baz 719/26/25 | HIGH | NEW | repro_1.R, ISSUE_1.md |
| 2 | No restricted rule (qnorm(pBCCG) = plain LMS) | waz whz baz acz tsz ssz | ~10k rows each; 0 flips; max 10.0/16.6/12.3/2.42/5.58/14.35 | 1667/599/670/375; 0 flips | MEDIUM | NEW | repro_2.R, ISSUE_2.md |
| 3 | pBCCG returns 0/1 for |z| ≳ 8.3 → ±Inf | all | NA waz 16, haz 272, whz 465, baz 497 | 25/175/1/3 | LOW | NEW | repro_2.R |
| 4 | Day interpolation for other decimal ages | age-based | max 0.046 | max 0.014 | LOW | WHO ambiguity | – |
| 5 | NA for age in (1856, 1856.5) or [90.5, 91) | age-based | 22 | 0 | LOW | – | – |
| 6 | No oedema handling | waz whz baz | 120 | 38/35/38 | LOW | – | – |
| 7 | BCCG truncation term | ssz | ≤ 0.0063 | ≤ 2e-6 | LOW | design | – |
| 8 | Items wfl and wfl2 both titled "Weight for length (65-120 cm)"; wfl2 is actually 45–110 | whz | – | – | LOW (doc) | NEW | repro_3.R |

Source: https://github.com/cran/childsds/blob/0.9.11/R/sdsvals.r#L59-L74. Day 730 M = 87.8018 (length), day 731 M = 87.1303 (height).
```
age 2.0 y (730.5 d)      : childsds -2.0507   WHO -1.9402  (day 731)
classification at age 2.0 y: childsds STUNTED (< -2) | WHO: not stunted (-1.94)
WFH boy 2 y, 85.0 cm, 8.0 kg : childsds -4.9522  WHO -4.6844
SSFA girl 1766 d, 45.5 mm    : childsds 4.0309   WHO 6.9525
WFA boy 1826 d, 77.4 kg      : childsds Inf      WHO 16.39
```
**Adapter:** the shared WHO-day fix (common.R) removed 39 survey WHZ flips that were our artefact. BMI NA when length ≤ 0.
