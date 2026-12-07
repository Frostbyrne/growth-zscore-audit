# r-gigs — verification findings

- **Package:** gigs 0.5.2.9000 @ fb58fe6596d4b289d5362c5efe00f882984d3186 (rOpenSci). Issues: https://github.com/ropensci/gigs/issues
- **Fairness:** `value2zscore(family="who_gs", acronym=...)` (gigs_waz/gigs_wlz require gestational age and switch to INTERGROWTH near birth). Fair. gigs matches the reference to floating point at integer ages.

| # | root cause | ind | cases | survey | sev | status | repro |
|---|---|---|---|---|---|---|---|
| I2 | LMS interpolated across the 730/731 length/height step (lhfa, bfa) | haz baz | haz 168/7/7, baz 168/11/11 | haz 722/32/32, baz 719/26/25 | HIGH | NEW | repro_1.R, ISSUE_1.md |
| I4 | `gigs_wlz()`/`classify_wasting()` choose WFL when unrounded `age_days < 731`, so 730.5 → WFL | whz | 30 rows, 5/5 | 719 rows, 39/38 | HIGH impact; rule documented, consequence not | NEW (in ISSUE_1) | repro_1.R |
| I1 | Day interpolation elsewhere (legitimate; Kiger & Taylor) | age-based | max 0.046 | max 0.014 | LOW | WHO ambiguity | repro_2.R |
| I3 | No oedema input | waz whz baz | 120 | 38/35/38 | LOW | – | – |

Source: https://github.com/ropensci/gigs/blob/fb58fe6596d4b289d5362c5efe00f882984d3186/R/coefficients.R#L42-L55 and R/gigs_zscoring.R#L245-L246.
- lhfa at 730.5 d, 81.3 cm: −2.0179 (between day 730 −2.1285 and day 731 −1.9075). WHO −1.9075.
- `gigs_wlz(9.9, 85, 730.5, 280, "M")`: −1.8812 (WFL) vs WHO −2.0771 (WFH): gigs says not wasted; WHO says MAM.
