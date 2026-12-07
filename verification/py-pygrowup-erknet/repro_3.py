"""pygrowup-erknet 0.9.4 -- E3 (documented default): adjust_height_data=False, so the 0.7 cm
length/height standardisation (WHO TR 2006 p.13; Anthro manual 3.2.3) is not applied and
is_recumbent_height is ignored. If a user enables it, is_recumbent_height defaults to False,
so every child < 2 y whose position is not passed gets +0.7 cm.
Plus LOW items: E4 nearest 0.1 cm WFL/WFH row (no interpolation), E5 WFL > 110 cm silently uses
the WFH table, E6 1856 < age_days < 1856.5 -> DataNotFoundError, E7 negative measurement returns
a complex number.

Run:  adapters/py-pygrowup-erknet/.venv/bin/python verification/py-pygrowup-erknet/repro_3.py
Source: https://github.com/eyal-erknet/pygrowup/blob/862eacca0176bcd8722150b531738d4b7762836f/pygrowup_erknet/pygrowup.py#L145-L155 ; https://github.com/eyal-erknet/pygrowup/blob/862eacca0176bcd8722150b531738d4b7762836f/pygrowup_erknet/pygrowup.py#L71-L83 ; https://github.com/eyal-erknet/pygrowup/blob/862eacca0176bcd8722150b531738d4b7762836f/pygrowup_erknet/tables/table.py#L52-L60
"""
from pygrowup_erknet import Calculator

c = Calculator()
a = 400 / 30.4375
print("E3 boy 400 d, 71.6 cm STANDING  HAZ library=%.3f  WHO=-1.965 (library: stunted)"
      % c.lhfa(measurement=71.6, age_in_months=a, sex="M", is_recumbent_height=False))
on = Calculator(adjust_height_data=True)
print("E3 same, adjust_height_data=True              HAZ library=%.3f  WHO=-1.965" % on.lhfa(measurement=71.6, age_in_months=a, sex="M"))
print("E4 boy 70.25 cm, 7.0 kg  WFL library=%.4f  WHO=-2.4095 (interpolated)" % c.wfl(measurement=7.0, sex="M", length=70.25))
print("E5 boy 700 d, 111.0 cm lying, 18 kg  WFL library=%.3f  WHO=NA (WFL defined 45-110 cm)" % c.wfl(measurement=18.0, sex="M", length=111.0))
try:
    print(c.wfa(measurement=18.0, age_in_months=1856.4 / 30.4375, sex="M"))
except Exception as e:
    print("E6 boy 1856.4 d, 18 kg  WAZ library=%s  WHO=-0.201 (day 1856)" % type(e).__name__)
print("E7 weight -1 kg  WAZ library=%r  WHO=NA" % (c.wfa(measurement=-1.0, age_in_months=10, sex="M"),))
