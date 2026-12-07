#!/usr/bin/env python3
"""Root-cause attribution for the DHIS2 expression-parser d2:zScore* adapters.

usage: reference/.venv/bin/python verification/js-dhis2-expression-parser/quantify.py IMPL DATASET
  IMPL    = js-dhis2-expression-parser | js-dhis2-expression-parser-legacy
  DATASET = cases | survey
Writes verification/<IMPL>/quantify_<DATASET>.json and prints a summary.

Method: every disagreement between the library output and WHO (reference/who2006.py, WHO mode) is
compared against counterfactual WHO computations, each of which changes exactly ONE input the way the
library's API forces it to:
  month   age -> completed months (floor(days/30.4375)) * 30.4375 days     (WFA/HFA monthly rows)
  noadj   measure ignored (no +-0.7 cm length/height standardisation)       (HFA)
  oedema  oedema ignored                                                   (WFA, WFH)
  wfh87   WFH computed with no age and no measure (WHO's own age-unknown rule:
          WFL if < 87 cm else WFH, no 0.7 cm adjustment)                   (v1.7.0 WFH)
  wfl110  WFL table for 45-110 cm, WFH table only for > 110 cm, no adjustment (v1.4.4 WFH)
  emul    all of the above combined, then rounded to 2 dp (v1.7.0) -> residual = library-internal error
A library flip (category differs from exact WHO) is attributed to a cause when the single-cause
counterfactual produces the same category as the library; otherwise to 2-dp rounding when the
2-dp-rounded WHO value has the library's category (not a defect: WHO software rounds too); otherwise
to the combination of causes ("combined") or, failing that, to the library's own arithmetic/tables.
"""
import csv, json, math, os, sys, collections
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "verification", "common"))
from who import who  # noqa: E402

CUTS = {"whz": [-3, -2, 1, 2, 3], "waz": [-3, -2], "haz": [-3, -2]}
DPM = 30.4375


def cat(ind, z):
    k = 0
    for c in CUTS[ind]:
        if (c < 0 and z >= c) or (c > 0 and z > c):
            k += 1
    return k


def f(s):
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def months(days):
    return math.floor(float(days) / DPM + 1e-9)


def variants(row, legacy):
    sex, age, w, lh, me, oe = (row[k] for k in ("sex", "age_days", "weight_kg", "lenhei_cm", "measure", "oedema"))
    out = {}
    if sex not in ("1", "2"):
        return row["id"], out
    if age != "":
        am = repr(months(age) * DPM)
        out["month"] = who(sex, am, w, lh, me, oe)[0]
    out["noadj"] = who(sex, age, w, lh, "", oe)[0]
    out["oedema"] = who(sex, age, w, lh, me, "n")[0]
    out["wfh87"] = who(sex, "", w, lh, "", "n")[0]
    if lh != "" and f(lh) is not None:
        out["wfl110"] = who(sex, "", w, lh, "l" if f(lh) <= 110 else "h", "n")[0]
    am = repr(months(age) * DPM) if age != "" else ""
    e = who(sex, am, w, lh, "", "n")[0]
    e["whz"] = (out["wfl110"] if legacy else out["wfh87"]).get("whz") if "wfl110" in out else None
    out["emul"] = e
    return row["id"], out


