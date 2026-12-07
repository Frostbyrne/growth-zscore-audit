"""pygrowup2 1.0.0 — age_in_days=0 (newborn) and missing age both crash Observation() with TypeError.
`if age_in_days:` treats 0 as "not supplied", self.t stays None, then `if self.t < 0` raises.
The docstring says WFL/WFH need no age, but Observation(sex) without an age also raises.
Run: adapters/py-pygrowup2/.venv/bin/python verification/py-pygrowup2/repro_3.py
"""
from importlib.metadata import version
from decimal import Decimal
from pygrowup import Observation
assert version("pygrowup2") == "1.0.0"
for kw in ({"age_in_days": 0}, {}):
    try:
        o = Observation(sex=Observation.MALE, **kw)
        print(kw, "wfa(3.3) =", o.wfa(Decimal("3.3")))
    except Exception as e:
        print(kw, "->", type(e).__name__, e)
print("WHO: day-0 boy 3.3 kg / 49.9 cm -> WAZ -0.10, HAZ 0.01, WHZ -0.03; age unknown 9.6 kg / 77 cm -> WHZ -0.37")
