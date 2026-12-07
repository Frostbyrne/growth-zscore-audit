"""R7 (LOW, inherited from WHO anthro R 1.1.0 tables): MAX_AGE_DAYS = 1826 (anthro.py L19, L314-318) and
bundled tables end at day 1826, so ages 1827-1856 d get no z-scores at all. WHO tables, igrowup and
Anthro PC run to day 1856 ('60 completed months', Anthro manual s3.3.2 p.10). See AMBIGUITIES.md A1.
R5 (LOW): no interpolation between 0.1 cm rows (L124 rounds height to 0.1 cm); 2-decimal lengths only."""
# pip install anthro==1.1.1   (PyPI "anthro", flame-cai; https://github.com/flame-cai/anthro @ v1.1.1 = 48d686cc)
# WHO values: growth-audit reference/who2006.py (mpmath; validated vs WHO SD tables, igrowup SAS, anthro R).
from anthro import compute

r = compute(dict(sex='m', age_days=1840, weight_kg=17.0, height_cm=108.0, measure='H'))
print('1840 d: anthro', r['z_wfa'], r['wfa'], '| WHO waz -0.5921, haz -0.4753, whz -0.5494, baz -0.4797')
r = compute(dict(sex='m', age_days=400, weight_kg=8.5, height_cm=75.05, measure='L'))
print('75.05 cm: anthro z_wflh', r['z_wflh'], '| WHO -1.3849 (interpolated L,M,S)')
