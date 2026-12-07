# r-zscorer — verification findings

- **Package:** zscorer 0.3.1 (CRAN, P3M 2026-12-01; mirror tag 0.3.1 = c025f05). GitHub main c9ae0c9 and branch v0.3.1.9000 have the same `getWGSR()` logic, so nothing here is fixed upstream.
- **Issues:** https://github.com/nutriverse/zscorer/issues
- **Docs read:** `?addWGSR`, `?getWGSR`, README, NEWS.
- **Fairness:** adapter correct (rerun byte-identical). Uses `addWGSR()` as in the README, age in days; `standing` with the documented coding h → 1, l → 2, blank → 3 (the default); `digits = 2` default, so zscorer is judged against 2-dp WHO.
- **Model:** `variant_zs.py` (`restrict=all age_round=half_even adapt_day=agerule age_max=none wl_select=zscorer_cascade wl_interp=round1R oedema=0 out_round=2 mfa_berkley=1`) reproduces every row except ages > 1856 d and measurements ≤ 0.

Cells: rows changed / flips vs exact / flips vs exact AND 2-dp WHO.

| # | root cause | ind | cases | survey | sev | type | status | repro |
|---|---|---|---|---|---|---|---|---|
| Z1 | Age rounded half-even: 730.5 → 730 (length tables, no ±0.7 cm); 1704.5 → 1704; 90.5 → 90 (MUAC/skinfold-for-age NA) | haz baz waz hcz acz tsz ssz | haz 135/2/2, baz 135/4/4, waz 135/3/2, hcz 135/2/2 | haz 1046/77/74, baz 1041/58/57, waz 1043/0/0, acz 381/1/0 | HIGH | deviation from AM/igrowup/anthro; the package's own months→days recipe yields .5 | NEW | repro_1.R, ISSUE_1.md |
| Z2 | Position unknown (default): 87 cm rule although age is known | whz | 379/34/33 (+24 extra values) | 4697/249/244 | HIGH impact | documented design deviating from WHO | NEW (related #121, #122) | repro_2.R |
| Z2a | Known position: lying → WFL, standing → WFH regardless of age. Exact inside the ranges; only adds values outside WHO ranges | whz | 124 extra values | 0 | LOW | design | NEW | – |
| Z3 | Cascade: standing < 65 cm gets +0.7, is re-tested ≥ 65 and goes to WFH (adjusted twice) | whz | 33/3 (max 0.30) | 0 | MEDIUM | bug | NEW | repro_3.R, ISSUE_2.md |
| Z4 | Length rounded to 0.1 cm before lookup and range tests | whz | 1320/4 (≤ 0.04; up to 0.27 crossing 87/65 cm) | 0 | LOW | implementation choice | NEW | – |
| Z5 | No oedema input | waz whz baz | 120 each | 38/35/38 | LOW | missing feature | NEW | – |
| Z6 | Duplicate MUAC rows at days 1825/1855; `approx(ties="ordered")` uses the Berkley rows | acz | 49/0/0 (max 0.37) | 0 | MEDIUM | bug (data) | NEW | repro_4.R, ISSUE_3.md |
| Z7 | 2-dp output (default) | all | vs both 0 | vs both 0 | LOW | documented (as WHO software) | – | – |
| Z8 | Values for ages > 1856 d (WHO 2007; Berkley MUAC) | waz haz baz acz | ~200 | 420 | LOW | design | – | – |
| Z9 | Zero measurement gives absurd z (HC 0 → −35.9); a negative weight aborts `addWGSR()` | hcz whz | 2 + 2; 2 rows abort | 0 | LOW | validation | NEW | repro_5.R |

**Survey totals, flips vs both:** HAZ 74, WHZ 247, BAZ 55.

## Z1 — half-even day rounding
- Source: https://github.com/cran/zscorer/blob/0.3.1/R/addWGSR.R#L294-L300; L/H decision L301–L321; docs example L99–L101 (`agemons*(365.25/12)`).
- Boy, 730.5 d, 13.9 kg, 88.7 cm: zscorer HAZ 0.29, BAZ 1.44. WHO: HAZ 0.51 (0.5136), BAZ 1.22 (1.2207). WHO rule: AM §3.2.1 p.8.

## Z2 — 87 cm rule with known age
- Source: L337–L342; docs L58–L64. WHO picks the table by age when age is known (AM table p.12); the 87 cm rule is for unknown age (AM §1.1, §3.2.3 p.9; SAS l.370–375).
```
  sex  age weight height  wfhz   who
1   1 1100    8.9     80 -1.99 -2.15
2   1 1100    9.0     80 -1.84 -2.00
3   1  600   12.0     88 -0.42 -0.24
```
Row 1: WHO says moderate wasting, zscorer does not.

## Z3 — double adjustment
- Source: L323–L329. Girl, 447 d, 6.00 kg, 64.4 cm h: zscorer −2.17 (= WFH 65.1); WHO −1.91 (−1.9138). Affected: standing heights 64.3–64.94 cm.

## Z6 — duplicate MUAC rows
- wgsrData in R/sysdata.rda; lookup L360–L364. Boy, 1825 d, MUAC 12.91: zscorer −3.107 vs WHO −3.003. MUAC 11.7: −4.302 vs −4.136.

**Prior reports:** #121/#122 are open, undiagnosed WHZ discrepancies vs anthro; Z2 is an independent cause of the same symptom. Z1, Z3, Z6, Z9 not reported.
