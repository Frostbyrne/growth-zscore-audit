**Target:** https://github.com/prajurock/cgmzscore/issues/new
(only public tracker; the 3.x tables are published only in the PyPI wheel)

**Title:** Wrong L/M/S in boys' weight-for-height table at 92.6 cm (tables/wfh_boys_2_5_zscores.json)

Hello, in **cgmzscore 3.3.1** (PyPI) one row of the bundled boys' weight-for-height table has wrong LMS values:

| 92.6 cm, boys | L | M | S |
|---|---|---|---|
| `cgmzscore/tables/wfh_boys_2_5_zscores.json` | -0.929617736 | 13.6227442 | 0.076115636 |
| WHO `wfh-boys-zscore-expanded-tables.xlsx` | -0.3521 | 13.4937 | 0.08028 |

(The SD0...SD3 columns of that JSON row are correct. Only L, M and S are off.) Every other WFL/WFH row we checked
matches WHO.

**Reproduction**
```python
from cgmzscore.src.main import z_score_wfh
for h in ("92.5", "92.6", "92.7"):
    print(h, z_score_wfh(weight="11.7", age_in_days="1035", sex="M", height=h))
# 92.5 -1.8 | 92.6 -2.15 | 92.7 -1.84
```
**Expected** at 92.6 cm: -1.82 (WHO Anthro / WHO `anthro` R package). The library returns -2.15, so a boy with
normal weight-for-height is classified as moderately wasted. The z-score also drops and recovers between
neighbouring heights.

**Impact:** every boy older than 2 years measured at exactly 92.6 cm. In a 22,756-child survey, 19 boys were
affected, with errors up to 0.29 z.

**Fix:** replace the 92.6 cm row's L, M, S with WHO's values (-0.3521, 13.4937, 0.08028).

Reproduction script: (link to verification/py-cgmzscore/repro_3.py in the audit repo).
