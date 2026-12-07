"""R4: WFL/WFH returned outside the WHO-defined ranges (WFL 45-110 cm, WFH 65-120 cm; TR1 p.xviii,
Anthro manual s1.1 p.1). anthro.py L122-134 accepts a row up to 0.2 cm away when the exact row is missing,
and L378-379 falls back to the OTHER table (WFH for an under-2, WFL for an over-2)."""
# pip install anthro==1.1.1   (PyPI "anthro", flame-cai; https://github.com/flame-cai/anthro @ v1.1.1 = 48d686cc)
# WHO values: growth-audit reference/who2006.py (mpmath; validated vs WHO SD tables, igrowup SAS, anthro R).
from anthro import compute

for p in (dict(sex='m', age_days=0, weight_kg=2.0, height_cm=44.8, measure='L'),
          dict(sex='m', age_days=600, weight_kg=15.0, height_cm=112.0, measure='L'),
          dict(sex='f', age_days=1187, weight_kg=13.8, height_cm=57.5)):
    r = compute(p)
    print(p, '-> anthro z_wflh', r['z_wflh'], r['wflh'], '| WHO: NA (out of range)')
