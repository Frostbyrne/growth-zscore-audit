#!/usr/bin/env python3
"""Quantify root causes as (base config -> base config + one change) on cases.csv and survey.csv.

usage: reference/.venv/bin/python verification/r-zscorer/quantify.py <variant-module.py> <spec.txt>
spec lines:  name | base toggles (or WHO) | alt toggles
Per root cause and indicator: rows whose value/NA status changes (|dz| > 1e-6), category flips
vs the base, and -- when base is WHO -- flips that disagree with BOTH exact WHO and 2-dp WHO.
"""
import importlib.util, os, sys, csv

mod, spec = sys.argv[1], sys.argv[2]
s = importlib.util.spec_from_file_location("V", mod); V = importlib.util.module_from_spec(s); s.loader.exec_module(V)
R2 = {"cases": "reference/out/cases_who_r2.csv", "survey": "results-survey/reference-r2.csv"}


def cfg_of(txt):
    return dict(V.DEFAULT) if txt.strip() in ("", "WHO") else V.parse_cfg(txt.split())


lines = [l for l in open(spec) if l.strip() and not l.startswith("#")]
data = {}
for ds in ("cases", "survey"):
    rows = V.load_rows(os.path.join(V.REPO, V.DATA[ds][0]))
    r2 = V.impl_as_dict(V.load_res(os.path.join(V.REPO, R2[ds])), rows)
    data[ds] = (rows, r2)
cache = {}


def run(ds, txt):
    k = (ds, txt.strip())
    if k not in cache:
        cache[k] = V.run(data[ds][0], cfg_of(txt))
    return cache[k]


print("| root cause | indicator | cases: rows / flips / flips vs both | survey: rows / flips / flips vs both |")
print("|---|---|---|---|")
for l in lines:
    name, base, alt = (x.strip() for x in l.split("|"))
    res = {}
    for ds in ("cases", "survey"):
        rows, r2 = data[ds]
        B, A = run(ds, base), run(ds, alt)
        for ind in V.IND:
            n = f = fb = 0
            for r in rows:
                b, a = B[r["id"]][ind], A[r["id"]][ind]
                if b is None and a is None:
                    continue
                if (b is None) != (a is None) or abs(a - b) > 1e-6:
                    n += 1
                    if a is not None and b is not None and V.category(ind, a) != V.category(ind, b):
                        f += 1
                        z2 = r2[r["id"]][ind]
                        if base.strip() == "WHO" and z2 is not None and V.category(ind, a) != V.category(ind, z2):
                            fb += 1
            res[(ds, ind)] = (n, f, fb if base.strip() == "WHO" else "n/a")
    for ind in V.IND:
        c, s_ = res[("cases", ind)], res[("survey", ind)]
        if c[0] or s_[0]:
            print(f"| {name} | {ind} | {c[0]} / {c[1]} / {c[2]} | {s_[0]} / {s_[1]} / {s_[2]} |")
    sys.stdout.flush()
