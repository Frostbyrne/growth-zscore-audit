"""cgmzscore 3.3.1 — minor issues (LOW):
 (a) outside the WHO ranges it silently falls back to the other table: length > 110 cm (age <= 731 d)
     is scored on the WFH table, height < 65 cm (age > 731 d) on the WFL table; WHO returns no z-score
     (WFL defined 45-110 cm, WFH 65-120 cm; TR1 p.xviii, Anthro manual §1.1).
 (b) the bundled LMS tables carry S to 4 decimals (WHO: 5), e.g. WFA boys day 1 S=0.1469 vs 0.14693,
     giving up to ~0.01 z extra error on top of the 2-dp rounding.
 (c) age_in_days must be an integer string: "365.25" or even "365.0" raise TypeError.
Run: adapters/py-cgmzscore/.venv/bin/python verification/py-cgmzscore/repro_2.py
"""
from importlib.metadata import version
from cgmzscore.src.main import z_score_wfh, z_score_wfl, z_score_wfa
assert version("cgmzscore") == "3.3.1"
print("(a) boy 1100 d, 7.0 kg, 64.5 cm :", z_score_wfh(weight="7.0", age_in_days="1100", sex="M", height="64.5"), " WHO: NA (height < 65 cm)")
print("    boy 600 d, 12.0 kg, 110.6 cm:", z_score_wfl(weight="12.0", age_in_days="600", sex="M", height="110.6"), " WHO: NA (length > 110 cm)")
for a in ("365.25", "365.0"):
    try:
        z_score_wfa(weight="9.6", age_in_days=a, sex="M")
    except Exception as e:
        print(f"(c) age_in_days={a!r}:", type(e).__name__, e)
