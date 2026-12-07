# r-growthstandards — verification findings

- **Package:** growthstandards 0.1.7 @ d06a4898c286a3ab9111a5e3525c3b9d0e9ae8aa (ki-tools; not on CRAN). Issues: https://github.com/ki-tools/growthstandards/issues
- **Fairness:** haz uses y_var lencm/htcm/lenhtcm by measure (library does its own switch); whz uses who_value2zscore(lencm|htcm) chosen by the WHO day. Fair.

| # | root cause | ind | cases | survey | sev | type | status | repro |
|---|---|---|---|---|---|---|---|---|
| G1 | ±0.7 cm and table choice use the unrounded age with three inconsistent thresholds (`lenhtcm & x<731` → length; `htcm & x<=730` → +0.7; `lencm & x>730` → −0.7); "lenhtcm" at 730.5 d is classed as length then gets −0.7 | haz | 168/7/7 | 722/122/122 | HIGH | bug | NEW | repro_1.R, ISSUE_1.md |
| G2b | LMS interpolated across the 730/731 step | haz baz | baz 168/11/11 | baz 719/26/25 | HIGH | method | NEW (in ISSUE_1) | repro_1.R |
| G3 | No restricted rule for MUAC/TSF/SSF (only wtkg, bmi) | acz tsz ssz | ~9,000 rows each, max 2.4/5.6/14.4 | acz 375 rows, max 37 | MEDIUM | bug | NEW | repro_2.R, ISSUE_2.md |
| G2a | Day interpolation elsewhere | age-based | max 0.046 | max 0.007 | LOW | WHO ambiguity | – | repro_3.R |
| G4 | No oedema | waz whz baz | 120 | 38/35/38 | LOW | absent | – | – |

Source: https://github.com/ki-tools/growthstandards/blob/d06a4898c286a3ab9111a5e3525c3b9d0e9ae8aa/R/standard_who.R#L243-L264 (thresholds), L283–L293 (approx), L297–L309 (restriction).

| call | growthstandards | WHO |
|---|---|---|
| lenhtcm, 730.5 d, 81.3 cm | −2.2470 | −1.9075 |
| htcm, 730.5 d | −2.0179 | −1.9075 |
| ACZ 365 d 11 cm | −3.6555 | −3.6190 |
| SSZ 3.5 mm | −4.0500 | −3.8490 |
