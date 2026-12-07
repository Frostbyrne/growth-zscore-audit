#!/usr/bin/env python3
"""Direct root-cause counts for @dhis2/expression-parser 1.4.4 (legacy SD-line d2:zScore*).

usage: python3 verification/js-dhis2-expression-parser-legacy/legacy_causes.py cases|survey
Needs verification/js-dhis2-expression-parser-legacy/emul_<ds>.csv from
verification/js-dhis2-expression-parser/quantify.py (WHO LMS with the API's own constraints:
completed-month age row, no 0.7 cm adjustment, WFL table 45-110 cm / WFH 110.5-120 cm, unrounded).
"""
import csv, math, os, sys, collections
H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(H, "..", ".."))
ds = sys.argv[1]
cases = list(csv.DictReader(open(os.path.join(ROOT, "cases", "cases.csv" if ds == "cases" else "survey.csv"))))
ref = {r["id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "reference", "out", "cases_who.csv") if ds == "cases"
                                                else os.path.join(ROOT, "results-survey", "reference.csv")))}
res = {r["id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "results" if ds == "cases" else "results-survey",
                                                            "js-dhis2-expression-parser-legacy.csv")))}
emu = {r["id"]: r for r in csv.DictReader(open(os.path.join(H, f"emul_{ds}.csv")))}


def f(s):
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def cat(z):
    return 0 if z < -3 else 1 if z < -2 else 2 if z <= 2 else 3 if z <= 3 else 4


C = collections.Counter()
inrange = {"waz": [], "haz": [], "whz": []}
clamp = collections.defaultdict(list)
girl112 = []
girl24 = []
for c in cases:
    i = c["id"]
    sex = c["sex"]
    days = f(c["age_days"])
    m = math.floor(days / 30.4375 + 1e-9) if days is not None else None
    h = f(c["lenhei_cm"])
    for ind in ("waz", "haz", "whz"):
        rz, iz, ez = f(ref[i][ind]), f(res[i][ind]), f(emu[i][ind])
        if rz is not None and iz is None:
            C[f"{ind}_na_total"] += 1
            if ind == "whz" and h is not None and 45 <= h <= 120 and abs(h * 2 - round(h * 2)) > 1e-9:
                C["whz_na_not_0.5cm"] += 1
            elif ind == "waz" and sex == "1" and m == 28:
                C["waz_na_boy_28mo"] += 1
            else:
                C[f"{ind}_na_other"] += 1
        if h is not None and 45 <= h <= 120 and ind == "whz":
            C["whz_input_in_45_120"] += 1
            if abs(h * 2 - round(h * 2)) > 1e-9:
                C["whz_input_not_0.5cm"] += 1
        if iz is None or rz is None:
            continue
        if abs(iz) == 3.5:
            clamp[ind].append(rz)
        elif ez is not None and abs(ez) <= 3 and not (ind == "whz" and sex == "2" and h == 112.0):
            inrange[ind].append((abs(iz - ez), iz - ez, i, iz, ez, rz))
        if ind == "whz" and sex == "2" and h == 112.0:
            girl112.append((i, iz, rz))
        if ind == "haz" and sex == "2" and m == 24:
            girl24.append(iz - rz)

print(f"== {ds}")
print(dict(C))
for ind, l in inrange.items():
    if not l:
        continue
    l.sort(reverse=True)
    n = len(l)
    mean_abs = sum(x[0] for x in l) / n
    print(f"{ind}: SD-line/0.1-rounded-table error (|emul z|<=3, n={n}): mean|d|={mean_abs:.3f} "
          f"p95={l[int(0.05 * n)][0]:.3f} max={l[0][0]:.3f} n>0.05={sum(1 for x in l if x[0] > 0.05)} "
          f"n>0.1={sum(1 for x in l if x[0] > 0.1)} worst={l[0][2:]}")
for ind, l in clamp.items():
    beyond5 = sum(1 for z in l if abs(z) > 5)
    print(f"{ind}: returned +-3.5 n={len(l)}; WHO |z| range {min(abs(z) for z in l):.2f}..{max(abs(z) for z in l):.2f};"
          f" WHO |z|>5 (WHO flag: implausible) n={beyond5}; WHO |z|<=3 n={sum(1 for z in l if abs(z) <= 3)}")
if girl112:
    print("girls 112.0 cm WFH: n =", len(girl112), "classification flips =", sum(1 for _, a, b in girl112 if cat(a) != cat(b)),
          "examples:", girl112[:6])
if girl24:
    print(f"girls 24 completed months HFA: n={len(girl24)} mean(impl-WHO)={sum(girl24) / len(girl24):+.3f}")

# Ties: weight/height recorded to 0.1 equals a 0.1-rounded SD line -> library returns the integer SD
# exactly (ZScore.kt L27-31); with WHO's strict cut-offs (z < -2, z < -3) the child is then never
# classified below that line although the exact WHO z is on either side.
for ind in ("waz", "haz", "whz"):
    tie = collections.Counter()
    for c in cases:
        i = c["id"]
        rz, iz = f(ref[i][ind]), f(res[i][ind])
        if rz is None or iz is None or iz not in (-3.0, -2.0, -1.0, 1.0, 2.0, 3.0):
            continue
        tie["n_on_line"] += 1
        if iz in (-3.0, -2.0):
            tie["on_cutoff_-2_-3"] += 1
            if rz < iz:
                tie["WHO_below_cutoff(missed)"] += 1
    print(f"{ind}: integer-SD ties {dict(tie)}")
