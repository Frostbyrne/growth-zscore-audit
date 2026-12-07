**Title:** WHO 2006 height-for-age, girls: the row at decimal_age 5.0021 (day 1827) contains the boys' LMS values

**File at:** https://github.com/rcpch/rcpchgrowth-python/issues

---

Hello. We're running a differential audit of open-source WHO Child Growth Standards implementations against a reference validated on
WHO's tables. rcpchgrowth matched WHO to < 1e-11 on every row we checked except this one.

**Version:** rcpchgrowth 4.6.5 (tag v4.6.5, 842463e). The row appears to have been added in 84486de and first released in v4.5.0.

**Data:** `rcpchgrowth/data_tables/who/who_children.json` L13340–13345 (female, height, decimal_age 5.0021) is
`{L: 1.0, M: 109.9773, S: 0.04214}`. That is identical to the male row (L6583–6588). WHO's girls' length/height-for-age at day 1827 is
**L 1, M 109.4362, S 0.04347** (WHO expanded tables `lhfa_girls_z_exp`; igrowup `lenanthro.txt`).

**Repro**
```python
from datetime import date, timedelta
from rcpchgrowth import Measurement
b = date(2020, 1, 1)
for d in (1826, 1827, 1828):
    m = Measurement(sex="female", birth_date=b, observation_date=b + timedelta(days=d),
                    measurement_method="height", observation_value=100.0, reference="who")
    print(d, m.measurement["measurement_calculated_values"]["chronological_sds"])
# 1826 -1.9807   1827 -2.1529   1828 -1.9869
```

**Expected at day 1827:** (100.0 − 109.4362)/(109.4362 × 0.04347) = **−1.9836**. The library gives −2.1529, which crosses the −2 SD
(stunting) line for this child.

**Suggested fix:** set that row to M 109.4362, S 0.04347. Optionally, the eight rows rounded to 5.0021 could carry the exact decimal age
1827/365.25 = 5.0020533881.
