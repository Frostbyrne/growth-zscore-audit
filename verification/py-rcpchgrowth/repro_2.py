"""RC2: girls' WHO 2006 height-for-age LMS row at decimal_age 5.0021 (day 1827) contains the BOYS' values.
rcpchgrowth/data_tables/who/who_children.json L13340-13345 (v4.6.5; row added in 84486de, first released
in v4.5.0): female height {L 1.0, M 109.9773, S 0.04214} == male row (L6583-6588).
WHO lhfa girls day 1827: L 1, M 109.4362, S 0.04347 (WHO expanded tables / igrowup lenanthro.txt /
anthro R day tables). All other 14,855 WHO 2006 day rows in the package match WHO exactly.
pip install rcpchgrowth==4.6.5"""
import datetime as dt
from rcpchgrowth import Measurement
b = dt.date(2020, 1, 1)
def haz(days, cm, sex='female'):
    return Measurement(sex=sex, birth_date=b, observation_date=b + dt.timedelta(days=days),
                       measurement_method='height', observation_value=cm, reference='who'
                       ).measurement['measurement_calculated_values']['chronological_sds']
for d in (1826, 1827, 1828):
    print(f'girl {d} d, 100.0 cm: rcpch haz {haz(d, 100.0):+.4f}')
# WHO: 1826 d -1.9807, 1827 d -1.9836, 1828 d -1.9869 (smooth, not stunted). rcpch 1827 d = -2.1529 -> "stunted" (boys M and S).
print('WHO   1827 d: (100.0 - 109.4362) / (109.4362 * 0.04347) =', round((100.0 - 109.4362) / (109.4362 * 0.04347), 4))
