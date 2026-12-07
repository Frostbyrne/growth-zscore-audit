**Title:** Length/height boundary is at day 730; WHO's height-based standards start at day 731

**File at:** https://github.com/flame-cai/anthro/issues

---

**Version:** anthro 1.1.1 (`anthro.py` L293 and L375 use `days < 730`; JS `src/anthro.js` L177, L240).

**Repro** (`verification/py-anthro/repro_2.py`): girl, 730 d, 86.0 cm, 11.0 kg, measure omitted.
- anthro assumes standing, adds +0.7 cm and uses the weight-for-height table: HAZ +0.0928, WHZ −0.6471, BAZ −0.6106.
- WHO: day 730 is still length-based, so there is no adjustment and the weight-for-length table is used: HAZ −0.1243, WHZ −0.4726, BAZ −0.4159.

**Source:** WHO MGRS 2006, *Methods and development*, p.xviii and §6.1 p.229 ("the length-based interval ends at 730 days and the
height-based interval starts at 731 days"); WHO Anthro manual §3.2.3 p.9 ("up to 730 days, inclusive").

**Suggested fix:** `< 731` in both places.
