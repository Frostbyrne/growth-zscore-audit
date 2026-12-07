**Target:** https://github.com/ewheeler/pygrowup/issues/new

**Title:** Weight-for-length/height uses lengths rounded to 0.5 cm; WHO publishes 0.1 cm tables

**Body:**

pygrowup 0.8.2 rounds the length or height to the nearest 0.5 cm and uses that table row, with no interpolation (https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L43-L80). The bundled JSON tables are the old 0.5 cm WHO tables. WHO also publishes WFL/WFH LMS values in 0.1 cm steps (the "expanded tables"), and WHO's own software (igrowup macros, the anthro R package) interpolates L, M and S linearly between rows.

**Minimal repro**
```python
from pygrowup import Calculator
print(Calculator().wfl("7.2", "16", "M", "70.2"))   # -1.96 (uses the 70.0 cm row)
```
**Expected** (WHO, boys, 70.2 cm, 7.2 kg): WHZ = −2.03 (moderate wasting).
**Actual:** −1.96 (normal).

**Impact:** errors of up to about 0.4 z. In a real survey of 22,756 children (lengths to 0.1 cm), 166 children changed wasting/overweight category, and WHZ-based GAM prevalence fell from 8.20 % to 8.14 %.

**Suggested fix:** ship the 0.1 cm expanded tables (https://www.who.int/tools/child-growth-standards/standards/weight-for-length-height) and interpolate L, M and S linearly between the two bracketing rows.
