"""pygrowup2 1.0.0 — lhfa() defaults to recumbent=False, so a length passed the way the README shows
(no `recumbent` argument) for a child < 2 years gets +0.7 cm added.
Run: adapters/py-pygrowup2/.venv/bin/python verification/py-pygrowup2/repro_1.py   (pip install pygrowup2==1.0.0)
"""
from importlib.metadata import version
from decimal import Decimal
from pygrowup import Observation          # NB: pygrowup2 installs the import name `pygrowup`
assert version("pygrowup2") == "1.0.0", version("pygrowup2")

# README "Usage" example verbatim: a 13-month-old boy (age_in_days=13*30), length 77 cm
obs = Observation(sex=Observation.MALE, age_in_days=13 * 30)
print("README call  lhfa(77)                 :", obs.length_or_height_for_age(Decimal("77")))
print("explicit     lhfa(77, recumbent=True) :", obs.lhfa(Decimal("77"), recumbent=True))
print("WHO (reference, measure unknown or lying): 0.12 ; WHO if truly measured standing: 0.41")
# Output: 0.41 / 0.12 -> the README call silently treats the child as measured standing (+0.7 cm, +0.29 z).
