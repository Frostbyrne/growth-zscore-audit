# py-anthro — verification findings

**Library:** `anthro` 1.1.1 (PyPI) by flame-cai. It is the Python build of the `@flame-cai/anthro` JS library (which also has a web
app), not WHO's R package.
**Source:** https://github.com/flame-cai/anthro, tag v1.1.1 = `48d686cc5054b31ba4ee2d52d2c0f36acb816946`. The Python file is
identical at the tag, at HEAD and in the PyPI wheel.
**Repo status:** active (last commit 2026-09), not archived, 1 star, **0 issues ever**.
**Reach:** PyPI ≈ 926 downloads/month; npm `@flame-cai/anthro` ≈ 100/month; plus the web app.

## Fairness check
The adapter calls the documented single-child API with `age_days`, weight, height, `measure` (omitted when blank) and oedema.
z is rounded to 4 dp by the library, so comparisons use a 6e-5 tolerance. **No adapter changes.**

## Attribution method
`attrib.py` patches each fix into the library in memory, one after another, and re-runs all cases and survey children. After
R1–R8 the only remaining differences are the day 1827–1856 window (R7) and unsupported indicators (HC, TSF, SSF).

The JS build was checked in node:
- shared with the Python build: R2, R3, the table fallback part of R4, R6 and R8;
- Python only: R1 and the 0.2 cm neighbour lookup of R4.

| # | Root cause | Where (v1.1.1 anthro.py) | cases / survey impact | Severity |
|---|---|---|---|---|
| R3 | **WFL/WFH ignores the ±0.7 cm length↔height standardisation**: the raw height is used for the WFL/WFH lookup (the JS comment says "raw height (no correction)"), while LHFA and BMI use the adjusted value | [L369–383](https://github.com/flame-cai/anthro/blob/48d686cc5054b31ba4ee2d52d2c0f36acb816946/python/anthro/anthro.py#L369-L383) | 959 WHZ values, max Δ 1.06, flips in both directions (position-mismatch rows); survey 0 (no position recorded) | **HIGH** |
| R2 | **Length/height switch at day 730 instead of 731** (`days < 730`). At exactly day 730 with measure omitted it assumes standing, adds +0.7 cm to HAZ/BAZ and uses the WFH table | [L293](https://github.com/flame-cai/anthro/blob/48d686cc5054b31ba4ee2d52d2c0f36acb816946/python/anthro/anthro.py#L293), [L375](https://github.com/flame-cai/anthro/blob/48d686cc5054b31ba4ee2d52d2c0f36acb816946/python/anthro/anthro.py#L375) | every day-730 child: Δ ≈ 0.2 on HAZ, WHZ and BAZ | **HIGH** (one day of age) |
| R1 | **Fractional age rounded half-to-even** (Python `round()`): 730.5 → 730, 2.5 → 2. WHO rounds halves up. The JS build is correct | [L259](https://github.com/flame-cai/anthro/blob/48d686cc5054b31ba4ee2d52d2c0f36acb816946/python/anthro/anthro.py#L259) | survey ≈ 1,045 values per indicator (all children at 24.0 and 56.0 months), 13 HAZ flips, max Δ 0.012 (survey) / 0.072 (cases) | MEDIUM |
| R4 | **WFL/WFH returned outside 45–110 / 65–120 cm**: a row up to 0.2 cm away is accepted, then there is a fallback to the other table | [L122–134](https://github.com/flame-cai/anthro/blob/48d686cc5054b31ba4ee2d52d2c0f36acb816946/python/anthro/anthro.py#L122-L134), [L377–379](https://github.com/flame-cai/anthro/blob/48d686cc5054b31ba4ee2d52d2c0f36acb816946/python/anthro/anthro.py#L377-L379) | 118 cases, 4 survey | MEDIUM |
| R6 | **Oedema does not suppress WAZ/WHZ/BAZ**; it only adds a warning, and the warning says oedema may "overestimate" malnutrition (oedema actually masks wasting) | [L284–285](https://github.com/flame-cai/anthro/blob/48d686cc5054b31ba4ee2d52d2c0f36acb816946/python/anthro/anthro.py#L284-L285) | 120 cases, 35–38 survey children | MEDIUM (deliberate, flagged in output) |
| R8 | **No WHZ when age is unknown** (returns before the WFL/WFH step) | [L309–312](https://github.com/flame-cai/anthro/blob/48d686cc5054b31ba4ee2d52d2c0f36acb816946/python/anthro/anthro.py#L309-L312) | 288 cases | MEDIUM |
| R5 | No interpolation between 0.1 cm rows (matters only for 2-decimal lengths) | [L124](https://github.com/flame-cai/anthro/blob/48d686cc5054b31ba4ee2d52d2c0f36acb816946/python/anthro/anthro.py#L124) | max Δ 0.041 | LOW |
| R7 | Ages 1827–1856 d give NA (tables copied from anthro R 1.1.0 stop at 1826; AMBIGUITIES A1) | [L19](https://github.com/flame-cai/anthro/blob/48d686cc5054b31ba4ee2d52d2c0f36acb816946/python/anthro/anthro.py#L19), [L314–318](https://github.com/flame-cai/anthro/blob/48d686cc5054b31ba4ee2d52d2c0f36acb816946/python/anthro/anthro.py#L314-L318) | cases age_bound rows; survey 0 | LOW (inherited) |

Survey stunting is 37.62% against WHO's 37.66%.

## Repros (`adapters/py-anthro/.venv/bin/python verification/py-anthro/repro_N.py`)

| repro | cause | input | library | WHO |
|---|---|---|---|---|
| repro_1 | R3 | boy 400 d, 75.0 cm standing, 8.1 kg | WHZ −1.9812 (normal) | −2.1672 (**MAM**) |
| | | boy 1000 d, 90.0 cm lying, 11.0 kg | −2.0265 (MAM) | −1.8547 (normal) |
| repro_2 | R2 | girl 730 d, 86.0 cm, measure omitted | HAZ +0.0928, WHZ −0.6471 (WFH), BAZ −0.6106 | −0.1243, −0.4726 (WFL), −0.4159 |
| repro_3 | R1 | age 2.5 d | WAZ −1.6378 (day 2) | −1.6910 (day 3) |
| repro_4 | R4 | 44.8 cm; 112 cm at 600 d; 57.5 cm at 39 mo | −2.2481; −2.9166; +13.30 | NA, NA, NA |
| repro_5 | R6 | oedema child | WAZ −1.94, WHZ −2.14, BAZ −2.05 + warning | NA (oedema → SAM) |
| repro_6 | R8 | age unknown | None | WHZ −1.3717 |
| repro_7 | R5, R7 | 75.05 cm; 1840 d | −1.3717; None | −1.3849; WAZ −0.5921 … |

## Prior reports / status
The repo has never had an issue, so R1–R6 and R8 are **NEW**. R7 is inherited from WHO anthro R (documented there).
Drafts: `ISSUE_1.md` (R3), `ISSUE_2.md` (R2), `ISSUE_3.md` (R1), `ISSUE_4.md` (R4), `ISSUE_5.md` (R6), `ISSUE_6.md` (R8). All target
https://github.com/flame-cai/anthro/issues.
