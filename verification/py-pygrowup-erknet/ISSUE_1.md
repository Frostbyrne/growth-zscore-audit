**Target:** GitHub issues are disabled on https://github.com/eyal-erknet/pygrowup. Send to the maintainer listed at https://pypi.org/project/pygrowup-erknet/ or open a PR.

**Title:** Weight-for-age z-scores beyond ±3 SD skip the WHO restricted LMS method (WFL/WFH/BMI apply it)

**Body:**

Hello, and thank you for pygrowup-erknet. In 0.9.4 the weight-for-length, weight-for-height and BMI-for-age tables subclass `WhoRightSkewedGrowthTable`, which applies the WHO restricted application of the LMS method for |z| > 3. The weight-for-age tables subclass the plain `WhoGrowthTable` instead (https://github.com/eyal-erknet/pygrowup/blob/862eacca0176bcd8722150b531738d4b7762836f/pygrowup_erknet/tables/who/weight_for_age_boys.py#L2-L5, same for girls). WHO prescribes the restricted method for all weight-based indicators, weight-for-age included (WHO MGRS Group, *WHO Child Growth Standards: Methods and development*, 2006, ch. 7, pp. 302–303). WHO's published SD4/SD4neg columns for weight-for-age are computed this way.

**Minimal repro**
```python
from pygrowup_erknet import Calculator
c = Calculator()
print(c.wfa(measurement=5.2, age_in_months=600/30.4375, sex="M"))   # -6.894
```
**Expected** (WHO, boy aged 600 days, 5.2 kg): WAZ −5.99.
**Actual:** −6.89.

**Impact:** classification at −3/−2 does not change, but values beyond ±3 are off by up to ~10 z. The standard WHO plausibility flag (WAZ < −6 or > 5) then excludes children who are in fact severely underweight. In a real survey of 22,756 children, underweight prevalence went from 23.08 % to 22.93 %.

**Suggested fix:** make `WhoWeightForAgeBoys/Girls` subclass `WhoRightSkewedGrowthTable`.
