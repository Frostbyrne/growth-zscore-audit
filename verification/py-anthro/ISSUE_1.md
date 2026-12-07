**Title:** Weight-for-length/height ignores the 0.7 cm length↔height conversion (LHFA and BMI apply it)

**File at:** https://github.com/flame-cai/anthro/issues

---

Hello, and thanks for anthro. We're running a differential audit of open-source WHO Child Growth Standards implementations
against a reference validated on WHO's SD tables, igrowup SAS and the WHO `anthro` R package.

**Version:** anthro 1.1.1 (PyPI; tag v1.1.1 = 48d686c). The JS build behaves the same (`src/anthro.js` L236–246, "raw height (no correction)").

**Repro** (`verification/py-anthro/repro_1.py`)
- Boy, 400 d, 75.0 cm measured **standing**, 8.1 kg:
  - anthro WHZ −1.9812 (Normal).
  - WHO: 75.7 cm on the weight-for-length table → **−2.1672 (MAM)**.
- Boy, 1000 d, 90.0 cm measured **lying**, 11.0 kg:
  - anthro −2.0265 (MAM).
  - WHO: 89.3 cm on the weight-for-height table → −1.8547 (normal).

**Expected:** WHO converts standing height to length (+0.7 cm) under 731 days and length to height (−0.7 cm) from 731 days, and
"uses that converted value for deriving all relevant indicator results" (WHO Anthro manual v3.2.2 §3.2.3 pp.8–9; igrowup SAS;
anthro R `adjust_lenhei`). anthro already does this for length/height-for-age and BMI (`height_cm_adj`) but not for WFL/WFH
(`anthro.py` L369–383).

**Impact:** whenever the measuring position does not match age (common in clinics), WHZ is off by up to ~1 z, and children cross the
MAM/SAM cut-offs in both directions.

**Suggested fix:** use `height_cm_adj` in the WFL/WFH block, as the BMI block does.
