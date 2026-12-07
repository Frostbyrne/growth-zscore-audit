**Target:** GitHub issues are disabled on https://github.com/eyal-erknet/pygrowup. Send to the maintainer listed at https://pypi.org/project/pygrowup-erknet/ or open a PR.

**Title:** Exact half-day ages round down: at 24.0 months the length table (day 730) is used instead of the height table (day 731)

**Body:**

pygrowup-erknet 0.9.4 picks the age row with `min(keys, key=lambda k: abs(k - index_value))` (https://github.com/eyal-erknet/pygrowup/blob/862eacca0176bcd8722150b531738d4b7762836f/pygrowup_erknet/tables/table.py#L52-L60), where the keys are day/30.4375. For an exact half day both neighbours are equally close, and `min` returns the first key, i.e. the **lower** day. Ages given in whole months are exact half days whenever months ≡ 8 (mod 16) (8, 24, 40, 56 months → 243.5, 730.5, 1217.5, 1704.5 days).

WHO rounds halves up: WHO Anthro manual §3.2.1 p. 8, "when age is imported as exactly 24 months, the software will derive 731 days and not 730.5". The igrowup macros use `round()` and the anthro R package uses `round_up`. At 24 months this matters a lot: day 730 is the last **length** row and day 731 the first **height** row of the length/height-for-age and BMI-for-age tables, about 0.7 cm apart in the median.

**Minimal repro**
```python
from pygrowup_erknet import Calculator
c = Calculator()
print(c.lhfa(measurement=81.1, age_in_months=24, sex="M"))            # -2.194 (day 730)
print(c.lhfa(measurement=81.1, age_in_months=731/30.4375, sex="M"))   # -1.973 (day 731)
```
**Expected:** −1.97 (WHO, day 731, height table; not stunted).
**Actual:** −2.19 (stunted).

**Impact:** in a real survey of 22,756 children with ages recorded in whole months, 722 children were exactly 24 months old. 82 of them changed stunting category and 58 changed BMI category. Stunting prevalence went from 37.66 % to 37.80 %.

**Suggested fix:** for age-based tables, round to the day explicitly, `day = math.floor(age_in_months * 30.4375 + 0.5)`, and look up that day, instead of using the float nearest-key search. (This also avoids the O(n) scan per call.)
