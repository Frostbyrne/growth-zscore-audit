#!/usr/bin/env python3
"""Per-root-cause impact for r-childsds / r-agd / r-localgrowth.

usage: reference/.venv/bin/python verification/r-childsds/impact.py IMPL "label|toggles|filter" ...

For each root cause (a set of variant toggles applied on top of WHO, optionally restricted to a
row filter), counts on cases.csv and survey.csv, per indicator:
  n   = rows where WHO and WHO+toggle differ (value > 1e-6 or NA pattern)
  fx  = category flips vs exact WHO
  fb  = flips vs exact AND vs 2-dp-rounded WHO (reference/out/cases_who_r2.csv, results-survey/reference-r2.csv)
  max = max |dz| among rows with both values
plus "lib" = library vs WHO with the same statistics (only on the filter rows).
filter: python expression over row dict r and float age a (None if blank), e.g. "a is not None and 730<a<731".
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import variant_ext as V  # noqa: E402

R2 = {"cases": "reference/out/cases_who_r2.csv", "survey": "results-survey/reference-r2.csv"}


def stats(rows, A, B, R2d, ind, tol):
    n = fx = fb = 0; mx = 0.0; na = 0
    for r in rows:
        i = r["id"]; a, b = A[i][ind], B[i][ind]
        if a is None and b is None:
            continue
        if a is None or b is None:
            n += 1; na += 1; continue
        if abs(a - b) > tol:
            n += 1; mx = max(mx, abs(a - b))
            if V.category(ind, a) != V.category(ind, b):
                fx += 1
                r2 = R2d[i][ind]
                if r2 is not None and V.category(ind, r2) != V.category(ind, b):
                    fb += 1
    return n, na, fx, fb, mx


def main():
    impl = sys.argv[1]
    specs = sys.argv[2:]
    for ds in ("cases", "survey"):
        cases_p, ref_p, res_dir = (os.path.join(V.REPO, p) for p in V.DATA[ds])
        rows = V.load_rows(cases_p)
        who = V.run(rows, V.DEFAULT)
        r2 = V.impl_as_dict(V.load_res(os.path.join(V.REPO, R2[ds])), rows)
        lib = V.impl_as_dict(V.load_res(os.path.join(res_dir, impl + ".csv")), rows)
        print(f"===== {impl} {ds}")
        for spec in specs:
            label, tog, flt = (spec.split("|") + ["", ""])[:3]
            sub = rows
            if flt:
                sub = [r for r in rows if eval(flt, {}, {"r": r, "a": V.fnum(r.get("age_days"))})]
            cfg = V.parse_cfg(tog.split()) if tog.strip() else dict(V.DEFAULT)
            var = V.run(sub, cfg)
            print(f"  [{label}] toggles='{tog}' filter='{flt}' rows={len(sub)}")
            for ind in V.IND:
                t = stats(sub, who, var, r2, ind, 1e-6)
                l = stats(sub, who, lib, r2, ind, float(os.environ.get("LIBTOL", "1e-6")))
                if t[0] or (flt and l[0]):
                    print(f"     {ind}: toggle n={t[0]} (NA {t[1]}) flipX={t[2]} flipBoth={t[3]} max={t[4]:.4g}"
                          f"   | lib-vs-WHO on these rows n={l[0]} (NA {l[1]}) flipX={l[2]} flipBoth={l[3]} max={l[4]:.4g}")


if __name__ == "__main__":
    main()
