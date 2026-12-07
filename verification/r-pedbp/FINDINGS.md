# r-pedbp — verification findings

- **Package:** pedbp 2.1.0 (CRAN P3M 2026-12-01). Issues: https://github.com/dewittpe/pedbp/issues
- **Fairness:** `source="WHO"`; age in months (day/30.4375, the stored grid); `z_length_for_age` (WHO 0–61 mo); WFL/WFH by age; ±0.7 pre-adjustment by WHO day. Fair.

| # | root cause | ind | cases rows/fx/fb | survey | sev | type | status | repro |
|---|---|---|---|---|---|---|---|---|
| RC1 | NA age or NA length → finite z from table row 0 (age 0 / 45 cm) | waz haz baz hcz whz | ~388 values per indicator + 484 WHZ where WHO is NA | 1 WHZ (id 18338, 10.59) | HIGH | bug | NEW | repro_1.R, ISSUE_1.md |
| RC2 | Age lookup = row at or below x (no rounding/interpolation); 24.0 mo → day-730 length row | haz baz waz hcz | haz 3167/11/10, baz 3155/13/12 | haz 11887/102/87, baz 11855/65/60 | HIGH | undocumented method | NEW | repro_2.R, ISSUE_2.md |
| RC3 | Length lookup = 0.1 cm row below (no interpolation) | whz | 1272/9/8, max 0.073 | 0 | MEDIUM | method | NEW (in ISSUE_2) | repro_2.R |
| RC4 | No restricted rule | waz whz baz | ~10k rows | 1667/599/670 | MEDIUM | documented (vignette) | – | repro_3.R |
| RC5–8 | No oedema; NaN 1856–1856.5 d; default source "CDC" (documented); weight 0 → finite z | | | | LOW | | | repro_4.R |

Source: https://github.com/cran/pedbp/blob/2.1.0/src/growth_standards.cpp#L153-L205 (lookup), #L222-L230 (plain LMS).

| call (age or length NA) | pedbp | WHO |
|---|---|---|
| `z_weight_for_age(10,1,NA)` | 9.1286 | NA |
| length-for-age | 15.9081 | NA |
| `z_weight_for_length(9,1,NA)` | 11.3936 | NA |
| HAZ, boy 24.0 mo, 81.3 cm | −2.1285 (stunted) | −1.9075 |
