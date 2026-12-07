#!/usr/bin/env python3
"""Compare every results/<impl>.csv against the reference output.

usage: compare.py CASES.csv REFERENCE.csv RESULTS_DIR OUT.json [--exclude name,...]

Per implementation x indicator it reports:
  - coverage: ref has value & impl has value / impl blank / impl value where ref is NA
  - |delta| stats over cases where both have values
  - classification disagreements at the clinical cutoffs (category bins)
  - worst examples (inputs + ref + impl) for the report
"""
import csv, json, math, sys, os, collections

IND = ["waz", "haz", "whz", "baz", "hcz", "acz", "tsz", "ssz"]
# Clinical category bins per indicator (WHO / UNICEF conventions).
CUTS = {
    "whz": [-3, -2, 1, 2, 3],   # SAM | MAM | normal | risk of overweight | overweight | obese
    "waz": [-3, -2],            # severely underweight | underweight | normal
    "haz": [-3, -2],            # severely stunted | stunted | normal
    "baz": [-3, -2, 1, 2, 3],
    "hcz": [-2, 2],
    "acz": [-3, -2],
    "tsz": [-2, 2],
    "ssz": [-2, 2],
}
NAMES = {"whz": ["SAM (<-3)", "MAM [-3,-2)", "normal", "risk overweight (>1)", "overweight (>2)", "obese (>3)"]}
# WHO convention: "below -2" means z < -2 ; "above +2" means z > +2.


def category(ind, z):
    """Bin index. Lower cutoffs are strict (<), upper cutoffs strict (>)."""
    k = 0
    for c in CUTS[ind]:
        if c < 0:
            if z >= c:
                k += 1
        else:
            if z > c:
                k += 1
    return k


def load(path):
    rows = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            rows[r["id"]] = r
    return rows


def fnum(s):
    if s is None:
        return None
    s = s.strip()
    if s == "" or s.upper() in ("NA", "NAN", "NONE", "NULL", "INF", "-INF"):
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def main():
    cases_p, ref_p, res_dir, out_p = sys.argv[1:5]
    exclude = set()
    if "--exclude" in sys.argv:
        exclude = set(sys.argv[sys.argv.index("--exclude") + 1].split(","))
    cases = load(cases_p)
    ref = load(ref_p)
    # Acceptable alternative WHO readings (2-dp rounding, anthro-compat, half-day-down ...).
    alts = [load(p) for p in sys.argv[sys.argv.index("--alts") + 1].split(",")] if "--alts" in sys.argv else []
    ref_name = os.path.splitext(os.path.basename(ref_p))[0]
    out = {"reference": ref_name, "n_cases": len(cases), "impls": {}}
    for fn in sorted(os.listdir(res_dir)):
        if not fn.endswith(".csv"):
            continue
        name = fn[:-4]
        if name == ref_name or name in exclude or name.startswith("reference"):
            continue
        res = load(os.path.join(res_dir, fn))
        impl = {"n_rows": len(res), "ind": {}}
        for ind in IND:
            st = collections.Counter()
            deltas = []
            worst = []
            flips = collections.Counter()
            flip_ex = []
            for cid, c in cases.items():
                rz = fnum(ref.get(cid, {}).get(ind))
                iz = fnum(res.get(cid, {}).get(ind)) if cid in res else None
                if rz is None and iz is None:
                    st["both_na"] += 1
                    continue
                if rz is None:
                    st["impl_only"] += 1
                    if len(worst) < 400:
                        worst.append((float("inf"), cid, None, iz))
                    continue
                if iz is None:
                    st["impl_na"] += 1
                    continue
                st["both"] += 1
                d = iz - rz
                deltas.append(abs(d))
                worst.append((abs(d), cid, rz, iz))
                cr, ci = category(ind, rz), category(ind, iz)
                if alts:
                    az = [rz] + [v for v in (fnum(a.get(cid, {}).get(ind)) for a in alts) if v is not None]
                    acc = {category(ind, v) for v in az}
                    # material: wrong category vs every acceptable reading AND > 0.01 z from all of them
                    if ci not in acc and min(abs(iz - v) for v in az) > 0.01:
                        st["flip_vs_both"] += 1  # disagrees with exact AND 2dp-rounded WHO
                        if not c.get("tag", "").startswith("near_"):
                            st["flip_vs_both_untargeted"] += 1
                if cr != ci:
                    st["flip"] += 1
                    key = f"{cr}->{ci}"
                    flips[key] += 1
                    if not c.get("tag", "").startswith("near_"):
                        st["flip_untargeted"] += 1
                    flip_ex.append((abs(d), cid, rz, iz))
            if st["both"] == 0 and st["impl_only"] == 0:
                impl["ind"][ind] = {"supported": False, **st}
                continue
            deltas.sort()
            n = len(deltas)
            q = lambda p: deltas[min(n - 1, int(p * n))] if n else None
            worst.sort(key=lambda t: -t[0])
            flip_ex.sort(key=lambda t: -t[0])

            def ex(t):
                c = cases[t[1]]
                return {"id": t[1], "ref": t[2], "impl": t[3],
                        "case": {k: c[k] for k in c if k != "id"}}
            impl["ind"][ind] = {
                "supported": True,
                **st,
                "max_abs": deltas[-1] if n else None,
                "p50_abs": q(0.5), "p99_abs": q(0.99),
                "n_gt_1e-6": sum(1 for x in deltas if x > 1e-6),
                "n_gt_0.005": sum(1 for x in deltas if x > 0.005),
                "n_gt_0.05": sum(1 for x in deltas if x > 0.05),
                "n_gt_0.5": sum(1 for x in deltas if x > 0.5),
                "flips_by_transition": dict(flips),
                "worst": [ex(t) for t in worst[:15]],
                "flip_examples": [ex(t) for t in flip_ex[:15]],
            }
        out["impls"][name] = impl
    with open(out_p, "w") as f:
        json.dump(out, f, indent=1)
    # console summary
    print(f"reference={ref_name} cases={len(cases)}")
    for name, impl in out["impls"].items():
        parts = []
        for ind in IND:
            s = impl["ind"][ind]
            if not s.get("supported"):
                continue
            parts.append(f"{ind}: max={s['max_abs']:.3g} >0.05={s['n_gt_0.05']} flip={s.get('flip',0)}/{s.get('flip_vs_both',0)} na={s.get('impl_na',0)} extra={s.get('impl_only',0)}"
                         if s['max_abs'] is not None else f"{ind}: extra={s.get('impl_only',0)}")
        print(f"{name:28s} " + " | ".join(parts))


if __name__ == "__main__":
    main()
