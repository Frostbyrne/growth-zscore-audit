# py-ebaumer-zscores — verification findings

**Library:** e-baumer/zscores @ [c3462a5](https://github.com/e-baumer/zscores/tree/c3462a5e4d8bbc93b94ec3b75bc16b20ba7dc503) (2018-05-29, last commit), MIT. GitHub only (not on PyPI). **No code lineage** with pygrowup, but the same design (monthly tables, 0.5 cm WFL/WFH tables, nearest row, no restricted LMS, 2-dp rounding). See `../_shared/pygrowup-family.md`.
**Repo activity:** dormant since 2018; not archived; 0 stars, 1 fork; no issues ever filed.
**Reach:** negligible (no package; 0 stars).

## Fairness check
README: `ZScores('/path/to/zscore/tables')`, `z_score(gender=1, measure='wfa', weight=11, age=23)`, age documented as "integer, age of child in months" (a fractional month raises IndexError), gender 1 = boy / 0 = girl, length/lfa/wfl for ≤ 2 y and height/hfa/wfh for 2–5 y (the code enforces lfa ≤ 24 mo, hfa ≥ 24 mo). The adapter passes completed months int(days/30.4375) and picks lfa/wfl for months < 24, so 730.5 d (24.0 months) goes to hfa/wfh, which matches WHO. No adapter changes needed. The integer-month API (B1) is a **documented design**, but its clinical consequences are the same as pygrowup's PG1.

## Root causes
Model (`pgu_model.py py-ebaumer-zscores`) reproduces the library exactly on all 26,122 cases, except 7 invalid-input rows (B6).

| # | root cause | type | cases.csv (alone) | survey (alone) | severity | status | repro |
|---|---|---|---|---|---|---|---|
| B1 | age-based z from WHO **monthly** tables at an integer (completed) month; no daily tables [#L178-L180](https://github.com/e-baumer/zscores/blob/c3462a5e4d8bbc93b94ec3b75bc16b20ba7dc503/zscore_finder.py#L178-L180) | documented design | HAZ 732 / WAZ 560 flips, \|Δz\| ≤ 2.6 | ≈0 (whole-month ages; 17 HAZ flips from monthly-vs-daily LMS) | **HIGH** | documented API; no report | repro_1.py |
| B2 | WFL/WFH at the nearest row of the 0.5 cm tables (argmin, ties → lower), no interpolation [#L84-L92](https://github.com/e-baumer/zscores/blob/c3462a5e4d8bbc93b94ec3b75bc16b20ba7dc503/zscore_finder.py#L84-L92), [#L182-L186](https://github.com/e-baumer/zscores/blob/c3462a5e4d8bbc93b94ec3b75bc16b20ba7dc503/zscore_finder.py#L182-L186) | design limitation | WHZ 557 flips, 4,248 \|Δ\|>0.05 | **166 WHZ flips**; GAM(WHZ) 8.14 % vs 8.20 % | **HIGH** | NEW | repro_2.py, ISSUE_1.md |
| B3 | **no WFL/WFH range check**: lengths < 45 / > 110 (WFL) or outside 65–120 (WFH) are scored on the end row instead of NA (WHO 2006 report p. xviii) | bug | 1,547 extra WHZ | 174 extra (tall children scored on the 120 cm row → overweight 1.59 % vs 1.48 % with all causes) | **MEDIUM** | NEW | repro_2.py, ISSUE_1.md |
| B4 | no restricted LMS beyond ±3 SD for WFA/WFL/WFH [#L67-L82](https://github.com/e-baumer/zscores/blob/c3462a5e4d8bbc93b94ec3b75bc16b20ba7dc503/zscore_finder.py#L67-L82) | bug | WAZ 8,196 / WHZ 9,649 \|Δ\|>0.05 (≤ 10 z), 0 cut-off flips | SAM 1.88 % vs 1.95 %, underweight 22.93 % vs 23.08 % (via WHO flag exclusions) | **MEDIUM** | NEW | repro_3.py, ISSUE_1.md |
| B5 | no position argument / ±0.7 cm standardisation (README: "Length should be used in place of height for children <= 2 years old") | documented limitation | HAZ 48 / WHZ 76 flips | none | HIGH (documented) | documented | repro_3.py |
| B6 | any gender ≠ 1 is a girl (incl. 'M', None); weight/length ≤ 0 give finite z (e.g. −125) | input validation | 7 rows | none | LOW | — | repro_3.py |
| B7 | 2-dp rounding; oedema ignored; WFL/WFH ignore age; completed month 60 accepted up to 1856.99 d | design / edge | rounding flips only; 120 / 68 / 28 extra | 35–38 extra | LOW | — | — |

All causes (cases.csv, vs exact WHO): WAZ 587, HAZ 756, WHZ 688 flips, plus 1,743 extra WHZ. Survey: stunting 37.54 % vs 37.66 %, GAM 8.21 % vs 8.38 %, underweight 22.87 % vs 23.08 %, overweight 1.59 % vs 1.47 % (analysis/prevalence.py).

## Clinical consequences
- Boy, 11.8 months (age=11), 70.5 cm: library HAZ −1.73; WHO −2.13 (stunted).
- Boy, 70.2 cm, 7.2 kg: library WHZ −1.96; WHO −2.03 (MAM).
- Newborn boy, 44.0 cm, 1.9 kg: library WHZ −2.85 (scored on the 45 cm row); WHO: not defined (NA).
- Boy aged 600 days, 5.2 kg: library WAZ −6.79, so the WHO flag excludes him; WHO −5.99.

## Repro
```
adapters/py-ebaumer-zscores/.venv/bin/python verification/py-ebaumer-zscores/repro_1.py   # .. repro_3.py
reference/.venv/bin/python verification/_shared/pgu_model.py py-ebaumer-zscores [--survey] [--validate]
```
ISSUE_1.md bundles B2–B4, since the repo has been dormant since 2018 and has no issue history.
