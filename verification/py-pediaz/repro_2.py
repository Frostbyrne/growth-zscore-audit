"""PediaZ v.01 — (a) age 0 is treated as missing (prepare() sets every value <= 0 to NaN), so newborns
measured on the day of birth get no z-scores; (b) ages between 60 and 61 completed months (1827-1856 d,
which WHO still scores) are clipped to the 60-month table row.
Run: adapters/py-pediaz/.venv/bin/python verification/py-pediaz/repro_2.py
"""
from repro_common import pediaz
print(pediaz([("m", 0.0, 3.3, 49.9), ("f", 1855 / 30.4375, 15.0, 100.0)]))
print("WHO: boy day 0 3.3 kg 49.9 cm -> WFA -0.10 HFA 0.01 WFL -0.03 BFA -0.12")
print("     girl 1855 d (60.94 mo) 15.0 kg 100.0 cm -> WFA -1.42 HFA -2.07 (stunted) WFH -0.16 BFA -0.19")
print("     (PediaZ: NaN row for the newborn; HFA -1.98 = not stunted for the 60.9-month girl)")
