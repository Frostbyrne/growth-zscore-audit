**Title:** WFL/WFH z-scores returned outside the WHO ranges (45–110 cm / 65–120 cm)

**File at:** https://github.com/flame-cai/anthro/issues

---

**Version:** anthro 1.1.1. `anthro.py` L122–134 accepts a table row up to 0.2 cm away when the exact row is missing, and
L377–379 falls back to the other table.

**Repro** (`verification/py-anthro/repro_4.py`):

| input | anthro | WHO |
|---|---|---|
| boy 0 d, 44.8 cm, 2.0 kg | −2.2481 (MAM) | not defined |
| boy 600 d, 112 cm lying, 15 kg | −2.9166 (MAM) | not defined |
| girl 1187 d, 57.5 cm, 13.8 kg | +13.30 | not defined |

**Expected:** NA. WHO defines weight-for-length for 45–110 cm and weight-for-height for 65–120 cm (WHO MGRS 2006 p.xviii;
Anthro manual §1.1 p.1), with no extrapolation and no switch to the other table.

**Suggested fix:** require the exact 0.1 cm bracket inside the selected table's range; otherwise return None.
