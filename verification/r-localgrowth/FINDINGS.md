# r-localgrowth — verification findings

- **Package:** localgrowth 0.1.2.9000 @ 81ce799bdc6da90d48e5ad8afd6ad0f3b19494d2 (2020; not on CRAN). Issues: https://github.com/adblackwell/localgrowth/issues
- **Docs:** `?growthRef` notes "For CDC and WHO references, height and length are combined together, with a junction at 2 years of age for height-for-age, and 80.5 cm for weight for height".
- **Fairness:** documented defaults (method="fmm" spline, rule=1); library chooses WFL/WFH. Adapter passes a full sex vector (avoids RC1; a scalar-sex user would be hit).

| # | root cause | ind | cases | survey | sev | type | status | repro |
|---|---|---|---|---|---|---|---|---|
| 1 | Scalar `sex` (documented as allowed): rows 2..n NA (rule=1) or the first child's LMS (rule=2) | all | n/a | n/a | HIGH (MEDIUM with default rule=1) | bug | NEW | repro_1.R, ISSUE_1.md |
| 2 | One WFH table: length < 80.5 cm, height ≥ 80.5, regardless of age | whz | 5144 rows, 464/388 flips, max 0.48 | 2487 rows, 135/131 flips, max 0.37 | HIGH impact | documented design | – | repro_2.R |
| 3 | Spline across the 730/731 step (age 2.0 → midpoint) | haz baz | haz 168/7/7, baz 168/11/11 | haz 722/32/32, baz 719/26/25 | HIGH | method bug | NEW | repro_4.R, ISSUE_2.md |
| 4 | No restricted rule | waz whz baz | ~10k rows; 0 flips | 1667/599/670 | MEDIUM | documented formula | – | repro_3.R |
| 5–8 | Spline day interpolation (≤0.044); no oedema; ≤0 → finite z; >1856 d WHO 2007 | | | | LOW | | | |

Upstream (functions.R @81ce799): L57–68 (length(sex) ifelse + NA padding), L204, L89 (80.5 cm note), L12–15, L48–59.
```
sex as a vector c(1,1): -0.04374816 -0.02348159
sex as a scalar 1     : -0.04374816 NA
scalar 1, rule = 2    : -0.04374816 4.8842
WHO                   : -0.043748 -0.023482
```
repro_2: boy 3.0 y, 78.0 cm h, 8.6 kg: localgrowth −1.9668 vs WHO −2.1275 (MAM missed).
