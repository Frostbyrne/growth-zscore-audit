"""pygrowup2 1.0.0 — lhfa() switches the 0.7 cm length/height adjustment at t >= 730 (365*2), but the
WHO length table runs through day 730 and height starts at day 731 (TR1 p.xviii / §6.1; Anthro manual
§3.2.3). At exactly day 730 a standing height gets no +0.7 and a recumbent length gets -0.7, while it is
still scored on the *length* row. (Fixed in the JS port jsgrowup2 1.0.8, 2026-09-16; still in pygrowup2.)
Run: adapters/py-pygrowup2/.venv/bin/python verification/py-pygrowup2/repro_4.py
"""
from importlib.metadata import version
from decimal import Decimal
from pygrowup import Observation
assert version("pygrowup2") == "1.0.0"
o = Observation(sex=Observation.MALE, age_in_days=730)
print("day 730, 82.0 cm lying   :", o.lhfa(Decimal("82.0"), recumbent=True), " WHO: -1.90")
print("day 730, 82.0 cm standing:", o.lhfa(Decimal("82.0"), recumbent=False), " WHO: -1.67")
# Output: -2.13 (lying: wrongly -0.7 -> 'stunted') and -1.90 (standing: missing +0.7)
