"""pygrowup 0.8.2 -- root cause PG1: age-based z-scores use the WHO *monthly* tables at the
completed month (and the 0-13-week tables at the completed week), never the WHO daily tables.
With the README's own helper (helpers.date_to_age_in_months -> str(int(days/30.4375))) a child
aged 29 days is scored against the birth row (week 0).

Run:  adapters/py-pygrowup/.venv/bin/python verification/py-pygrowup/repro_1.py
      (pip install six setuptools && pip install --no-build-isolation pygrowup==0.8.2)
Source: https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L82-L97
        https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/helpers.py#L98-L101
WHO values: reference/who2006.py (WHO daily tables, age rounded to the nearest day).
"""
from _common import show
from pygrowup import Calculator, helpers
import datetime

calc = Calculator()   # README defaults
# README: valid_age = helpers.date_to_age_in_months(dob)
dob = datetime.date.today() - datetime.timedelta(days=29)
age = helpers.date_to_age_in_months(dob)                          # -> '0'
show(f"boy 29 d, 3.0 kg  WAZ (age '{age}' from README helper)", calc.wfa("3.0", age, "M"), -2.7393,
     "<- WHO: underweight (< -2); pygrowup: normal")
dob = datetime.date.today() - datetime.timedelta(days=360)
age = helpers.date_to_age_in_months(dob)                          # -> '11'
show(f"boy 360 d (11.8 mo), 70.5 cm lying  HAZ (age '{age}')", calc.lhfa("70.5", age, "M"), -2.1290,
     "<- WHO: stunted; pygrowup: not stunted (month-11 row)")
# even with the exact decimal age the lookup is floor(month) / floor(week):
show("boy 360 d, 70.5 cm  HAZ (age = 360/30.4375 decimal months)", calc.lhfa("70.5", repr(360 / 30.4375), "M"), -2.1290)
