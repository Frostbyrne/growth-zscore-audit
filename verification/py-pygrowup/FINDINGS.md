# py-pygrowup — verification findings

**Library:** pygrowup 0.8.2 (PyPI, 2016-03-14; = GitHub ewheeler/pygrowup @ [862f1ed](https://github.com/ewheeler/pygrowup/tree/862f1ed99a7b8bb6eb2ed51e9a04669381596243), .py files identical), BSD.
**Repo activity:** last commit 2017-09-06; not archived; 28 stars, 8 forks; 2 open issues, PRs unanswered since 2018. Effectively unmaintained.
**Reach:** PyPI ≈13,100 downloads/month (pypistats, Nov 2026; 2.3–3.3 k/month mid-2026; ~95 % Linux, i.e. largely automated installs). Code ancestor of jsgrowup and cgmzscore; pygrowup2/jsgrowup2 are rewrites. See `../_shared/pygrowup-family.md`.

## Fairness check
README "Typical usage": `Calculator()` defaults (adjust_height_data=False, adjust_weight_scores=False), age from `helpers.date_to_age_in_months()` (= completed months, as a string), measurements as strings, caller picks `wfl`/`wfh`. The adapter does exactly that. One adapter artefact found and fixed: WFL/WFH choice for a child aged exactly 730.5 d (now `age_months < 24`, identical to WHO's rounded-day rule); cases + survey re-run (survey GAM flips 99 → 81). BMI is computed by the caller from the raw length (the library has no BMI-from-weight API), as a user would.
The README states that height adjustment and the restricted LMS are deliberately off: these are reported as **documented design choices**, not bugs.

## Root causes
Quantified with `../_shared/pgu_model.py`: the model with all causes on reproduces the library output exactly on all 26,122 cases and 22,756 survey rows; each cause is then measured alone against the exact WHO z. Flips = category change at the clinical cut-offs vs exact WHO.

| # | root cause | type | cases.csv (alone) | survey (alone) | severity | status | repro |
|---|---|---|---|---|---|---|---|
| PG1 | age-based z from WHO **monthly** tables at floor(month) (0–13 wk: weekly at floor(week)); the README helper passes completed months, so 0–29-day infants are scored on the birth row. [pygrowup.py#L82-L97](https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L82-L97), [helpers.py#L98-L101](https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/helpers.py#L98-L101) | design limitation | HAZ 750 / WAZ 570 / BAZ 552 / HCZ 496 flips; \|Δz\| ≤ 2.6 | ≈0 (survey ages are whole months) | **HIGH** | KNOWN: pygrowup2 README ("the original rounds to nearest completed month"); [#12](https://github.com/ewheeler/pygrowup/issues/12) (helper truncation) | repro_1.py |
| PG2 | `wfl` > 86 cm → WFH table (and `wfh` < 65 cm → WFL), whatever the age. [#L105-L112](https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L105-L112) | bug | WHZ 209 flips, 1,988 \|Δ\|>0.05 | 10 WHZ flips | **HIGH** | NEW | repro_2.py, ISSUE_1.md |
| PG3 | WFL/WFH at nearest 0.5 cm, no interpolation. [#L43-L80](https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L43-L80) | design limitation (WHO publishes 0.1 cm tables) | WHZ 556 flips, 4,245 \|Δ\|>0.05 (≤ 0.4 z) | **166 WHZ flips**; WHZ-only GAM 8.14 % vs 8.20 % | **HIGH** | NEW | repro_3.py, ISSUE_2.md |
| PG4a | no measurement-position argument → no ±0.7 cm standardisation for L/HFA and BMI | documented choice (README) | HAZ 48 / BAZ 81 / WHZ 76 flips | none (survey position blank) | HIGH (documented) | documented | repro_4.py (a) |
| PG4b | `adjust_height_data=True` adds 0.7 to the **weight** in `wfh`; `wfl` subtracts 0.7 from the weight if 65.7 < weight < 120.7. [#L346-L355](https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L346-L355) | bug (opt-in path) | n/a at defaults; with the option every WFH z shifts by +0.7–0.9 | n/a | **HIGH** for users who enable it | NEW | repro_4.py (b), ISSUE_3.md |
| PG5 | restricted LMS beyond ±3 SD off by default (documented); when switched on, never applied to BMI. [#L405-L416](https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L405-L416) | default = documented; BMI omission = bug | 0 cut-off flips; WAZ 8,196 / WHZ 9,649 / BAZ 10,879 \|Δ\|>0.05 (≤ 12 z) | WHO flags exclude different children: SAM 1.88 % vs 1.95 %, underweight 22.93 % vs 23.08 % | MEDIUM | default documented; BMI part NEW | repro_5.py, ISSUE_4.md |
| PG6 | output rounded to 2 dp (Decimal half-even) | design | flips vs exact only | same as WHO's own rounding | LOW | — | — |
| PG7 | no oedema handling | missing feature | 120 extra | 35–38 extra | LOW | — | — |
| PG8 | WFL/WFH require age (AssertionError) but do not use it (also computed > 60 mo) | API | 292 NA / 68 extra | none | LOW | — | — |
| PG9 | `pip install pygrowup` fails on modern pip (setup.py imports six) | packaging | — | — | LOW | KNOWN [#10](https://github.com/ewheeler/pygrowup/issues/10) (closed 2016, fix never released) | — |
| — | 2 rows with negative length got a BAZ (adapter computes BMI from the negative length) | adapter input | 2 rows | — | dropped (artefact) | — | — |

All causes together (cases.csv, vs exact WHO): WAZ 597, HAZ 774, WHZ 791, BAZ 644, HCZ 498 flips. Survey, all causes: stunting 37.54 % vs 37.66 %, GAM 8.22 % vs 8.38 %, SAM 2.07 % vs 2.14 %, underweight 22.87 % vs 23.08 %.

## Clinical consequences (from the repros)
- 29-day-old boy, 3.0 kg: WHO WAZ −2.74 (underweight); pygrowup −0.73 (normal).
- 11.8-month boy, 70.5 cm: WHO HAZ −2.13 (stunted); pygrowup −1.73.
- 23-month girl, 87.0 cm, 9.9 kg: WHO WHZ −1.96 (normal); pygrowup −2.14 (MAM, i.e. feeding-programme admission).
- 16-month boy, 70.2 cm, 7.2 kg: WHO WHZ −2.03 (MAM); pygrowup −1.96 (missed).
- With `adjust_height_data=True`: 29-month boy, 88 cm, 10.3 kg: WHO WHZ −2.39 (MAM) → pygrowup −1.53.

## Repro
```
adapters/py-pygrowup/.venv/bin/python verification/py-pygrowup/repro_1.py      # ... repro_5.py
reference/.venv/bin/python verification/_shared/pgu_model.py py-pygrowup [--survey] [--validate]
```
Issue drafts: ISSUE_1 (PG2), ISSUE_2 (PG3), ISSUE_3 (PG4b), ISSUE_4 (PG5 BMI). The repo has had no maintainer activity since 2017.
