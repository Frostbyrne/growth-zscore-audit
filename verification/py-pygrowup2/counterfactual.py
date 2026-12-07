"""Counterfactual runs of pygrowup2 1.0.0 on survey.csv to attribute the disagreement to root causes.
Run with adapters/py-pygrowup2/.venv/bin/python. Writes /tmp/pg2_<variant>.csv (id,waz,haz,whz).
  default : as the adapter / README (lhfa(h) with library default recumbent=False; age_in_days raw -> int())
  rec     : lhfa(h, recumbent=(age<731))  [WHO convention: unknown position = position appropriate for age]
  rec_rnd : rec + age rounded half-up to whole day before passing (WHO/anthro day rounding)
In all variants WFL vs WFH is chosen by the caller (the library has no rule) on the age rounded half-up (WHO rule),
as in the adapter.
"""
import csv, sys, math
from decimal import Decimal, ROUND_HALF_UP
from pygrowup import Observation
rows = list(csv.DictReader(open(sys.argv[1])))
def run(variant):
    out = []
    for r in rows:
        sex = {"1": Observation.MALE, "2": Observation.FEMALE}[r["sex"]]
        a = Decimal(r["age_days"])
        age = a.to_integral_value(ROUND_HALF_UP) if variant == "rec_rnd" else a
        res = {"id": r["id"], "waz": "", "haz": "", "whz": ""}
        try:
            o = Observation(sex=sex, age_in_days=float(age))
        except Exception:
            out.append(res); continue
        w, h = (Decimal(r[c]) if r[c].strip() else None for c in ("weight_kg", "lenhei_cm"))
        for k, f in (("waz", lambda: o.wfa(w)),
                     ("haz", lambda: o.lhfa(h) if variant == "default" else o.lhfa(h, recumbent=(o.t < 731))),
                     ("whz", lambda: (o.wfl if a.to_integral_value(ROUND_HALF_UP) < 731 else o.wfh)(w, h))):
            try: res[k] = str(f())
            except Exception: pass
        out.append(res)
    with open(f"/tmp/pg2_{variant}.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, ["id", "waz", "haz", "whz"]); wr.writeheader(); wr.writerows(out)
for v in sys.argv[2:] or ["default", "rec", "rec_rnd"]:
    run(v); print("wrote", v, file=sys.stderr)
