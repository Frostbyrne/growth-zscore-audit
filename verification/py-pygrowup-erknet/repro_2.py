"""pygrowup-erknet 0.9.4 -- E2: the age row is chosen as the nearest tabulated day with ties going
to the LOWER day, so an exact half day rounds down. WHO (Anthro manual 3.2.1 p.8: "when age is
imported as exactly 24 months [730.5 d], the software will derive 731 days"; igrowup SAS round();
anthro round_up) rounds halves up. Whole-month ages of 8, 24, 40, 56 months are exact half days
(x*30.4375). At exactly 24 months the library uses day 730 -- the last LENGTH row -- instead of
day 731, the first HEIGHT row, a 0.7 cm shift in the median (~0.2 z).

Run:  adapters/py-pygrowup-erknet/.venv/bin/python verification/py-pygrowup-erknet/repro_2.py
Source: https://github.com/eyal-erknet/pygrowup/blob/862eacca0176bcd8722150b531738d4b7762836f/pygrowup_erknet/tables/table.py#L52-L60 (min(keys, key=abs(k - index_value)))
        https://github.com/eyal-erknet/pygrowup/blob/862eacca0176bcd8722150b531738d4b7762836f/pygrowup_erknet/tables/who/base.py#L17-L21 (keys = day / 30.4375)
"""
from pygrowup_erknet import Calculator

c = Calculator()
print("boy, age_in_months=24 (730.5 d), height 81.1 cm  HAZ library=%.3f  WHO=-1.973  (library: stunted; WHO: not stunted)"
      % c.lhfa(measurement=81.1, age_in_months=24, sex="M"))
print("same child, age_in_months=731/30.4375            HAZ library=%.3f  (control: day 731 agrees with WHO)"
      % c.lhfa(measurement=81.1, age_in_months=731 / 30.4375, sex="M"))
