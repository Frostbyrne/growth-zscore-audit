# py-rcpchgrowth — verification findings

**Library:** `rcpchgrowth` 4.6.5 (PyPI; Royal College of Paediatrics and Child Health).
**Source:** https://github.com/rcpch/rcpchgrowth-python, tag v4.6.5 = `842463e3`.
**Repo status:** active (last commit 2026-10-29), not archived, 10 stars.
**Reach:** PyPI ≈ **5,010 downloads/month**. It also powers the RCPCH digital growth charts API.

## Fairness check
The adapter uses the documented `Measurement(sex, birth_date, observation_date, measurement_method, observation_value,
reference='who')` API and reads `sds`. WFL/WFH and oedema are not supported (documented) and are left blank. **No adapter changes.**

rcpchgrowth is essentially exact: below 1e-11 on every supported value where the measuring position matches age. All 14,855 other
WHO daily rows were checked against WHO's tables.

| # | Root cause | Where | cases / survey impact | Severity |
|---|---|---|---|---|
| RC2 | **Girls' WHO 2006 height-for-age row at decimal age 5.0021 (day 1827) holds the boys' values** (M 109.9773, S 0.04214 instead of M 109.4362, S 0.04347). Added in commit 84486de, first released in v4.5.0 | [`who_children.json` L13340–13345](https://github.com/rcpch/rcpchgrowth-python/blob/842463e3/rcpchgrowth/data_tables/who/who_children.json#L13340-L13345) (boys' row: L6583–6588) | 6 cases; survey 0. Girl 1827 d, 100.0 cm: −2.153 (stunted) vs WHO −1.984 | MEDIUM (one day of age, inside the A1 window) |
| RC1 | **No measuring-position input**: the WHO length table is used below 2.0 y and the height table from 2.0 y, and the ±0.7 cm conversion is never applied | [`who.py` L85–112](https://github.com/rcpch/rcpchgrowth-python/blob/842463e3/rcpchgrowth/who.py#L85-L112) | 1,052 HAZ + 1,052 BAZ values, all position-mismatch rows, max 0.375 / 0.881; survey 0 | LOW (API design limitation) |

Dropped as non-findings:
- WFL/WFH and oedema are unsupported; both are documented scope limits.
- Ages above 1856 d switch to WHO 2007/UK90 by design, which is outside this audit.
- Implausible inputs come back with `observation_value_error` warnings alongside the SDS; our adapter ignores the warnings.

## Repros (`adapters/py-rcpchgrowth/.venv/bin/python verification/py-rcpchgrowth/repro_N.py`)

| repro | input | library | WHO |
|---|---|---|---|
| repro_2 (RC2) | girl 100.0 cm at 1826 / **1827** / 1828 d | −1.9807 / **−2.1529** / −1.9869 | 1827 d: −1.9836 |
| repro_1 (RC1, design) | boy 300 d, 70.0 cm standing | −1.3584 | −1.0513 (70.7 cm) |

## Prior reports / status
RC2 is **NEW**: the tracker was searched for "1827", "5.0021" and height-related terms, with no match. The draft is in `ISSUE_1.md`.
