"""pygrowup2 1.0.0 — fractional age_in_days is truncated with int() instead of rounded to the nearest
day (WHO Anthro manual §3.2.1 p.8: 730.5 d "will derive 731 days"). At exactly 24 months (730.5 d)
this selects the last *length* row (day 730) instead of the first *height* row (day 731).
Run: adapters/py-pygrowup2/.venv/bin/python verification/py-pygrowup2/repro_2.py
"""
from importlib.metadata import version
from decimal import Decimal
from pygrowup import Observation
assert version("pygrowup2") == "1.0.0"

# Boy aged exactly 24.0 months = 730.5 days, 82.0 cm, measured standing (the position appropriate for >= 24 mo)
o = Observation(sex=Observation.MALE, age_in_days=730.5)
print("t used by library      :", o.t)                                    # 730
print("lhfa(82.0, recumbent=False):", o.lhfa(Decimal("82.0"), recumbent=False))
print("WHO (day 731, height table, no adjustment): -1.68")
# Output: t=730 and -1.90  (length table row 730; t>=730 so no +0.7) -> 0.22 z too low.
# Same truncation for the weight indicators, e.g. a 19.93-day-old boy is scored on day 19 instead of 20:
o = Observation(sex=Observation.MALE, age_in_days=19.9297)
print("wfa(4.6) at 19.9297 d  :", o.wfa(Decimal("4.6")), " WHO (day 20): 1.00")
