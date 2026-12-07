"""pygrowup 0.8.2 -- root cause PG2: weight-for-length requested for a child under 2 years with
length > 86 cm is silently scored against the weight-for-HEIGHT table (and wfh < 65 cm against
WFL). WHO: under 24 months use the WFL table over its whole range 45-110 cm.
The WFH table at x cm is roughly the WFL table at x+0.7 cm, so these children are shifted
by ~0.15-0.2 z towards wasting.

Run:  adapters/py-pygrowup/.venv/bin/python verification/py-pygrowup/repro_2.py
Source: https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L105-L112
"""
from _common import show
from pygrowup import Calculator

calc = Calculator()
show("girl 700 d (23 mo), 87.0 cm lying, 9.9 kg  WFL", calc.wfl("9.9", "23", "F", "87.0"), -1.9600,
     "<- WHO: normal; pygrowup: MAM (< -2)")
show("girl 700 d, 86.0 cm lying, 9.9 kg  WFL (no reroute)", calc.wfl("9.9", "23", "F", "86.0"), -1.7008, "<- control: same child at 86 cm agrees")
