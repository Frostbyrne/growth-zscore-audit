"""cgmzscore 3.3.1 — z_score_wfl / z_score_wfh both route a child aged exactly 731 days to the
weight-for-LENGTH table (`D(age_in_days) <= 731`). WHO: day 731 is the first day of the height-based
standards (TR1 p.xviii and §6.1: "the length-based interval ends at 730 days and the height-based interval
starts at 731 days"; Anthro manual §3.2.3: WFL "up to 730 days", WFH "731 days or more").
Run: adapters/py-cgmzscore/.venv/bin/python verification/py-cgmzscore/repro_1.py   (pip install cgmzscore==3.3.1)
"""
from importlib.metadata import version
from cgmzscore.src.main import z_score_wfh, z_score_with_class
assert version("cgmzscore") == "3.3.1"
print("girl 731 d, 8.9 kg, 82.0 cm: z_score_wfh =", z_score_wfh(weight="8.9", age_in_days="731", sex="F", height="82.0"))
print(z_score_with_class(weight="8.9", muac="13.0", age_in_days="731", sex="F", height="82.0"))
print("WHO (reference): WHZ -2.11 (MAM)")
# Output: -1.93, class_wfh "Healthy"  -> a moderately wasted child is classified healthy.
