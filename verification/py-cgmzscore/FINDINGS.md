# py-cgmzscore — verification findings

Library: **cgmzscore 3.3.1** (PyPI, 2024-04-02; author Prajwal Kumar Singh; GPL-3). PyPI metadata has no home page.
The only public repo, https://github.com/prajurock/cgmzscore (last push 2020-09-18, not archived, 0 issues, 0 stars),
holds the old 1.x code (`Calculator` class, monthly ages); the 3.x code (`cgmzscore.src.main`, daily tables) is
published only as the PyPI wheel, so source links below point to the wheel via PyPI Inspector. Reach: PyPI
**701 downloads/last month**, ~2,440 in the last 180 days (pypistats.org, 2026-12-07). Lineage: the code follows
pygrowup's design (Decimal arithmetic, `quantize` to 2 dp, silent WFL<->WFH table fallback) and is listed in the
pygrowup family in ../_shared/pygrowup-family.md. Shared causes from there: PG2 (fallback; threshold corrected to
110 cm, `wfh` < 65 cm -> WFL kept, = #2b below), PG6 (2-dp output), PG7 (no oedema). The causes specific to
cgmzscore are #1 and #2.

Severity: HIGH = can change a clinical classification for realistic inputs; MEDIUM = numeric error > 0.05 z or
missing results for realistic inputs; LOW = edge / documented. The library rounds to 2 dp, so it is judged against
`--round2`.

## Fairness check
README calls `z_score_wfa(weight="7.853", age_in_days='16', sex='M')`, `z_score_lhfa(...)`, `z_score_wfl(...)`
("wfl and wfh works same") with string arguments. The adapter does the same. The library only accepts integer-day
strings (`"365.25"` and even `"365.0"` raise TypeError), so the adapter rounds fractional ages half-up to the nearest
day, which is the WHO rule. This choice is in NOTES.md. A user who instead truncated would see the same day-731 result
for 730.5 d (both land in the WFL branch). No measure parameter exists; no pre-adjustment. No adapter change needed.

## Root causes

| # | Root cause | Severity | Status | Evidence |
|---|---|---|---|---|
| 1 | `z_score_wfl`/`z_score_wfh` send **day 731 to the weight-for-length table** (`D(age_in_days) <= 731` / `> 731`). WHO: day 731 is the first height day (TR1 p.xviii, §6.1; AM §3.2.3). Same off-by-one existed in 1.x as `age_in_months <= 24`. | **HIGH** | NEW | survey: **719** children at day 731 (age exactly 24.0 mo = 730.5 d -> 731) differ by up to 0.26 WHZ -> **21 GAM and 4 SAM** classification flips vs WHO (2 dp), the only WHZ flips cgmzscore has on the survey. (Caveat: those survey ages are 730.5 d, which the adapter rounds to 731 by the WHO rule because the library rejects fractional ages; a user who truncated to 730 would also get WFL, but then the cause would be the truncation rather than the `<= 731` test. With date-based integer ages, every child on day 731 is affected.) Example girl 731 d, 8.9 kg, 82.0 cm: WHZ -1.93 "Healthy" vs WHO -2.11 (MAM). cases `switch`: 132 diffs, 12 flips. |
| 2 | **Corrupted LMS row** in the bundled boys' weight-for-height table at **92.6 cm**: L = -0.929617736, M = 13.6227442, S = 0.076115636 instead of WHO's L = -0.3521, M = 13.4937, S = 0.08028 (`wfh-boys-zscore-expanded-tables.xlsx`; the row's SD columns are correct). Not present in 1.x (0.5 cm table). | **HIGH** | NEW | Every boy > 731 d measured at exactly 92.6 cm gets WHZ about 0.1-0.4 too low; WHZ is non-monotonic in height (92.5 -> -1.80, **92.6 -> -2.15**, 92.7 -> -1.84; WHO at 92.6: -1.82). survey: 19 boys affected (max 0.29, no flip in this sample); cases: 18 rows. It is the only corrupt row (all 2,404 WFL/WFH rows checked against the reference tables). |
| 2b | Silent fallback to the other table outside the WHO ranges: WFL with length > 110 cm uses the WFH table, WFH with height < 65 cm uses the WFL table. WHO: no z-score outside 45-110 / 65-120 cm. | LOW | NEW | cases: 84 extra WHZ values (`wl_edge`). Example: a 3-year-old boy, 7.0 kg / 64.5 cm, gets WHZ -0.25 (WHO: not computable). |
| 3 | WFA tables carry S to 4 decimals (WHO: 5), e.g. boys day 1 S = 0.1469 vs 0.14693 -> up to 0.011 z on top of 2-dp rounding. | LOW | NEW | cases: 1,043 WAZ values off by > 0.005 vs exact WHO (max 0.0106); survey: 0 underweight flips. |
| 4 | No measurement-position input -> no ±0.7 cm conversion (wrong-position measurements used as is, for LHFA and WFL/WFH). Not documented. | LOW | design | cases with recorded wrong position: HAZ up to 0.38, WHZ up to 1.06. survey: none (position unknown). |
| 5 | Lengths rounded to 0.1 cm (half-even) for WFL/WFH; no interpolation. | LOW | - | cases `wl_midway`: max 0.04, 5 flips. |
| 6 | `age_in_days` must be an integer string; fractional ages raise TypeError. No age-unknown WFL/WFH path. | LOW | usability | 21,194 of 22,756 survey ages are fractional (adapter rounds). 288 `noage` WHZ blank. |
| 7 | No input validation for length <= 0: `z_score_lhfa(height="0")` returns -31.68. No oedema handling. | LOW | - | `missing:lenhei=0/-75` cases, 120 oedema rows. |
| 8 | Restricted (±3 SD) rule applied to LHFA too. | none | - | Numerically identical (L = 1). |

Clinical consequence of #1: every child exactly 24 months old (a very common recorded age, since ages are often
captured in whole months) is screened for wasting against the length table. That makes WHZ about 0.15-0.25 too high,
so moderately wasted children can be classified "Healthy" by `z_score_with_class`.

## Repros
```
adapters/py-cgmzscore/.venv/bin/python verification/py-cgmzscore/repro_1.py   # #1 day 731 -> WFL: -1.93 vs WHO -2.11
adapters/py-cgmzscore/.venv/bin/python verification/py-cgmzscore/repro_2.py   # #2b range fallback; #6 fractional-age TypeError
adapters/py-cgmzscore/.venv/bin/python verification/py-cgmzscore/repro_3.py   # #2 corrupt 92.6 cm row: -2.15 vs WHO -1.82
```

## Upstream source (cgmzscore 3.3.1 wheel)
* #1: https://inspector.pypi.io/project/cgmzscore/3.3.1/ -> `cgmzscore/src/main.py` lines 40-54 (`if D(age_in_days) <= 731` / `> 731`)
* #2: `cgmzscore/tables/wfh_boys_2_5_zscores.json`, entry `"Height": "92.6"`
* #2b, #5: `cgmzscore/src/extract_value.py` lines 16-21 (table fallback), 46-55 (range checks, `"{0:.1f}".format`)
* #6: `cgmzscore/src/extract_value.py` lines 57-62 (`table_data.get(str(self.age_in_days))`)
* #3: `cgmzscore/tables/wfa_boys_0_5_zscores.json` (S column)
* 1.x equivalent of #1 on GitHub: https://github.com/prajurock/cgmzscore/blob/a16fc22d403ce0c8337271ecda9934d9f738d2ba/cgmzscore/cgmzscore.py#L136-L144

## Prior reports
prajurock/cgmzscore has no issues or PRs; nothing found elsewhere -> NEW. Repo inactive since 2020 but not archived.

## Issue draft
* ISSUE_1.md — #1 (HIGH), with #2b as a secondary point.
* ISSUE_2.md — #2 corrupt table row (HIGH). Both target the author's GitHub repo, the only public
  tracker. Note that the 3.x source is not on GitHub.
