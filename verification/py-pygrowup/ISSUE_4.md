**Target:** https://github.com/ewheeler/pygrowup/issues/new

**Title:** adjust_weight_scores=True does not apply the restricted LMS method to BMI-for-age

**Body:**

With `Calculator(adjust_weight_scores=True)`, pygrowup 0.8.2 applies the WHO restricted application of the LMS method (z beyond ±3 SD) only to wfa, wfl and wfh. BMI-for-age is returned unadjusted (https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L411-L416). WHO applies the rule to all weight-based indicators, BMI-for-age included (WHO 2006 *Methods and development*, ch. 7, pp. 302–303; WHO's published BMI SD tables are computed with it).

**Minimal repro**
```python
from pygrowup import Calculator
print(Calculator(adjust_weight_scores=True).bmifa(repr(6.0/0.75**2), "19", "M"))   # -5.86
```
**Expected** (WHO, boy aged 600 days, BMI 10.67): −5.31.
**Actual:** −5.86.

**Impact:** classification at −3/−2/+2/+3 does not change, but values beyond ±3 are off by up to several z, and the WHO plausibility flag (|BAZ| > 5) then excludes different children. (We understand that leaving the rule off by default is a documented choice; this issue is only about the option being incomplete when it is turned on.)

**Suggested fix:** add `"bmifa"` to the list of indicators that get the restricted calculation.
