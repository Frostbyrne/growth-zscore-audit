"""e-baumer/zscores @ c3462a5 -- B1: age-based z-scores use the WHO monthly tables at an integer
month (the API documents age as "integer, age of child in months"; a fractional month raises
IndexError), so a child is scored at the start of its month -- up to 30 days of growth off.
WHO software uses the daily tables (Anthro manual 3.2.1).
Run: adapters/py-ebaumer-zscores/.venv/bin/python verification/py-ebaumer-zscores/repro_1.py
Source: https://github.com/e-baumer/zscores/blob/c3462a5e4d8bbc93b94ec3b75bc16b20ba7dc503/zscore_finder.py#L178-L180
"""
from _common import zs, show
show("boy 360 d (11.83 mo -> age=11), 70.5 cm  LFA", lambda: zs.z_score(gender=1, measure='lfa', length=70.5, age=11), -2.129,
     "<- WHO stunted; library not stunted")
show("boy 29 d (age=0), 3.0 kg  WFA", lambda: zs.z_score(gender=1, measure='wfa', weight=3.0, age=0), -2.739,
     "<- WHO underweight")
show("fractional age 11.83", lambda: zs.z_score(gender=1, measure='lfa', length=70.5, age=360 / 30.4375), -2.129)
