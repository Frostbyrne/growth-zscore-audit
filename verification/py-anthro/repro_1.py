"""R3: weight-for-length/height ignores the 0.7 cm length/height standardisation.
anthro.py L369-383 (v1.1.1) looks the WFL/WFH row up with the raw height_cm, although LHFA (L346-357)
and BMI (L393) use the adjusted value. WHO: WHO Anthro manual s3.2.3 p.9 -- the converted value is used
'for deriving all relevant indicator results'; igrowup SAS l.384-399; anthro R adjust_lenhei."""
# pip install anthro==1.1.1   (PyPI "anthro", flame-cai; https://github.com/flame-cai/anthro @ v1.1.1 = 48d686cc)
# WHO values: growth-audit reference/who2006.py (mpmath; validated vs WHO SD tables, igrowup SAS, anthro R).
from anthro import compute

cases = [  # (params, WHO WHZ)
    (dict(sex='m', age_days=400, weight_kg=8.1, height_cm=75.0, measure='H'), -2.1671971940854254),   # standing <2y -> 75.7 cm
    (dict(sex='m', age_days=1000, weight_kg=11.0, height_cm=90.0, measure='L'), -1.8546785602561043), # lying >=2y -> 89.3 cm
]
for p, who in cases:
    r = compute(p)
    print(p, '\n   anthro z_wflh =', r['z_wflh'], r['wflh'], '| height_cm_adj used for LHFA =', r['height_cm_adj'],
          '\n   WHO WHZ       =', round(who, 4), 'MAM' if who < -2 else 'Normal')
# Expected: -2.1672 (MAM) and -1.8547 (Normal). Actual: -1.9812 (Normal) and -2.0265 (MAM).
