"""pygrowup-erknet 0.9.4 -- E1: weight-for-age is computed WITHOUT the restricted application of
the LMS method beyond +-3 SD, although WFL, WFH and BMI tables do apply it. WHO TR 2006 ch.7
pp.302-303 prescribes it for all weight-based indicators (WFA, WFL/WFH, BMI-for-age).
The weight-for-age table classes subclass WhoGrowthTable instead of WhoRightSkewedGrowthTable.

Run:  adapters/py-pygrowup-erknet/.venv/bin/python verification/py-pygrowup-erknet/repro_1.py
      (pip install pygrowup-erknet==0.9.4; first use downloads WHO tables from cdn.who.int)
Source: https://github.com/eyal-erknet/pygrowup/blob/862eacca0176bcd8722150b531738d4b7762836f/pygrowup_erknet/tables/who/weight_for_age_boys.py#L2-L5  (vs weight_for_length_boys.py#L2-L5)
        https://github.com/eyal-erknet/pygrowup/blob/862eacca0176bcd8722150b531738d4b7762836f/pygrowup_erknet/tables/who/base.py#L23-L37
"""
from pygrowup_erknet import Calculator

c = Calculator()
age = 600 / 30.4375
print("boy 600 d, 5.2 kg   WAZ library=%.3f  WHO=-5.987  (WHO flag WAZ < -6: library value would be excluded as implausible)"
      % c.wfa(measurement=5.2, age_in_months=age, sex="M"))
print("boy 600 d, 6.0 kg   WAZ library=%.3f  WHO=-5.152" % c.wfa(measurement=6.0, age_in_months=age, sex="M"))
print("boy 600 d, 6.0 kg, 75.0 cm  WFL library=%.3f  WHO=-5.470  (restricted rule applied here)"
      % c.wfl(measurement=6.0, sex="M", length=75.0))
