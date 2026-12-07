"""pygrowup 0.8.2 -- root cause PG4: no length/height (0.7 cm) standardisation.
(a) Default: lhfa()/bmifa() have no measure/position argument, so a child < 24 months measured
    standing is not converted to length (+0.7 cm) and a child >= 24 months measured lying is not
    converted to height (-0.7 cm) (WHO TR 2006 p.13/xviii; Anthro manual 3.2.3). The README
    says this is intentional ("none of the existing software seems to implement this").
(b) BUG: when the user opts in with Calculator(adjust_height_data=True), wfh() adds 0.7 to the
    *weight* (y is the weight in the code), i.e. +0.7 kg, instead of to the height; wfl()
    likewise subtracts 0.7 from the weight if 65.7 < weight < 120.7 (never true for a child).

Run:  adapters/py-pygrowup/.venv/bin/python verification/py-pygrowup/repro_4.py
Source: https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L346-L355
"""
from _common import show
from pygrowup import Calculator

calc = Calculator()
show("(a) boy 400 d, 71.6 cm STANDING  HAZ (no +0.7)", calc.lhfa("71.6", "13", "M"), -1.9650,
     "<- WHO: not stunted; pygrowup: stunted")
adj = Calculator(adjust_height_data=True)
show("(b) boy 900 d, 88.0 cm standing, 10.3 kg  WFH default", calc.wfh("10.3", "29", "M", "88.0"), -2.3870)
show("(b) same child, Calculator(adjust_height_data=True)", adj.wfh("10.3", "29", "M", "88.0"), -2.3870,
     "<- +0.7 kg added to weight: MAM -> normal")
show("(b) same, weight 11.0 kg (=10.3+0.7), default", calc.wfh("11.0", "29", "M", "88.0"), float("nan"),
     "<- identical to the line above")
