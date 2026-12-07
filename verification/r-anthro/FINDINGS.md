# r-anthro — verification findings

- **Package:** anthro 1.1.0, CRAN via the P3M 2026-12-01 snapshot. The R code is byte-identical to `cran/anthro@1.1.0` and to WorldHealthOrganization/anthro@b776d8a12b1c97369c748b561159fd2ec4f4db58; links use the CRAN mirror tag.
- **Issues:** https://github.com/WorldHealthOrganization/anthro/issues
- **Docs read:** `?anthro_zscores`, NEWS 0.9.2–1.1.0, README.
- **Fairness:** the adapter calls the library the documented way and does no pre-processing, so it adds no artefacts.
  - Call: `anthro_zscores(sex=1/2, age=days, is_age_in_month=FALSE, weight, lenhei, measure=l/h/NA, headc, armc, triskin, subskin, oedema)`.
  - Output used: zwei, zlen, zwfl, zbmi, zhc, zac, zts, zss. Flags are ignored.
- **Model:** `verification/tools/variant.py age_max=anthro adjust=anthro9mo wl_interp=trunc_bug out_round=2` reproduces every cell. The exception is 2 WHZ + 2 BAZ cells, which are A4 and not modelled.
  - The mpmath `--anthro-compat --round2` mode matches anthro in 100% of 208,976 cells (reference/VALIDATION.md §4).
  - Attribution: `attrib_cases.txt`, `attrib_survey.txt`.

**Verdict: consistent with WHO except where WHO's own tools disagree with each other.** WHO's official package is the only R package that handles the 730/731-day length→height switch, oedema and the restricted rule all exactly as WHO specifies.

Each table cell is: rows differing (|Δ| > 0.0051, since anthro rounds) / flips vs exact WHO / flips vs exact AND 2-dp WHO.

