"""PediaZ v.01 — age-based z-scores use the WHO *monthly* LMS tables linearly interpolated in age, not the
WHO daily tables. LMS curves are strongly non-linear in the first weeks, so z is off by up to ~0.3 (WFA)
and >2 (BMI-for-age) for infants < 1 month.  Run: adapters/py-pediaz/.venv/bin/python verification/py-pediaz/repro_1.py
"""
from repro_common import pediaz
D = 30.4375
cases = [("f", 10 / D, 3.6, 52.0), ("m", 7 / D, 3.0, 50.0), ("m", 14 / D, 3.0, 50.0)]
print(pediaz(cases))
print("WHO (daily tables, reference --round2):")
print("  girl 10 d 3.6 kg 52 cm: WFA  0.33 HFA  0.61 BFA -0.00   (PediaZ:  0.11  0.72 -0.34)")
print("  boy   7 d 3.0 kg 50 cm: WFA -1.02 HFA -0.59 BFA -1.05   (PediaZ: -1.25 -0.52 -1.47)")
print("  boy  14 d 3.0 kg 50 cm: WFA -1.54 HFA -1.23 BFA -1.32   (PediaZ: -1.74 -1.10 -1.75)")
