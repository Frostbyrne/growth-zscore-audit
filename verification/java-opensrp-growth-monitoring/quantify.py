#!/usr/bin/env python3
"""Root-cause attribution for opensrp-client-growth-monitoring (commit 7f97c0a).

A float re-implementation of the library (model) is first validated against the Java adapter
output (results/ and results-survey/), then each root cause is switched off on its own
("fixed") and we count the classification flips vs WHO (reference, exact) that disappear.

usage: python3 verification/java-opensrp-growth-monitoring/quantify.py   (run from repo root)
"""
import csv, math, os, struct, sys, collections

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
from compare import category  # same bins as analysis/compare.py

ASSETS = os.path.join(ROOT, "adapters/java-opensrp-growth-monitoring/vendor/assets")
TAB = os.path.join(ROOT, "reference/tables")


def f32(x):
    return struct.unpack("f", struct.pack("f", x))[0]


def jround(x):  # java Math.round
    return math.floor(x + 0.5)


def monthly(fn):
    t = {}
    with open(os.path.join(ASSETS, fn)) as f:
        next(f)
        for line in f:
            v = line.strip().split("\t")
            if len(v) < 4:
                continue
            t[int(v[0])] = tuple(float(x) for x in v[1:4])  # last row wins (UNIQUE ... ON CONFLICT REPLACE)
    return t


LIB = {("wfa", 1): monthly("weight_z_scores_male.csv"), ("wfa", 2): monthly("weight_z_scores_female.csv"),
       ("hfa", 1): monthly("height_z_scores_male.csv"), ("hfa", 2): monthly("height_z_scores_female.csv")}
LIBWFH = {}
with open(os.path.join(ASSETS, "weight_for_height.csv")) as f:
    next(f)
    for line in f:
        v = line.strip().split("\t")
        LIBWFH[(int(v[0]), float(v[1]))] = tuple(float(x) for x in v[2:5])


def who_tab(ind):
    t = {}
    with open(os.path.join(TAB, ind + ".csv")) as f:
        r = csv.DictReader(f)
        for row in r:
            k = int(row["age"]) if "age" in row else round(float(row["height" if "height" in row else "length"]) * 10)
            t[(int(row["sex"]), k)] = (float(row["l"]), float(row["m"]), float(row["s"]))
    return t


WHO = {k: who_tab(k) for k in ("wfa", "lhfa", "wfl", "wfh")}


def lmsz(y, L, M, S, restricted=False):
    z = (math.log(y / M) / S) if L == 0 else ((y / M) ** L - 1) / (L * S)
    if restricted and abs(z) > 3:
        sd = lambda k: M * (1 + k * L * S) ** (1 / L)
        if z > 3:
            return 3 + (y - sd(3)) / (sd(3) - sd(2))
        return -3 + (y - sd(-3)) / (sd(-2) - sd(-3))
    return z


def interp(t, sex, x):
    x10 = x * 10
    lo = math.floor(x10 + 1e-9)
    fr = x10 - lo
    a = t.get((sex, lo))
    if a is None:
        return None
    if fr < 1e-9:
        return a
    b = t.get((sex, lo + 1))
    if b is None:
        return None
    return tuple(a[i] + fr * (b[i] - a[i]) for i in range(3))


def num(s):
    try:
        return float(s) if s not in ("", None) else None
    except ValueError:
        return None


def model(c, fix=frozenset(), double_api=False):
    """Return dict waz/haz/whz (float or None). fix: subset of
    age      - WHO daily rows at the WHO-rounded day instead of nearest monthly row (where lib finds a row)
    zero     - 'not found' returns NA instead of 0.0
    restrict - WHO restricted application beyond +-3 SD (WFA, WFH)
    adj      - +-0.7 cm length/height standardisation by age and measure (HAZ, WHZ)
    lookup   - WFH: interpolate L,M,S at any height (instead of exact key match)
    table    - WFH: WFL (45-110) for < 731 d, WFH (65-120) for >= 731 d, NA if age > 1856 d
    """
    out = {"waz": None, "haz": None, "whz": None}
    sex = {"1": 1, "2": 2}.get(c["sex"])
    if sex is None:
        return out
    a, w, h = num(c["age_days"]), num(c["weight_kg"]), num(c["lenhei_cm"])
    cast = (lambda x: x) if double_api else f32
    meas = c.get("measure", "")
    wday = jround(a) if a is not None else None  # WHO rounding (half up)
    if a is not None:
        d = math.floor(round(a * 86400000) / 86400000)
        m = jround(d * 86400000 / 2629746000)
        for ind, y, who, restr in (("wfa", w, "wfa", True), ("hfa", h, "lhfa", False)):
            if y is None:
                continue
            y = cast(y)
            if ind == "hfa" and "adj" in fix and wday is not None:
                if wday < 731 and meas == "h":
                    y += 0.7
                elif wday >= 731 and meas == "l":
                    y -= 0.7
            row = LIB[(ind, sex)].get(m)
            key = "waz" if ind == "wfa" else "haz"
            if row is None:
                out[key] = None if "zero" in fix else 0.0
                continue
            if "age" in fix:
                row = WHO[who].get((sex, wday))
                if row is None:
                    out[key] = None
                    continue
            if y <= 0:
                out[key] = float("nan")
                continue
            out[key] = lmsz(y, *row, restricted=("restrict" in fix and restr))
    if w is not None and h is not None:
        W, H = cast(w), cast(h)
        if "adj" in fix and wday is not None:
            if wday < 731 and meas == "h":
                H += 0.7
            elif wday >= 731 and meas == "l":
                H -= 0.7
        if "table" in fix and wday is not None:
            if wday > 1856:
                return out
            tab, lo, hi = (WHO["wfl"], 45, 110) if wday < 731 else (WHO["wfh"], 65, 120)
            row = interp(tab, sex, H) if lo - 1e-9 <= H <= hi + 1e-9 else None
        elif "lookup" in fix or "table" in fix:
            row = interp(WHO["wfh"], sex, H) if 65 - 1e-9 <= H <= 120 + 1e-9 else None
        else:
            if H == 0.0:
                row = LIBWFH[(sex, 65.0)]
            else:
                row = LIBWFH.get((sex, float(repr(H)))) if float(repr(H)) == H else None
        if row is None:
            out["whz"] = None if "zero" in fix else 0.0
        else:
            out["whz"] = lmsz(W, *row, restricted="restrict" in fix) if W > 0 else float("nan")
    return out


