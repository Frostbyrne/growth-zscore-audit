# r-agd — verification findings

- **Package:** AGD 0.45.0 (CRAN), `y2z()` with who.* references. NEWS: "no further developed". BugReports: https://github.com/stefvanbuuren/AGD/issues
- **Fairness:** adapter correct; documented defaults dist="LMS", dec=3, tail.adjust=FALSE kept ("If TRUE then the WHO method for tail adjustment is applied. The default is FALSE.").
- **Model:** reproduces AGD exactly at 3 dp except ages > 1856 d and inputs ≤ 0.

| # | root cause | ind | cases | survey | sev | type | status | repro |
|---|---|---|---|---|---|---|---|---|
| 1 | approx() across the 730/731 step (age 2.0 → midpoint) | haz baz | haz 168/7/7, baz 168/11/11 | haz 722/32/32, baz 719/26/25 | HIGH | method bug | NEW | repro_2.R, ISSUE_1.md |
| 2 | Restricted rule off by default (tail.adjust=FALSE) | waz whz baz | ~10k rows; 0 flips | 1667/599/670; 0 flips | MEDIUM | documented (WHO method available via option) | – | repro_1.R |
| 3 | 3-dp output | all | vs both 0 | vs both 0 | LOW | documented | – | – |
| 4 | Knots round(day/365.25, 4) | age-based | max 0.005 | max 0.0002 | LOW | precision | – | – |
| 6 | |L| ≤ 0.01 → log(y/M)/S (107 WFA days) | waz | max 0.0056 | max 0.0041 | LOW | approximation | NEW | repro_3.R |
| 7 | No oedema handling | waz whz baz | 120 | 38/35/38 | LOW | absent | – | – |
| 8 | Measurement ≤ 0 → finite z (weight 0 → −165.4) | waz haz hcz | 7 | 0 | LOW | validation | NEW | – |
| 9 | Ages > 1856 d get WHO 2007 values | waz haz baz | ~100 | 420 | LOW | documented | – | – |

Upstream: https://github.com/cran/AGD/blob/0.45.0/R/agd.r L396–405 (defaults), L418–421 (approx, |L| switch), L422 (adjust.tail), L504 (round).
- repro_2: boy 81.2 cm, x = 2: AGD −2.051 (STUNTED) vs WHO −1.9402.
- repro_1 (boy 731 d, 85.0 cm, 8.0 kg): WFH default −4.952; tail.adjust=TRUE −4.684; WHO −4.684367.

**Adapter:** shared WHO-day fix removed 39 of 44 survey WHZ flips (our artefact). BMI guard added.
