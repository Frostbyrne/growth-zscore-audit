#!/usr/bin/env python3
"""Population impact on real survey data.

usage: prevalence.py cases/survey.csv results-survey/reference.csv results-survey/ OUT.json

For each implementation: prevalence of GAM (WHZ<-2 or oedema), SAM (WHZ<-3 or oedema),
stunting (HAZ<-2), underweight (WAZ<-2), overweight (WHZ>2), using the WHO flag exclusions
computed from EACH implementation's own z-scores (|WHZ|>5, HAZ outside [-6,6],
WAZ outside [-6,5]) — i.e. what an analyst using that library would report.
Also counts children whose individual classification differs from the reference
(the number of children who would be admitted/not admitted differently).
"""
import csv, json, os, sys

def f(s):
    try:
        v = float(s)
        return v if v == v and abs(v) != float("inf") else None
    except (TypeError, ValueError):
        return None

def load(p):
    return {r["id"]: r for r in csv.DictReader(open(p, newline=""))}

def classify(case, z, has_whz=True):
    oed = case["oedema"] == "y" and has_whz
    whz, haz, waz = f(z.get("whz")), f(z.get("haz")), f(z.get("waz"))
    out = {}
    if oed:
        out["sam"] = out["gam"] = True
        out["ow"] = False
    elif whz is not None and abs(whz) <= 5:
        out["gam"] = whz < -2
        out["sam"] = whz < -3
        out["ow"] = whz > 2
    if haz is not None and -6 <= haz <= 6:
        out["stunt"] = haz < -2
        out["sev_stunt"] = haz < -3
    if waz is not None and -6 <= waz <= 5:
        out["uw"] = waz < -2
    return out

def main():
    cases_p, ref_p, d, out_p = sys.argv[1:5]
    cases = load(cases_p)
    ref = load(ref_p)
    refname = os.path.basename(ref_p)[:-4]
    refc = {i: classify(c, ref.get(i, {})) for i, c in cases.items()}
    res = {}
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".csv"):
            continue
        name = fn[:-4]
        z = load(os.path.join(d, fn))
        r = {"prev": {}, "n": {}, "diff_children": {}, "missing_vs_ref": {}}
        has_whz = any(f(r.get("whz")) is not None for r in z.values())
        cls = {i: classify(c, z.get(i, {}), has_whz) for i, c in cases.items()}
        for k in ["gam", "sam", "ow", "stunt", "sev_stunt", "uw"]:
            vals = [v[k] for v in cls.values() if k in v]
            r["n"][k] = len(vals)
            nref = sum(1 for v in refc.values() if k in v)
            r["coverage"] = r.get("coverage", {}); r["coverage"][k] = len(vals) / nref if nref else None
            # Only report prevalence when the implementation scores >=90% of the children the reference scores.
            r["prev"][k] = (100.0 * sum(vals) / len(vals)) if vals and nref and len(vals) >= 0.9 * nref else None
            r["diff_children"][k] = sum(1 for i in cases if k in cls[i] and k in refc[i] and cls[i][k] != refc[i][k])
            r["missing_vs_ref"][k] = sum(1 for i in cases if (k in cls[i]) != (k in refc[i]))
        res[name] = r
    json.dump({"reference": refname, "n_children": len(cases), "impls": res}, open(out_p, "w"), indent=1)
    print(f"{'impl':30s} " + " ".join(f"{k:>14s}" for k in ["gam", "sam", "stunt", "uw", "ow"]))
    for name, r in res.items():
        print(f"{name:30s} " + " ".join(
            (f"{r['prev'][k]:6.2f}%/{r['diff_children'][k]:<3d}{'+' + str(r['missing_vs_ref'][k]) if r['missing_vs_ref'][k] else ''}" if r['prev'][k] is not None else f"{'-':>14s}").rjust(14)
            for k in ["gam", "sam", "stunt", "uw", "ow"]))

if __name__ == "__main__":
    main()
