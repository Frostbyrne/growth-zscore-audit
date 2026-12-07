import math
def blank(r, k): return (r.get(k) or "").strip() == ""
def age(r):
    try: return float(r["age_days"])
    except ValueError: return None
SUP = ["waz", "haz", "whz", "baz", "hcz"]
CAUSES = [
 ("RC1a NA age -> z at age 0", None, lambda r: blank(r, "age_days"), ["waz", "haz", "baz", "hcz"]),
 ("RC1b NA length/height -> WFL z at 45 cm", None, lambda r: blank(r, "lenhei_cm"), ["whz"]),
 ("RC2 step lookup in age (floor)", {"age_round": "floor"}, None, SUP),
 ("RC3 step lookup in length/height", {"wl_interp": "floor"}, None, None),
 ("RC4 no restricted application", {"restrict": "none"}, None, SUP),
 ("RC5 no oedema handling", {"oedema": "0"}, None, None),
 ("RC6 1856<age<1856.5 haz/hcz NA", None, lambda r: age(r) is not None and 1856 < age(r) < 1856.5, ["haz", "hcz"]),
 ("ART age>1856 (WHO 2007 splice)", None, lambda r: age(r) is not None and math.floor(age(r) + 0.5) > 1856, None),
 ("EDGE measurement<=0", None, lambda r: r.get("tag", "").startswith("missing"), SUP),
]

CAUSES.append(("RC2 subset: age exactly 730.5 d", {"age_round": "floor"}, lambda r: r["age_days"].strip() in ("730.5", "730.5000"), SUP))
CAUSES.append(("UNSUPPORTED acz/tsz/ssz", None, lambda r: True, ["acz", "tsz", "ssz"]))
