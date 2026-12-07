# The pygrowup family — lineage and shared root causes

Owner: verification of py-pygrowup / js-jsgrowup / py-pygrowup-erknet / py-ebaumer-zscores.
Other packages (py-pygrowup2, js-jsgrowup2, py-cgmzscore, py-pediaz) are verified by their own
FINDINGS.md; the "inherits?" column below is from a quick source grep only, as noted.

## Lineage (from source, not from names)

| package | relation to ewheeler/pygrowup | evidence |
|---|---|---|
| **pygrowup 0.8.2** (PyPI; GitHub ewheeler/pygrowup @ 862f1ed, 2017-09-06, = PyPI sdist byte-identical .py) | root | — |
| **jsgrowup 0.8.0** (npm; GlobalStrategies/jsgrowup @ 6934bdb, 2017-09-01) | line-by-line JS translation of pygrowup 0.8.x (decimal.js for Decimal) | README "based on pygrowup"; same table JSON files, same `resolve_table` logic, same comments |
| **pygrowup-erknet 0.9.4** (PyPI; eyal-erknet/pygrowup @ 862eacc, 2024-07-24, GitHub fork of ewheeler/pygrowup) | fork, but 0.9 is a **complete rewrite** ("rewrite of the package"): float arithmetic, WHO daily/0.1 cm expanded tables downloaded at runtime | keeps API names and README text (incl. the copied "adjust_height_data … none of the existing software seems to implement this" paragraph); none of the pygrowup table logic survives |
| **pygrowup2 1.0.0** (jbaldivieso/pygrowup2) | rewrite by a pygrowup collaborator ("my rewritten version", ewheeler/pygrowup#12); installs as top-level `pygrowup` | keeps Decimal + `quantize(Decimal('.01'))`; day-level tables; README: "the original rounds to nearest completed month" |
| **jsgrowup2 1.0.8** (spoon-foundation/jsgrowup2) | JS port of pygrowup2 | README |
| **cgmzscore 3.3.1** (PyPI) | derived from pygrowup code (same `"%(table_chart)s_%(table_sex)s_%(table_age)s"` table naming, same wfl/wfh re-route block, same "too short"/"too tall" errors, same `calc_stdev` docstring), modernised: day tables, 0.1 cm rows, reroute threshold moved from 86 to 110 cm, restricted LMS always on | `cgmzscore/src/extract_value.py`, `calculate.py` |
| **e-baumer/zscores** @ c3462a5 (2018) | **no code lineage** (pandas/numpy, own API) — but the *same design* as pygrowup: WHO monthly tables at integer month, 0.5 cm WFL/WFH tables, nearest row, no restricted LMS, 2-dp rounding | `zscore_finder.py` |
| PediaZ | no pygrowup code found (grep for pygrowup/quantize/0.7 patterns: none) | — |

## Root causes originating in pygrowup 0.8.2 (and who inherits them)

Quantification: `verification/_shared/pgu_model.py` re-implements the WHO method with each
deviation switchable. With all of a library's causes on it reproduces the library's output
**exactly** on all 26,122 cases and all 22,756 survey children (`--validate`: 0 mismatches except
rows with weight/length ≤ 0, which pygrowup family libraries do not reject — LOW). Each cause
is then switched on **alone** and compared with the exact WHO reference
(`model_<impl>.cases.txt`, `model_<impl>.survey.txt`). "flips" = clinical category changes at
−3/−2/(+1)/+2/+3 vs the exact WHO z (for 2-dp libraries the separate `round2` line shows the
flips due to rounding alone — those are not bugs, judge them against WHO's rounded output).

| id | root cause (pygrowup source) | cases.csv impact (alone) | survey impact (alone) | pygrowup | jsgrowup | cgmzscore | pygrowup2 / jsgrowup2 | erknet | ebaumer (independent, same design) |
|---|---|---|---|---|---|---|---|---|---|
| PG1 | age-based LMS from WHO **monthly** tables at floor(month) (weekly 0–13 wk tables at floor(week)); README helper passes completed months → a 0–29-day infant is scored on the birth row ([pygrowup.py#L82-L97](https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L82-L97), [helpers.py#L98-L101](https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/helpers.py#L98-L101)) | HAZ 750 flips, WAZ 570, BAZ 552, HCZ 496; |Δz| up to 2.6 | ≈0 (survey ages are whole months, so floor(month) is exact; 17 HAZ flips from monthly-vs-daily LMS) | yes | yes (decimal months; 633 HAZ flips) | **no** (day tables) | **no** (day tables) | no | yes (B1, integer month) |
| PG2 | `wfl` with length > 86 cm silently uses the **WFH** table (and `wfh` < 65 cm the WFL table) regardless of age ([#L105-L112](https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L105-L112)) | WHZ 209 flips, 1,988 |Δ|>0.05 | 10 WHZ flips | yes | yes | threshold fixed to 110 (correct); keeps wfh<65→WFL (LOW) | no | no (has its own WFL>110→WFH fallback, LOW) | no |
| PG3 | WFL/WFH at length rounded to nearest **0.5 cm**, no interpolation ([#L43-L80](https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L43-L80)) | WHZ 556 flips, 4,245 |Δ|>0.05 | **166 WHZ flips**, GAM 8.14 % vs 8.20 % (WHZ-only GAM) | yes | yes | no (0.1 cm rows, string-rounded; no interpolation — see its FINDINGS) | no (0.1 cm, quantize — see their FINDINGS) | no (nearest 0.1 cm, LOW) | yes (B2, nearest 0.5 cm, ties down) |
| PG4a | no measurement-position argument → no ±0.7 cm length/height standardisation for L/HFA, BMI (README: deliberate, "none of the existing software seems to implement this") | HAZ 48 flips, BAZ 81, WHZ 76 (with age-based table choice) | none (survey measure blank → WHO also does not adjust) | yes | yes | yes | no (has `recumbent`, see their FINDINGS for the default) | yes (option, off by default) | yes |
| PG4b | **bug:** `adjust_height_data=True` adds 0.7 to the **weight** in `wfh` (y is the weight), and `wfl` subtracts 0.7 from the weight if 65.7 < weight < 120.7 ([#L346-L355](https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L346-L355)) | n/a at defaults; with the option every WFH z ≈ +0.7–0.9 | n/a at defaults | yes | yes (`adjustHeightData`) | no (no option) | no | no (adjusts the index correctly) | no |
| PG5 | restricted LMS beyond ±3 SD **off by default** (`adjust_weight_scores=False`, documented choice); when on, **never applied to BMI**; jsgrowup decides on the 2-dp z ([#L405-L416](https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L405-L416)) | 0 flips at the cut-offs, but WAZ 8,196 / WHZ 9,649 / BAZ 10,879 cases |Δ|>0.05 (up to 12 z) | WHO flags (WAZ<−6, |WHZ|>5) then exclude different children: SAM 1.88 % vs 1.95 %, underweight 22.93 % vs 23.08 % | yes | yes | no (always on) | no (on) | WFA only (E1) | yes (B4) |
| PG6 | 2-dp output rounding (`quantize`, half-even in pygrowup; half-up in jsgrowup) | flips vs exact only (judge vs WHO 2-dp) | 44 HAZ/38 WHZ flips vs exact; equal to WHO's own rounding | yes | yes | yes | yes | no | yes |
| PG7 | no oedema handling (weight-based z still reported) | 120 extra | 35–38 extra | yes | yes | yes | yes | yes | yes |
| PG8 | WFL/WFH need an age argument (AssertionError) yet ignore it (computed for > 60 months) | 292 NA (age unknown) / 68 extra | none | yes | needs non-zero age | — | — | ignores age | ignores age |
| PG9 | sdist cannot be pip-installed without pre-installing `six` (setup.py imports the package) — KNOWN [ewheeler/pygrowup#10](https://github.com/ewheeler/pygrowup/issues/10), closed 2016, never released | — | — | yes | — | — | — | — | — |

Survey prevalence with all causes (pygrowup = jsgrowup on survey, identical z): stunting
37.54 % vs 37.66 %, GAM(WHZ<−2 or oedema) 8.22 % vs 8.38 %, SAM 2.07 % vs 2.14 %, underweight
22.87 % vs 23.08 % (analysis/prevalence.py, WHO flag exclusions on each library's own z).

## Adapter correction made during verification (all three affected adapters)
pygrowup, pygrowup-erknet and jsgrowup require the caller to pick `wfl` vs `wfh`. Our adapters
used `age_days < 731` on the *unrounded* age, which sends a child aged exactly 730.5 d
(= 24.0 months; 722 survey children) to WFL, whereas WHO rounds 730.5 → 731 → WFH. Changed to
`age_days/30.4375 < 24` (identical to WHO's rounded-day rule). Effect on survey: erknet GAM flips
21 → 0, pygrowup/jsgrowup GAM flips 99 → 81. All whz disagreements previously attributed to the
library at 730.5 d were adapter artefacts and are dropped.
