# py-pygrowup-erknet — verification findings

**Library:** pygrowup-erknet 0.9.4 (PyPI, 2024-07-24; = GitHub eyal-erknet/pygrowup @ [862eacc](https://github.com/eyal-erknet/pygrowup/tree/862eacca0176bcd8722150b531738d4b7762836f), pygrowup.py/table.py identical), BSD. A GitHub fork of ewheeler/pygrowup, but 0.9 is a full rewrite: float arithmetic, WHO daily and 0.1 cm "expanded" tables downloaded from cdn.who.int on first use. It keeps the pygrowup API and README text, and **none** of the pygrowup table logic (PG1–PG3 and PG4b are absent).
**Repo activity:** last commit 2024-07-24; not archived; 0 stars; **GitHub issues are disabled**.
**Reach:** PyPI 36 downloads/month.

## Fairness check
README: `Calculator()` defaults (adjust_height_data=False), "age in months … divide the age by 30.4375", caller picks wfl/wfh, `is_recumbent_height` "ignored if adjust_height_data is set to False". The adapter does exactly this. **Corrections:** (1) WFL/WFH choice at 730.5 d fixed (`age_months < 24`). This removes **all** of erknet's survey GAM disagreements (21 → 0): they were adapter artefacts. (2) The committed results file was stale (≈2,000 blank z per indicator). After the re-run only 22 rows are NA (invalid sex, age 1856–1856.5 d). The no-±0.7 default is a **documented choice**.

## Root causes
Model (`pgu_model.py py-pygrowup-erknet`) reproduces the library exactly on all 26,122 cases and 22,756 survey rows, except 8 cells in rows with measurement ≤ 0 (E7).

| # | root cause | type | cases.csv (alone) | survey (alone) | severity | status | repro |
|---|---|---|---|---|---|---|---|
| E2 | age row = nearest tabulated day with **ties going to the lower day**, so exact half days round down. Whole-month ages 8/24/40/56 mo are exact half days. At `age_in_months=24` (730.5 d) the library uses day 730, the last **length** row, instead of WHO's day 731, the first **height** row (Anthro manual §3.2.1 p.8 says 730.5 → 731). [tables/table.py#L52-L60](https://github.com/eyal-erknet/pygrowup/blob/862eacca0176bcd8722150b531738d4b7762836f/pygrowup_erknet/tables/table.py#L52-L60), [tables/who/base.py#L17-L21](https://github.com/eyal-erknet/pygrowup/blob/862eacca0176bcd8722150b531738d4b7762836f/pygrowup_erknet/tables/who/base.py#L17-L21) | bug | HAZ 5 / BAZ 7 / WAZ 3 / HCZ 2 flips, max 0.34 z (+22 NA, see E6) | **HAZ 82 flips, BAZ 58 flips** (722 children at 24.0 mo shifted ~0.2 z); stunting 37.80 % vs 37.66 % | **HIGH** | NEW | repro_2.py, ISSUE_2.md |
| E1 | **weight-for-age without the restricted LMS** beyond ±3 SD, while WFL/WFH/BMI have it (WFA classes subclass `WhoGrowthTable`, not `WhoRightSkewedGrowthTable`). [tables/who/weight_for_age_boys.py#L2-L5](https://github.com/eyal-erknet/pygrowup/blob/862eacca0176bcd8722150b531738d4b7762836f/pygrowup_erknet/tables/who/weight_for_age_boys.py#L2-L5), [base.py#L23-L37](https://github.com/eyal-erknet/pygrowup/blob/862eacca0176bcd8722150b531738d4b7762836f/pygrowup_erknet/tables/who/base.py#L23-L37) | bug | WAZ 8,196 \|Δ\|>0.05 (up to 10 z), 0 cut-off flips | underweight 22.93 % vs 23.08 % (WAZ < −6 flag excludes extra children) | **MEDIUM** | NEW | repro_1.py, ISSUE_1.md |
| E3 | `adjust_height_data=False` default: no ±0.7 cm standardisation, `is_recumbent_height` ignored. If enabled, `is_recumbent_height` defaults to False, so an unknown position gets +0.7 cm for under-2s | documented choice | HAZ 48 / BAZ 81 / WHZ 76 flips | none (position blank) | HIGH (documented) | documented | repro_3.py |
| E4 | WFL/WFH at the nearest 0.1 cm row, no interpolation | design | WHZ 3 flips (2-decimal lengths only), ≤ 0.04 z | none | LOW | — | repro_3.py |
| E5 | WFL request > 110 cm silently uses the WFH table (`TYPES_ALIASES`) [pygrowup.py#L71-L83](https://github.com/eyal-erknet/pygrowup/blob/862eacca0176bcd8722150b531738d4b7762836f/pygrowup_erknet/pygrowup.py#L71-L83) | edge | 66 extra | none | LOW | — | repro_3.py |
| E6 | 1856 < age_days < 1856.5 → DataNotFoundError (range test before rounding; WHO rounds to day 1856) | edge | 22 NA | none | LOW | — | repro_3.py |
| E7 | negative measurement returns a Python `complex`; weight/length/HC = 0 return finite z | input validation | 7 rows | none | LOW | — | repro_3.py |
| E8 | oedema ignored; WFL/WFH ignore age (computed > 60 mo) | missing feature | 120 / 68 extra | 35 extra | LOW | — | — |
| E9 | WHO tables downloaded at runtime from cdn.who.int on first use (no pinned data; breaks offline or if WHO moves the files) | packaging | — | — | LOW | — | — |

All causes, after the adapter fix (cases.csv, vs exact WHO): WAZ 3, HAZ 51, WHZ 79, BAZ 84, HCZ 2 flips. Almost all HAZ/WHZ/BAZ flips are E3 (cases with a stated position, which the library ignores by design). Survey: stunting 37.80 % vs 37.66 % (E2), GAM 8.38 % = reference, underweight 23.00 % vs 23.08 % (E1).

## Clinical consequences
- Boy, `age_in_months=24`, height 81.1 cm: library HAZ −2.19 (stunted); WHO −1.97 (not stunted). With age 731/30.4375 the library agrees with WHO.
- Boy aged 600 days, 5.2 kg: library WAZ −6.89, so the WHO plausibility flag (WAZ < −6) excludes the child from analysis; WHO −5.99 (kept, severely underweight).

## Repro
```
adapters/py-pygrowup-erknet/.venv/bin/python verification/py-pygrowup-erknet/repro_1.py   # .. repro_3.py
reference/.venv/bin/python verification/_shared/pgu_model.py py-pygrowup-erknet [--survey] [--validate]
```
Issue drafts ISSUE_1 (E1) and ISSUE_2 (E2). **Issues are disabled on the repo**, so send them by e-mail to the maintainer listed on the PyPI project page, or as a pull request.
