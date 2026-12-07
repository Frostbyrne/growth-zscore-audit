"""pygrowup 0.8.2 -- root cause PG5: restricted application of the LMS method beyond +-3 SD
(WHO TR 2006 ch.7 pp.302-303) is OFF by default (adjust_weight_scores=False; documented in the
README as a deliberate choice), and even when switched on it is not applied to BMI-for-age.
Classification at -3/-2/+2/+3 is unchanged, but values beyond +-3 differ by up to several z and
the WHO plausibility flags (WAZ < -6, |WHZ| > 5 ...) then exclude different children.

Run:  adapters/py-pygrowup/.venv/bin/python verification/py-pygrowup/repro_5.py
Source: https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L407-L416
"""
from _common import show
from pygrowup import Calculator

calc = Calculator()
on = Calculator(adjust_weight_scores=True)
show("boy 600 d, 5.2 kg  WAZ default", calc.wfa("5.2", "19", "M"), -5.9870,
     "<- WHO: kept (>= -6); pygrowup: flagged implausible (< -6)")
show("boy 600 d, 5.2 kg  WAZ adjust_weight_scores=True", on.wfa("5.2", "19", "M"), -5.9870)
bmi = repr(6.0 / 0.75 ** 2)
show("boy 600 d, 6.0 kg, 75 cm  BAZ adjust_weight_scores=True", on.bmifa(bmi, "19", "M"), -5.3115,
     "<- BMI never restricted")
