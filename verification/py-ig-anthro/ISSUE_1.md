**Title:** Oedema: weight-for-age is still produced (WFL/H and BMI are correctly suppressed)

**File at:** https://github.com/mattschoenbauer/Intergrowth_Anthro_AnthroPlus/issues

---

Hello, and thanks for sharing this tool. We're running a differential audit of open-source WHO Child Growth Standards implementations
against a reference validated on WHO's SD tables, igrowup SAS and the WHO `anthro` R package. Your tool matched WHO on all 22,756
children of a real survey except in one respect.

**Version:** commit 54c8627 (`IG_Anthro_AP.py`).

**Repro:** boy, 400 days, 75 cm (lying), 7.0 kg, oedema = "y".
- Tool output: `zwei = -3.13` with "Subnutricao grave para a idade"; `zwfl` and `zbmi` are empty.
- Expected: weight-for-age should also be missing.

**Source:**
- WHO Anthro manual v3.2.2 §3.2.2 p.8: with bilateral pitting oedema "the software discards the weight value" and computes only the weight-independent indicators.
- The igrowup SAS macro sets `_ZWEI`, `_ZWFL` and `_ZBMI` missing.
- The anthro R package does the same.

The child is counted as severely malnourished on the basis of oedema, not of a weight that includes fluid.

**Cause:** `IG_Anthro_AP.py` L589–597 compute `zwei` unconditionally; only L600 (`if (not od == 'y')`) guards WFL/H and BMI.

**Suggested fix:** move the weight-for-age block under the same oedema check.
