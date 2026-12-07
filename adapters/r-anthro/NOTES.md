# r-anthro

- **Library:** anthro, WHO's official R package for the WHO Child Growth Standards
- **Version:** 1.1.0 from CRAN, pinned via Posit Package Manager snapshot 2026-12-01 (see `../r-common/Dockerfile`)
- **Source:** https://github.com/WorldHealthOrganization/anthro
- **License:** GPL-3
- **Language:** R 4.4.2 (docker `rocker/r-ver:4.4.2` → `growth-audit-r:latest`)
- **Entry point:** `anthro_zscores()`

## Input mapping
All inputs are passed raw, as the documentation describes:
`sex`=1/2, `age`=age_days with `is_age_in_month=FALSE`, `weight`, `lenhei`, `measure`="l"/"h"/NA, `headc`, `armc`=muac_cm, `triskin`=tsf_mm, `subskin`=ssf_mm, `oedema`="n"/"y".
Output columns used: zwei, zlen, zwfl, zbmi, zhc, zac, zts, zss. The flag columns (f*) are ignored, so flagged z-scores are still written.

## Indicators
All 8 (waz, haz, whz, baz, hcz, acz, tsz, ssz).

## Library behaviour noticed (not judged)
- **Rounds every z-score to 2 decimals** (`round(z, 2)` inside the library). The output therefore has 2 dp.
- Age is rounded **half-up** to an integer day (`round_up`). For example, 730.5 becomes 731 (height table) and 243.5 becomes 244.
- **Every indicator is NA when `age_days/30.4375 >= 60`**, i.e. age ≥ 1826.25 days, even though the WHO tables go to 1856 days (`valid_age <- age_in_months < 60`). On survey.csv this blanks 173 rows at exactly 1826.25 d.
- Measure "h" at age < 9 months (age_in_months < 9) is treated as implausible: measure is set to NA, so no ±0.7 adjustment, and `c9mo_flag` is set.
- **Blank measure (library default):** no ±0.7 adjustment. WFL vs WFH is chosen by age (< 731 d → WFL table, 45–110 cm; ≥ 731 d → WFH table, 65–120 cm). If age is also missing, it chooses by measure, then by lenhei < 87 cm.
- Oedema "y" → waz, whz and baz are NA. This is the only R library here that handles oedema.
- Restricted application beyond ±3 SD is used for wei, wfl/wfh, bmi, ac, ts and ss. It is not used for len or hc.
- WFL/WFH interpolates L/M/S between 0.1 cm grid points using `trunc(lenhei*10)/10`.
- No crashes on sample.csv or survey.csv.
