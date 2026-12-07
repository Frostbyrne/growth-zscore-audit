"""R6: bilateral oedema does not suppress WFA, WFL/H or BMI (anthro.py L284-285 only adds a warning).
WHO: weight-based z-scores are not computed for oedematous children (Anthro manual s3.2.2 p.8; igrowup
SAS l.930-937; anthro R). The warning text also says oedema may OVERestimate malnutrition; oedema adds
fluid weight, so weight-based z-scores UNDERestimate wasting."""
# pip install anthro==1.1.1   (PyPI "anthro", flame-cai; https://github.com/flame-cai/anthro @ v1.1.1 = 48d686cc)
# WHO values: growth-audit reference/who2006.py (mpmath; validated vs WHO SD tables, igrowup SAS, anthro R).
from anthro import compute

r = compute(dict(sex='m', age_days=400, weight_kg=8.0, height_cm=75.0, measure='L', oedema=True))
print('anthro:', {k: r[k] for k in ('z_wfa', 'z_wflh', 'z_bmi', 'wflh')}, r['warnings'])
print('WHO   : waz/whz/baz NA (child with bilateral pitting oedema is classified SAM regardless of WHZ)')
