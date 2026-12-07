#!/usr/bin/env python3
"""Attribute library-vs-WHO disagreements to named root causes and count flips.

usage: attrib.py IMPL DATASET SPEC.py
  SPEC.py defines CAUSES = [(name, toggles_dict_or_None, row_predicate_or_None, indicators_or_None), ...]
  A cell (row, indicator) where the library differs from WHO (|d| > TOL or NA pattern) is
  attributed to a cause if
    - toggles: WHO+toggles differs from WHO at that cell (variant.py engine), and/or
    - predicate(row) is true (for behaviours the engine does not model).
  Cells can be attributed to more than one cause; 'unattributed' lists the rest.
  Flip counts use the LIBRARY value: flip_exact = category(lib) != category(exact WHO);
  flip_both = also != category(2-dp WHO).
TOL defaults to 1e-6; SPEC may set TOL (e.g. 0.0051 for libraries that round to 2 dp).
"""
import os, sys, collections, runpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import variant as V

REF2 = {"cases": "reference/out/cases_who_r2.csv", "survey": "results-survey/reference-r2.csv"}


def main():
    impl, ds, spec_p = sys.argv[1:4]
    spec = runpy.run_path(spec_p)
    causes = spec["CAUSES"]
    tol = spec.get("TOL", 1e-6)
    cases_p, ref_p, res_dir = (os.path.join(V.REPO, p) for p in V.DATA[ds])
    rows = V.load_rows(cases_p)
    ref = V.impl_as_dict(V.load_res(ref_p), rows)
    ref2 = V.impl_as_dict(V.load_res(os.path.join(V.REPO, REF2[ds])), rows)
    lib = V.impl_as_dict(V.load_res(os.path.join(res_dir, impl + ".csv")), rows)
    who = V.run(rows, V.DEFAULT)
    variants = {}
    for name, tg, pred, inds in causes:
        if tg:
            cfg = dict(V.DEFAULT); cfg.update(tg)
            variants[name] = V.run(rows, cfg)
    stats = collections.defaultdict(collections.Counter)
    unattr = collections.Counter(); unex = collections.defaultdict(list)
    for r in rows:
        i = r["id"]
        for ind in V.IND:
            a, b = ref[i][ind], lib[i][ind]
            if a is None and b is None:
                continue
            if a is not None and b is not None and abs(a - b) <= tol:
                continue
            kind = "na_lib" if b is None else ("extra" if a is None else "val")
            fe = fb = False
            if a is not None and b is not None:
                c = V.category(ind, b)
                fe = c != V.category(ind, a)
                r2 = ref2[i][ind]
                fb = fe and r2 is not None and c != V.category(ind, r2)
            hit = False
            for name, tg, pred, inds in causes:
                if inds and ind not in inds:
                    continue
                ok = True
                if tg:
                    w, v = who[i][ind], variants[name][i][ind]
                    ok = not ((w is None and v is None) or (w is not None and v is not None and abs(w - v) <= 1e-9))
                if pred is not None:
                    ok = ok and pred(r) if tg else pred(r)
                if ok:
                    hit = True
                    s = stats[(name, ind)]
                    s[kind] += 1; s["flip_exact"] += fe; s["flip_both"] += fb
                    if a is not None and b is not None:
                        s["max"] = max(s["max"], abs(a - b))
            if not hit:
                unattr[(ind, kind)] += 1
                if len(unex[ind]) < 4:
                    unex[ind].append((i, r.get("tag", "")[:30], a, b))
    print(f"## {impl} {ds} tol={tol}")
    for name, tg, pred, inds in causes:
        print(f"[{name}]")
        for ind in V.IND:
            s = stats.get((name, ind))
            if s:
                print(f"   {ind}: " + " ".join(f"{k}={round(v, 4) if k == 'max' else v}" for k, v in s.items() if v))
    print("[unattributed]", dict(unattr))
    for ind, ex in unex.items():
        print("   ", ind, ex)


if __name__ == "__main__":
    main()