def load(p):
    return {r["id"]: r for r in csv.DictReader(open(p, newline=""))}


def flips(cases, ref, zs, ind):
    n = 0
    ids = set()
    for i, c in cases.items():
        r = num(ref[i][ind])
        z = zs[i][ind]
        if r is None or z is None or z != z:
            continue
        if category(ind, r) != category(ind, z):
            n += 1
            ids.add(i)
    return ids


def validate(cases, javap, double_api=False):
    j = load(javap)
    bad = collections.Counter()
    worst = 0
    for i, c in cases.items():
        mz = model(c, double_api=double_api)
        for k in ("waz", "haz", "whz"):
            jv = num(j[i][k])
            mv = mz[k]
            if mv is not None and mv != mv:
                mv = None if jv is None else mv
            if (jv is None) != (mv is None or mv != mv):
                if not (jv is not None and mv is not None and mv != mv):
                    bad[k] += 1
                continue
            if jv is not None and mv == mv:
                worst = max(worst, abs(jv - mv))
                if abs(jv - mv) > 1e-6:
                    bad[k] += 1
    return bad, worst


def report(name, casesp, refp, javap):
    cases, ref = load(casesp), load(refp)
    bad, worst = validate(cases, javap)
    print(f"== {name}: model vs Java adapter: mismatches {dict(bad)} max|d| {worst:.2e}")
    base = {i: model(c) for i, c in cases.items()}
    causes = ["age", "zero", "restrict", "adj", "lookup", "table"]
    for ind in ("waz", "haz", "whz"):
        F0 = flips(cases, ref, base, ind)
        n_ref = sum(1 for i in cases if num(ref[i][ind]) is not None)
        zero_where_ref = sum(1 for i in cases if base[i][ind] == 0.0 and num(ref[i][ind]) is not None
                             and abs(num(ref[i][ind])) > 1e-9)
        zero_where_na = sum(1 for i in cases if base[i][ind] == 0.0 and num(ref[i][ind]) is None)
        gt05 = sum(1 for i in cases if base[i][ind] is not None and base[i][ind] == base[i][ind]
                   and num(ref[i][ind]) is not None and abs(base[i][ind] - num(ref[i][ind])) > 0.05)
        print(f"  {ind}: ref-scored {n_ref}; flips {len(F0)}; |dz|>0.05 {gt05}; "
              f"0.0 returned where WHO has a value {zero_where_ref}; 0.0 where WHO is NA {zero_where_na}")
        allfix = {i: model(c, frozenset(causes)) for i, c in cases.items()}
        print(f"     all causes fixed -> flips {len(flips(cases, ref, allfix, ind))}")
        for cz in causes:
            fz = {i: model(c, frozenset([cz])) for i, c in cases.items()}
            F1 = flips(cases, ref, fz, ind)
            gone = len(F0 - F1)
            if gone or ind == "whz":
                print(f"     fix only {cz:8s}: flips {len(F1):5d}  (resolves {gone})")
        if ind == "whz":
            for combo in (("lookup",), ("lookup", "zero"), ("lookup", "table"), ("lookup", "table", "zero"),
                          ("lookup", "table", "zero", "adj"), ("lookup", "table", "zero", "adj", "restrict")):
                fz = {i: model(c, frozenset(combo)) for i, c in cases.items()}
                print(f"     fix {'+'.join(combo):35s}: flips {len(flips(cases, ref, fz, ind))}")
    return cases, ref, base


if __name__ == "__main__":
    report("cases.csv", f"{ROOT}/cases/cases.csv", f"{ROOT}/reference/out/cases_who.csv",
           f"{ROOT}/results/java-opensrp-growth-monitoring.csv")
    report("survey.csv", f"{ROOT}/cases/survey.csv", f"{ROOT}/results-survey/reference.csv",
           f"{ROOT}/results-survey/java-opensrp-growth-monitoring.csv")
