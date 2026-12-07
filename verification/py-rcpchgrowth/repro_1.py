"""RC1 (LOW, design limitation): rcpchgrowth has no measurement-position input. For reference='who' it
uses the WHO length (infant) table below decimal age 2.0 and the height table from 2.0 y (who.py L85-112,
v4.6.5), and never applies the WHO 0.7 cm length/height conversion. A standing height entered for an
under-2 (or a recumbent length for an over-2) is therefore scored without conversion.
WHO: +0.7 cm for a standing measurement < 731 d, -0.7 cm for a recumbent one >= 731 d (WHO Anthro manual
s3.2.3 pp.8-9; TR1 s3.1 p.13; igrowup SAS l.384-399).
pip install rcpchgrowth==4.6.5"""
import datetime as dt
from rcpchgrowth import Measurement
b = dt.date(2020, 1, 1)
def sds(days, method, value, sex='male'):
    m = Measurement(sex=sex, birth_date=b, observation_date=b + dt.timedelta(days=days),
                    measurement_method=method, observation_value=value, reference='who').measurement
    return m['measurement_calculated_values']['chronological_sds']
print('boy 300 d, 70.0 cm measured STANDING: rcpch', round(sds(300, 'height', 70.0), 4), '| WHO (70.7 cm) haz -1.0513')
print('boy 1000 d, 85.0 cm measured LYING   : rcpch', round(sds(1000, 'height', 85.0), 4), '| WHO (84.3 cm) haz -2.7204')
print('same children, position = age-appropriate: rcpch matches WHO to <1e-11 (no conversion needed)')
