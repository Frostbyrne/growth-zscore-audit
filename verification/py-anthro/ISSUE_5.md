**Title:** Oedema does not suppress weight-based z-scores, and the warning wording is inverted

**File at:** https://github.com/flame-cai/anthro/issues

---

**Version:** anthro 1.1.1, `anthro.py` L284–285 (oedema only adds the warning "Oedema: WFA & WFLH may overestimate malnutrition").

WHO discards the weight of a child with bilateral pitting oedema and does not compute WFA, WFL/WFH or BMI-for-age:
- WHO Anthro manual §3.2.2 p.8;
- igrowup SAS sets `_ZWEI _ZWFL _ZBMI` missing;
- anthro R does the same.

The child is classified as severely malnourished regardless of WHZ. Oedema fluid *adds* weight, so weight-based z-scores
**under**estimate malnutrition. The current warning says the opposite.

**Repro** (`verification/py-anthro/repro_5.py`): an oedematous child gets WAZ −1.94, WHZ −2.14 ("MAM") and BAZ −2.05. WHO gives NA for all three (SAM by oedema).

**Suggested fix:** return None for WAZ, WHZ and BAZ when oedema = yes, and classify the child as SAM.