def main():
    impl, ds = sys.argv[1], sys.argv[2]
    legacy = impl.endswith("legacy")
    cases_p = os.path.join(ROOT, "cases", "cases.csv" if ds == "cases" else "survey.csv")
    ref_p = os.path.join(ROOT, "reference", "out", "cases_who.csv") if ds == "cases" else os.path.join(ROOT, "results-survey", "reference.csv")
    res_p = os.path.join(ROOT, "results" if ds == "cases" else "results-survey", impl + ".csv")
    cases = list(csv.DictReader(open(cases_p)))
    ref = {r["id"]: r for r in csv.DictReader(open(ref_p))}
    res = {r["id"]: r for r in csv.DictReader(open(res_p))}
    with Pool(8) as p:
        cf = dict(p.starmap(variants, [(r, legacy) for r in cases], chunksize=200))
    with open(os.path.join(ROOT, "verification", impl, f"emul_{ds}.csv"), "w") as g:
        g.write("id,waz,haz,whz\n")
        for c in cases:
            e = cf.get(c["id"], {}).get("emul") or {}
            g.write(c["id"] + "," + ",".join("" if e.get(k) is None else repr(e[k]) for k in ("waz", "haz", "whz")) + "\n")
    S = {}
    causes_by_ind = {"waz": ["month", "oedema"], "haz": ["month", "noadj"],
                     "whz": ["wfl110" if legacy else "wfh87", "oedema"]}
    for ind in ("waz", "haz", "whz"):
        st = collections.Counter()
        attr = collections.Counter()
        cause_flip = collections.Counter()
        cause_maxd = collections.defaultdict(float)
        resid = []
        ex = collections.defaultdict(list)
        for c in cases:
            i = c["id"]
            rz, iz = f(ref[i][ind]), f(res.get(i, {}).get(ind))
            v = cf.get(i, {})
            for k in causes_by_ind[ind]:
                cz = f(v.get(k, {}).get(ind)) if v.get(k) else None
                if rz is not None and cz is not None:
                    cause_maxd[k] = max(cause_maxd[k], abs(cz - rz))
                    if cat(ind, cz) != cat(ind, rz):
                        cause_flip[k] += 1
            if rz is None and iz is None:
                continue
            if rz is None:
                st["impl_only"] += 1
                continue
            if iz is None:
                st["impl_na"] += 1
                continue
            st["both"] += 1
            if abs(iz - rz) > 0.05:
                st["gt0.05"] += 1
            ez = f(v.get("emul", {}).get(ind)) if v.get("emul") else None
            if ez is not None:
                resid.append((abs(iz - ez), i, iz, ez, rz))
            if cat(ind, iz) != cat(ind, rz):
                st["flip"] += 1
                hit = [k for k in causes_by_ind[ind]
                       if v.get(k) and f(v[k].get(ind)) is not None and cat(ind, f(v[k][ind])) == cat(ind, iz)]
                if not hit and cat(ind, round(rz, 2)) == cat(ind, iz):
                    hit = ["rounding_2dp"]   # WHO software (anthro, igrowup) rounds to 2 dp too
                if ez is not None and not hit and cat(ind, ez) == cat(ind, iz):
                    hit = ["combined"]
                if not hit:
                    hit = ["library_internal"]
                for k in hit:
                    attr[k] += 1
                    if len(ex[k]) < 3:
                        ex[k].append({"id": i, "who": rz, "impl": iz, "cf": f(v.get(k, {}).get(ind)) if k in v else ez,
                                      "tag": c.get("tag", "")})
        resid.sort(reverse=True)
        S[ind] = {"counts": dict(st), "flips_attributed": dict(attr),
                  "cause_counterfactual_flips": dict(cause_flip),
                  "cause_counterfactual_max_abs_dz": dict(cause_maxd),
                  "residual_vs_emulation": {"n": len(resid),
                                            "n_gt_0.011": sum(1 for r in resid if r[0] > 0.011),
                                            "n_gt_0.05": sum(1 for r in resid if r[0] > 0.05),
                                            "max": resid[0][0] if resid else None,
                                            "worst": [dict(zip(("absdiff", "id", "impl", "emul", "who"), r)) for r in resid[:8]]},
                  "examples": ex}
    out = os.path.join(ROOT, "verification", impl, f"quantify_{ds}.json")
    json.dump(S, open(out, "w"), indent=1, default=str)
    for ind, s in S.items():
        print(ind, s["counts"], "flips_attr", s["flips_attributed"], "cf_flips", s["cause_counterfactual_flips"],
              "cf_max", {k: round(x, 3) for k, x in s["cause_counterfactual_max_abs_dz"].items()},
              "resid", {k: v for k, v in s["residual_vs_emulation"].items() if k != "worst"})


if __name__ == "__main__":
    main()
