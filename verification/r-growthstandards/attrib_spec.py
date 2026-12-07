import math
def sw(r): return age(r) is not None and 730 < age(r) < 731
def age(r):
    try: return float(r["age_days"])
    except ValueError: return None
CAUSES = [
 ("G1 +-0.7 cm / table day test on unrounded age, inconsistent thresholds (730<age<731)", None, lambda r: age(r) is not None and 730 < age(r) < 731, ["haz", "baz", "whz"]),
 ("G2a linear interpolation of LMS between days (ages not in 730-731)", {"age_round": "interp"}, lambda r: not sw(r), None),
 ("G2b interpolation across the 730/731 length->height step (730<age<731)", {"age_round": "interp"}, sw, None),
 ("G3 no restricted application for MUAC/TSF/SSF", {"restrict": "wfa,wfl,wfh,bmi"}, None, None),
 ("G4 no oedema handling", {"oedema": "0"}, None, None),
 ("ART age>1856 (WHO 2007 splice / age-free WFH)", None, lambda r: age(r) is not None and math.floor(age(r) + 0.5) > 1856, None),
 ("EDGE measurement<=0", None, lambda r: r.get("tag", "").startswith("missing"), None),
]
