import math
def age(r):
    try: return float(r["age_days"])
    except ValueError: return None
def sw(r): return age(r) is not None and 730 < age(r) < 731
CAUSES = [
 ("I1 linear interpolation of LMS between days (ages not in 730-731)", {"age_round": "interp"}, lambda r: not sw(r), None),
 ("I2 interpolation across the 730/731 length->height step (730<age<731)", {"age_round": "interp"}, sw, None),
 ("I3 no oedema handling", {"oedema": "0"}, None, None),
 ("ART whz for age>1856 (age-free WFL/WFH call)", None, lambda r: age(r) is not None and math.floor(age(r) + 0.5) > 1856, ["whz"]),
 ("EDGE measurement<=0 accepted", None, lambda r: r.get("tag", "").startswith("missing"), None),
]
