#!/usr/bin/env python3
"""Library output vs WHO reference: rows differing (|dz| > tol or NA pattern), flips vs exact WHO,
flips vs exact AND 2-dp WHO.  usage: libtotal.py <impl> <tol>   (tol 0.0051 for 2-dp libraries)"""
import csv, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import variant as V
impl, tol = sys.argv[1], float(sys.argv[2])
F = {"cases": ("cases/cases.csv", "reference/out/cases_who.csv", "reference/out/cases_who_r2.csv", "results"),
     "survey": ("cases/survey.csv", "results-survey/reference.csv", "results-survey/reference-r2.csv", "results-survey")}
print("| indicator | cases: differing / impl NA where WHO value / impl value where WHO NA / flips vs exact / flips vs both | survey: same |")
print("|---|---|---|")
out = {}
for ds, (c, r, r2, d) in F.items():
    rows = V.load_rows(c); E = V.impl_as_dict(V.load_res(r), rows); E2 = V.impl_as_dict(V.load_res(r2), rows)
    L = V.impl_as_dict(V.load_res(os.path.join(d, impl + ".csv")), rows)
    for ind in V.IND:
        n = na = ex = f = fb = 0
        for row in rows:
            e, l, e2 = E[row["id"]][ind], L[row["id"]][ind], E2[row["id"]][ind]
            if e is None and l is None: continue
            if e is None: ex += 1; n += 1; continue
            if l is None: na += 1; n += 1; continue
            if abs(e - l) > tol: n += 1
            if V.category(ind, e) != V.category(ind, l):
                f += 1
                if e2 is not None and V.category(ind, e2) != V.category(ind, l): fb += 1
        out[(ds, ind)] = f"{n} / {na} / {ex} / {f} / {fb}"
for ind in V.IND:
    print(f"| {ind} | {out[('cases', ind)]} | {out[('survey', ind)]} |")
