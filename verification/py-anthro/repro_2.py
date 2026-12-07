"""R2: length->height switch at day 730 instead of 731 (anthro.py L293 and L375: 'days < 730').
WHO: length-based interval ends at 730 days, height-based starts at 731 (TR1 p.xviii, s6.1 p.229;
WHO Anthro manual s3.2.3 p.9 'up to 730 days, inclusive'). With measure omitted the library infers
'H' at day 730, then adds +0.7 cm for LHFA/BMI because the day-730 LHFA row is length-based, and
scores weight on the weight-for-HEIGHT table."""
# pip install anthro==1.1.1   (PyPI "anthro", flame-cai; https://github.com/flame-cai/anthro @ v1.1.1 = 48d686cc)
# WHO values: growth-audit reference/who2006.py (mpmath; validated vs WHO SD tables, igrowup SAS, anthro R).
from anthro import compute

r = compute(dict(sex='f', age_days=730, weight_kg=11.0, height_cm=86.0))
print('anthro: measure', r['measure'], 'height_cm_adj', r['height_cm_adj'], 'z_lhfa', r['z_lhfa'], 'z_wflh', r['z_wflh'], 'z_bmi', r['z_bmi'])
print('WHO   : measure L (no adjustment), haz -0.1243, whz -0.4726 (WFL), baz -0.4159')
