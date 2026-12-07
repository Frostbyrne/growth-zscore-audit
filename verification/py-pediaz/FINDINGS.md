# py-pediaz — verification findings

Tool: **PediaZ v.01** (Tkinter desktop app with an importable z-score core), https://github.com/asharifi1983/PediaZ
at `9a74ace4201eeb3581455cb7b35999a163253bae` (2026-11-20; tag v1.0.0 exists). GPL-3.0. Repo created/last pushed
2026-11-20, not archived, 0 stars, 0 issues/PRs. Reach: GitHub only (no PyPI package); README asks users to cite via
Google Scholar. Independent code base: **not** in the pygrowup family.

Severity: HIGH = can change a clinical classification for realistic inputs; MEDIUM = numeric error > 0.05 z or
missing results for realistic inputs; LOW = edge / documented. Output is rounded to 2 dp by the tool
(`np.round(z, 2)` written to Excel), so it is judged against `--round2`.

## Fairness check
README: input `sex`, `age_months` ("completed or decimal months"), `weight_kg`, `height_cm` ("length for children
younger than 24 months"). The adapter calls the same non-GUI functions as `run_analysis()` (`prepare()` then
`np.round(compute_indicator(df, ind), 2)`) with `age_months = age_days / 30.4375` (the WHO days-per-month).
No measurement-position input exists; we do not pre-adjust (documented by the tool). No adapter change needed.
Indicators not offered by the tool (HCZ, ACZ, TSZ, SSZ) are excluded from scoring.

## Root causes

| # | Root cause | Severity | Status | Evidence |
|---|---|---|---|---|
| 1 | Age-based indicators use WHO **monthly** LMS tables linearly interpolated in age instead of the WHO daily tables (README: "LMS method with linear interpolation by age"). LMS curves are strongly curved in the first weeks, so interpolating between month 0 and month 1 is far off. | **MEDIUM** (documented method, but numerically wrong for young infants; can flip WFA/BFA classes in neonates) | NEW | cases, measure-consistent rows: 1-30 d WAZ error up to **0.28**, HAZ 0.16, **BAZ up to 2.23** (7-14 d); 31-60 d WAZ 0.10; > 6 mo <= 0.02. Example girl 10 d 3.6 kg/52 cm: WFA 0.11 vs WHO 0.33, BFA -0.34 vs 0.00. survey (no children < 61 d): residual 0.01-0.02 differences -> 16 stunting, 8 underweight, 2 GAM flips. |
| 2 | Ages are **clipped to the last monthly row** (`np.clip`), so 60.0-60.98 months (1827-1856 d), which WHO still scores ("0-60 completed months"), all use the 60-month LMS. | MEDIUM | NEW | cases: ages 1827-1856 d differ by up to 0.12 WAZ, 0.15 HAZ, 0.21 BAZ (359/387/206 rows). Example girl 1855 d 15.0 kg/100.0 cm: HFA -1.98 vs WHO -2.07 (stunting missed). survey: ages there are exactly 60.0 mo or > 61 mo -> no effect. |
| 3 | **Age 0 treated as missing**: `prepare()` sets every value <= 0 to NaN (`num.where(num > 0)`), so a newborn measured on the day of birth gets no z-scores at all. | MEDIUM | NEW | cases: all 29 day-0 rows blank in every indicator. survey: none. |
| 4 | No measurement-position input; no ±0.7 cm conversion (README: "length for children younger than 24 months"). | LOW | documented | cases with recorded wrong position: HAZ up to 0.32, WHZ up to 1.06, BAZ up to 0.65. survey: none (position unknown -> WHO also does not adjust). |
| 5 | No age-unknown WFL/WFH path (age required). | LOW | design | 288 `noage` WHZ blanks. |
| 6 | No oedema input. | LOW | design | 120 cases rows get weight-based z. |
| 7 | Ages > 60 months use the WHO 2007 reference (to 19 y). | LOW | documented | "extra" values outside the WHO 2006 range (survey: 420 children aged 61+ months). |

WFL/WFH (linear interpolation in 0.1 cm, restricted rule) match WHO to rounding (max 0.01). The 24-month switch at
floor(age_months) = 24 matches WHO's day-731 switch for 730.5 d.

## Repros
```
adapters/py-pediaz/.venv/bin/python verification/py-pediaz/repro_1.py   # #1 neonates: monthly interpolation
adapters/py-pediaz/.venv/bin/python verification/py-pediaz/repro_2.py   # #3 day 0 -> NaN ; #2 1855 d clipped to 60 mo
```
(`repro_common.py` loads `PediaZ v.01.py` from the pinned clone in adapters/py-pediaz/src and asserts the commit;
set PEDIAZ_SRC to use another checkout.)

## Upstream source (commit 9a74ace)
* #1: https://github.com/asharifi1983/PediaZ/blob/9a74ace4201eeb3581455cb7b35999a163253bae/PediaZ%20v.01.py#L221-L226 (interpolation)
  and #L268-L279 (monthly tables by `floor(age_months)`)
* #2: https://github.com/asharifi1983/PediaZ/blob/9a74ace4201eeb3581455cb7b35999a163253bae/PediaZ%20v.01.py#L264-L265
* #3: https://github.com/asharifi1983/PediaZ/blob/9a74ace4201eeb3581455cb7b35999a163253bae/PediaZ%20v.01.py#L436-L439

## Prior reports
No issues or PRs in the repo -> NEW. README states "Infants younger than 24 months and individual-level z-scores have
not been compared yet", which is exactly where #1-#3 show up.

## Issue draft
* ISSUE_1.md — #1 + #2 + #3 (one issue: use WHO daily tables for ages <= 1856 d; don't clip; accept age 0)
