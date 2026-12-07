# r-cdcanthro — verification findings

- **Package:** cdcanthro 0.6.0, `who_z()` (CRAN P3M 2026-12-01; mirror tag 0.6.0 = 4b3f1fb). Issues: https://github.com/CDC-DNPAO/cdcanthro/issues
- **Fairness:** documented call `who_z(df, agedays=, wt=, lenhei=, headc=)`. The docs require length at ≤ 730 d and height after, so the adapter pre-adjusts by ±0.7 cm. **Corrected during verification:** the pre-adjustment now uses `round(age_days)`, the day `who_z()` itself uses (31 cases rows at 730.5 d were our artefact; survey unchanged).
- **Model:** reproduces every cell within 3.1e-6.

**Verdict: consistent with WHO for documented inputs** (completed days). All deviations are documented.

| # | root cause | ind | cases (rows/fx/fb) | survey | sev | type |
|---|---|---|---|---|---|---|
| C1 | Non-integer agedays rounded half-even (with a warning): 730.5 → 730 → length tables / WFL | haz baz whz waz hcz | haz 135/2/2, baz 135/4/4 | haz 1046/77/74, baz 1041/58/57, whz 719/39/38 | LOW (documented, warns; the docs' completed-days recipe never gives .5) | documented |
| C2 | No WFH after 730 d | whz | 13,506 NA | 14,403 NA | LOW (documented; large coverage gap) | documented |
| C3 | NA for 1827–1856 d | all | 405–408 | 0 | LOW | documented |
| C4 | No oedema argument | waz whz baz | 120 | 38/35/38 | LOW | missing feature |
| C5 | LMS stored in single precision | all | ≤ 3.1e-6 | ≤ 1.9e-6 | LOW | implementation |

Source: https://github.com/cran/cdcanthro/blob/0.6.0/R/who_z.R#L144-L147, L201–L205; man/who_z.Rd L32–L35, L71–L74.
```
warning: Non-integer agedays found; rounded to whole days.
  agedays  who_lhaz who_wflz who_bmiz
1   730.5 0.2940447 1.379437 1.435482
2   731.0 0.5135552       NA 1.220704
```
Prior reports: all 11 issues checked; none relevant. No issue drafts.
