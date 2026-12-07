**Title:** No weight-for-length/height when age is unknown

**File at:** https://github.com/flame-cai/anthro/issues

---

**Version:** anthro 1.1.1, `anthro.py` L309–312 returns "Missing age to compute" before the WFL/WFH step.

WHO computes weight-for-length/height without age. The table comes from the measuring position (lying → WFL, standing → WFH), or
from length < 87 cm → WFL when the position is also unknown, and no ±0.7 conversion is applied. Sources: WHO Anthro manual §1.1, §3.2.1 p.8 and §3.2.3 p.9;
igrowup SAS; anthro R. This is the standard approach in emergency screening, where the date of birth is often unknown.

**Repro** (`verification/py-anthro/repro_6.py`): anthro returns None; WHO gives WHZ −1.3717.

**Suggested fix:** when age is missing, still run the WFL/WFH block with the table chosen as above.
