**Target:** https://github.com/ewheeler/pygrowup/issues/new

**Title:** adjust_height_data=True adds 0.7 to the weight, not the height, in wfh()

**Body:**

In pygrowup 0.8.2, `zscore_for_measurement()` applies the recumbent/standing correction to `y`, which is the measurement being scored (the **weight** for wfl/wfh), not to the height used for the table lookup (https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L346-L355):

```python
if indicator == "wfh" and self.adjust_height_data:
    y = y + D('0.7')          # y is the weight in kg
```
and `wfl` subtracts 0.7 from the weight when 65.7 < weight < 120.7 (this never applies to a child).

**Minimal repro**
```python
from pygrowup import Calculator
print(Calculator().wfh("10.3", "29", "M", "88.0"))                         # -2.39
print(Calculator(adjust_height_data=True).wfh("10.3", "29", "M", "88.0"))  # -1.53
print(Calculator().wfh("11.0", "29", "M", "88.0"))                         # -1.53  (= weight + 0.7 kg)
```
**Expected:** the WHO standardisation changes the length/height by ±0.7 cm (WHO 2006 *Methods and development* §3.1 p. 13; WHO Anthro manual §3.2.3): +0.7 cm for a child under 24 months measured standing, −0.7 cm for a child aged 24 months or more measured lying. The weight is never changed. For this 29-month-old measured standing nothing changes, so WHZ = −2.39 (moderate wasting).
**Actual:** −1.53 (normal). With the option on, every weight-for-height z-score is about 0.7–0.9 too high.

**Impact:** a user who enables the option to follow the WHO specification gets wasting cases missed systematically.

**Suggested fix:** take a `recumbent`/position argument, adjust the *height* (and use the adjusted value for lhfa and BMI too), and leave the weight unchanged. The same code is in jsgrowup (`adjustHeightData`).
