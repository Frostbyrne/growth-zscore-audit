**Target:** https://github.com/ewheeler/pygrowup/issues/new

**Title:** wfl() switches to the weight-for-height table for children under 2 years longer than 86 cm

**Body:**

Hello, and thank you for pygrowup. While comparing several WHO growth-standard implementations against WHO's published method, we found the following in pygrowup 0.8.2 (PyPI; same code as master @ 862f1ed).

`Observation.resolve_table()` sends any `wfl` request with length > 86 cm to the WFH (2–5 y) table, whatever the child's age (https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L105-L112). Under the WHO Child Growth Standards, a child under 24 months is assessed with the weight-for-length table over its whole range, 45–110 cm (WHO Multicentre Growth Reference Study Group, *WHO Child Growth Standards: Methods and development*, 2006, p. xviii and §6.1; WHO Anthro manual §3.3.2). The WFH table at x cm is roughly the WFL table at x + 0.7 cm, so these children get WHZ values about 0.15–0.2 lower.

**Minimal repro**
```python
from pygrowup import Calculator
c = Calculator()
print(c.wfl("9.9", "23", "F", "87.0"))   # -2.14
print(c.wfl("9.9", "23", "F", "86.0"))   # -1.70  (control: no switch)
```
**Expected** (WHO WFL table, girls, 87.0 cm, linear interpolation not needed): WHZ = −1.96.
**Actual:** −2.14.

**Impact:** a 23-month-old girl who is normal by WHO (−1.96) is classified as moderately wasted (< −2), which can mean admission to a feeding programme. In our test set this switch alone changed the wasting/overweight category for 209 of about 23,000 synthetic children. In a real survey of 22,756 children it changed 10.

**Suggested fix:** choose the table by age (under 24 months → WFL, 45–110 cm; otherwise WFH, 65–120 cm), and return an error outside those ranges instead of switching tables. The same block exists in jsgrowup.
