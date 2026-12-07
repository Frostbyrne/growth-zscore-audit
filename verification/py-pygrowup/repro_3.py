"""pygrowup 0.8.2 -- root cause PG3: weight-for-length/height uses the LMS row at the length
rounded to the nearest 0.5 cm (bundled 0.5-cm tables), no interpolation. WHO publishes the
WFL/WFH LMS at 0.1 cm and WHO software interpolates between rows.

Run:  adapters/py-pygrowup/.venv/bin/python verification/py-pygrowup/repro_3.py
Source: https://github.com/ewheeler/pygrowup/blob/862f1ed99a7b8bb6eb2ed51e9a04669381596243/pygrowup/pygrowup.py#L43-L58 (rounded_height) and #L63-L80
"""
from _common import show
from pygrowup import Calculator

calc = Calculator()
show("boy 500 d, 70.2 cm lying, 7.2 kg  WFL (looked up at 70.0)", calc.wfl("7.2", "16", "M", "70.2"), -2.0280,
     "<- WHO: MAM; pygrowup: normal")
