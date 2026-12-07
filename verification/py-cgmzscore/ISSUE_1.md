**Target:** https://github.com/prajurock/cgmzscore/issues/new
(only public tracker; the 3.x code published on PyPI isn't in this repo, so the line references are to the 3.3.1 wheel)

**Title:** Children aged exactly 731 days are scored on the weight-for-length table (should be weight-for-height)

Hello, thanks for publishing cgmzscore. While comparing WHO growth-standard implementations against WHO's method,
we found an off-by-one at the length/height switch in **cgmzscore 3.3.1** (PyPI):

`cgmzscore/src/main.py`:
```python
def z_score_wfh(weight, age_in_days, sex, height):
    if D(age_in_days) <= 731:            # day 731 -> WFL
        return z_score_wfl(...)
def z_score_wfl(weight, age_in_days, sex, height):
    if D(age_in_days) > 731:
        return z_score_wfh(...)
```

WHO defines the length-based standards through day 730 and the height-based standards from day 731: "the
length-based interval ends at 730 days and the height-based interval starts at 731 days" (WHO MGRS, *Methods and
development*, 2006, p. xviii and §6.1). WHO Anthro manual §3.2.3: weight-for-length "up to 730 days", weight-for-height
"731 days or more". An age of exactly 24 months (730.5 days) rounds to day 731 (Anthro manual §3.2.1), so this
affects every child recorded as "24 months".

**Reproduction**
```python
from cgmzscore.src.main import z_score_wfh, z_score_with_class
z_score_wfh(weight="8.9", age_in_days="731", sex="F", height="82.0")   # -1.93
z_score_with_class(weight="8.9", muac="13.0", age_in_days="731", sex="F", height="82.0")  # class_wfh "Healthy"
```
**Expected:** -1.93 on the WFL table, but -2.11 on the WFH table, which is what WHO Anthro / the WHO `anthro` R
package give. That's moderate acute malnutrition (MAM), not "Healthy".

**Impact:** in a real survey of 22,756 children, 719 were at day 731. Their WHZ was off by up to 0.26, and 21 children
changed wasting status (4 of them severe).

**Suggested fix:** use `< 731` / `>= 731` (i.e. `if D(age_in_days) < 731: wfl else wfh`).

A smaller related point: outside the WHO ranges the code switches tables silently (length > 110 cm → WFH table,
height < 65 cm → WFL table, `extract_value.py` lines 16-21). WHO doesn't define a z-score there (WFL 45-110 cm,
WFH 65-120 cm), so raising an error, as you already do for < 45 and > 120 cm, would be safer. Right now a 3-year-old
at 64.5 cm / 7.0 kg gets WHZ -0.25.

Reproduction scripts: (link to verification/py-cgmzscore/ in the audit repo).
