"""R8: age unknown -> no weight-for-length/height (anthro.py L309-312 returns before WFLH).
WHO: with unknown age only WFL/WFH is computed, table chosen from the measure (or <87 cm -> WFL)
(Anthro manual s3.2.1 p.8, s3.2.3 p.9; igrowup SAS l.370-375; anthro R)."""
# pip install anthro==1.1.1   (PyPI "anthro", flame-cai; https://github.com/flame-cai/anthro @ v1.1.1 = 48d686cc)
# WHO values: growth-audit reference/who2006.py (mpmath; validated vs WHO SD tables, igrowup SAS, anthro R).
from anthro import compute

r = compute(dict(sex='m', weight_kg=8.5, height_cm=75.0, measure='L'))
print('anthro z_wflh:', r['z_wflh'], '|', r['wflh'], '| WHO: whz -1.3717')
