"""R1: non-integer age_days rounded with Python round() = round-half-to-EVEN (anthro.py L259).
WHO rounds halves UP (Anthro manual s3.2.1 p.8: 730.5 d -> 731; igrowup SAS round(); anthro R round_up).
The JS build of the same library uses Math.round (half-up) -- the Python port diverges from it.
Real surveys record age in months; months*30.4375 ends in .5 for 8, 24, 40, 56 months (8.4% of a
22,756-child survey), so 24.0 and 56.0 months are scored one day early (730 / 1704 instead of 731 / 1705)."""
# pip install anthro==1.1.1   (PyPI "anthro", flame-cai; https://github.com/flame-cai/anthro @ v1.1.1 = 48d686cc)
# WHO values: growth-audit reference/who2006.py (mpmath; validated vs WHO SD tables, igrowup SAS, anthro R).
from anthro import compute

r = compute(dict(sex='m', age_days=2.5, weight_kg=2.6, height_cm=49.0))
print('age 2.5 d   -> anthro day', r['age_days'], 'z_wfa', r['z_wfa'], '| WHO day 3, waz -1.6910')
r = compute(dict(sex='m', age_days=730.5, weight_kg=12.0, height_cm=87.0))
print('age 730.5 d -> anthro day', r['age_days'], 'measure', r['measure'], 'adj', r['height_cm_adj'], 'z_lhfa', r['z_lhfa'],
      '| WHO day 731, height table, no adjustment, haz -0.0426')