| # | root cause | ind | cases.csv | survey.csv | severity | type | status | repro |
|---|---|---|---|---|---|---|---|---|
| A1 | NA once age_days/30.4375 ≥ 60 (unrounded), although WHO tables, Anthro PC and igrowup go to day 1856 | all | NA 453–456 per indicator (335 WHZ) | NA WAZ 170, HAZ 173, BAZ 170, ACZ 173 (children at exactly 60.0 mo) | MEDIUM; documented choice | WHO tools disagree with each other; documented since 0.9.3 | KNOWN [#37](https://github.com/WorldHealthOrganization/anthro/issues/37) (closed, no change), [#77](https://github.com/WorldHealthOrganization/anthro/issues/77) (open, item 3), #64 (related) | repro_1.R |
| A2 | Standing height < 9 mo → measure NA, no +0.7 cm | haz whz baz | HAZ 175/14/14; WHZ 169 + 2 NA/21/20; BAZ 175/17/17 (max 0.38/1.06/0.88) | 0 (measure blank) | LOW (documented; changes the class when it fires) | documented, not in WHO docs | documented (NEWS 1.1.0, PR #68, c9mo_flag) | repro_2.R |
| A3 | `trunc(lenhei*10+1)` bracket in double: 103.1 cm lying at ≥ 731 d → 102.39999999999999, upp = 102.5 | whz | 2/0/0 (Δ 0.017–0.025) | 0 | LOW | bug | NEW | repro_3.R |
| A4 | "measure ≤ 0 → NA" only for age-based indicators | whz baz | 2 + 2 values where WHO gives NA | 0 | LOW | bug (validation) | NEW | repro_4.R |
| A5 | One invalid sex/measure/oedema code or a negative age aborts the whole call | all | n/a | 0 | LOW | design | NEW (not drafted) | repro_5.R |
| R | 2-dp output (WHO convention) | all | vs exact: WAZ 98, HAZ 114, WHZ 250, BAZ 209, HCZ 11, ACZ 13, TSZ 38, SSZ 12; vs 2-dp WHO 0 | vs exact 27/44/38/51/ACZ 2; vs 2-dp 0 | not a finding | WHO convention | – | – |

**Checked, with 0 differences:** half-up day rounding (#17, fixed 0.9.2), the 731 switch, blank measure, oedema, the restricted rule on all 7 skewed indicators, the WFL/WFH ranges, the 87 cm rule when age is unknown, and the LMS tables for 0–1826 d.

**Documentation nit:** NEWS 0.9.2 says "half to even (e.g. 730.5 = 731)". The code (`round_up`) actually rounds half up, which is correct.

## A1 — age limit
- Source: https://github.com/cran/anthro/blob/1.1.0/R/z-score-helper.R#L171-L173 and https://github.com/cran/anthro/blob/1.1.0/R/z-score-weight-for-lenhei.R#L141-L142. Documented at https://github.com/cran/anthro/blob/1.1.0/R/z-score.R#L130 and NEWS 0.9.3 (https://github.com/cran/anthro/blob/1.1.0/NEWS.md#L81-L82); it was `<= 60` before commit abb7a13 (2020).
- WHO: AM §1.1 p.1 and §3.3.2 p.10 say NA only "above 60 completed months"; the SAS macro uses `_age_day<=1856`.
- Input: igrowup sample child id 44 (girl, 60.2 mo, 19.0 kg, 109.0 cm h, MUAC 16.5, TSF 8.6, SSF 8.2). anthro: all NA. WHO igrowup output (= reference): WAZ 0.27, HAZ −0.11, WHZ 0.44, BAZ 0.46, ACZ −0.23, TSZ −0.10, SSZ 1.12.
- Consequence: children recorded at exactly 60.0 months silently drop out (0.76% of the survey). WHO's R package disagrees with WHO's SAS macros and Anthro PC here. Deliberate, documented and already raised, so no issue drafted.
```
60.2 months (igrowup sample id 44)
                          zwei  zlen zwfl zbmi   zac  zts  zss
anthro                      NA    NA   NA   NA    NA   NA   NA
WHO_igrowup_and_reference 0.27 -0.11 0.44 0.46 -0.23 -0.1 1.12
exactly 60.0 months: anthro zwei/zlen/zbmi/zac = NA NA NA NA | WHO 0.28 -0.09 0.46 -0.23
1826 days (59.99 mo):  anthro zwei/zlen/zbmi/zac = 0.28 -0.09 0.46 -0.23
```

## A2 — standing height under 9 months
- Source: https://github.com/cran/anthro/blob/1.1.0/R/z-score.R#L242-L250; documented at L90–L97.
- WHO: +0.7 cm for any child < 731 d measured standing (AM §3.2.3 pp.8–9, table p.12; SAS; TR1 §3.1 p.13).
- Input: girl, 202.2353 d, 4.90 kg, 59.2 cm h. anthro: HAZ −3.28, WHZ −1.64, BAZ −2.15. WHO: HAZ −2.97, WHZ −2.00 (−2.0040), BAZ −2.42.
- Consequence: moderately → severely stunted. A defensible, flagged data-quality rule, but not the WHO method.

## A3 — floating-point bracket
- Source: https://github.com/cran/anthro/blob/1.1.0/R/z-score-weight-for-lenhei.R#L45-L47
- An exhaustive scan of 1- and 2-decimal inputs 44–121 cm (no adjustment, +0.7, −0.7) found only two triggers: 103.1 cm lying at ≥ 731 d, and 51.9 cm lying at ≥ 731 d (outside the WFH range).
- Boy, 1000 d, 14.0 kg, 103.1 cm l: anthro −1.70; WHO −1.68 (−1.6770). Suggested fix: `floor(lenhei*10 + 1e-9)` and `low + 1`.

## A4 — non-positive measurements
- Sources: z-score-helper.R#L157-L158; z-score-weight-for-lenhei.R#L133-L142; z-score.R#L254.
```
  weight lenhei zwei  zlen   zwfl zbmi
1      0     75   NA -0.86 -15.44   NA
2     10      0 0.09    NA     NA  Inf
3     10    -75 0.09    NA     NA  0.8
```

## A5 — whole-batch abort
```
one sex = 3      -> ERROR: Some values in sex are not valid. Accepted values are 1, 2, m, f, M, F, NA
one negative age -> ERROR: all(x >= 0, na.rm = TRUE) is not TRUE
```
Usability point, not a correctness bug.

**Repro:** `docker run --rm --user $(id -u):$(id -g) -v $PWD:/work growth-audit-r:latest Rscript /work/verification/r-anthro/repro_<1..5>.R`

**Prior reports:** all issues/PRs; searches for "60 month", "9 months", "height", "trunc", "interpolation"; NEWS. A1 KNOWN; A2 documented; A3–A5 not reported. No issue drafts (nothing NEW at HIGH/MEDIUM).
