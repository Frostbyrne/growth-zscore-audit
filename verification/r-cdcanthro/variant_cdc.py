#!/usr/bin/env python3
"""COPY of verification/r-zscorer/variant_zs.py (+ age_max=le1826_he for cdcanthro); zscorer-specific toggles (adapt_day=agerule,
wl_select=zscorer_cascade, wl_interp=round1R, mfa_berkley=1).

Float64 "variant reference" for root-cause attribution.

It re-implements the WHO 2006 method (reference/who2006.py, WHO mode) in double precision and
lets single rules be switched to the behaviour of a library under test.  It is NOT a
replacement for the reference; it exists so that every disagreement between a library and
the reference can be attributed to one named rule:

    library == variant(model)  on (almost) every row      -> the model is a complete explanation
    WHO vs WHO+{one toggle}                               -> rows / flips caused by that toggle

usage
  variant.py explain IMPL DATASET  key=value ...     # fit check + per-toggle impact
  DATASET = cases | survey
  toggles (default = WHO):
    restrict=wfa,wfl,wfh,bmi,acfa,tsfa,ssfa | none | all
    age_round=half_up|half_even|floor|interp|interp_y4
    age_max=who|anthro|le1826|none
    adjust=who|anthro9mo
    adapt_day=rounded|raw          (day used for +-0.7 and WFL/WFH choice)
    wl_select=age|zscorer|lg805
    wl_interp=linear|floor|round1|trunc_bug
    oedema=1|0
    out_round=none|2|3
    lhfa_round=none|2|3 ... (out_round applies to all)
"""
import csv, math, os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
TAB = os.path.join(REPO, "reference", "tables")
IND = ["waz", "haz", "whz", "baz", "hcz", "acz", "tsz", "ssz"]
SKEW = {"wfa", "wfl", "wfh", "bmi", "acfa", "tsfa", "ssfa"}
CUTS = {"whz": [-3, -2, 1, 2, 3], "waz": [-3, -2], "haz": [-3, -2], "baz": [-3, -2, 1, 2, 3],
        "hcz": [-2, 2], "acz": [-3, -2], "tsz": [-2, 2], "ssz": [-2, 2]}

_T = {}


def table(ind):
    if ind not in _T:
        t = {}
        with open(os.path.join(TAB, ind + ".csv")) as f:
            r = csv.reader(f)
            h = next(r)
            for row in r:
                k = int(row[1]) if h[1] == "age" else int(round(float(row[1]) * 10))
                t[(int(row[0]), k)] = tuple(float(v) for v in row[2:5])
        _T[ind] = t
    return _T[ind]


def category(ind, z):
    k = 0
    for c in CUTS[ind]:
        if (c < 0 and z >= c) or (c > 0 and z > c):
            k += 1
    return k


def lmsv(z, L, M, S):
    return M * math.exp(S * z) if L == 0 else M * (1 + L * S * z) ** (1 / L)


def zs(y, L, M, S, restricted):
    if y <= 0:
        return None
    z = math.log(y / M) / S if L == 0 else ((y / M) ** L - 1) / (S * L)
    if restricted and z > 3:
        s3 = lmsv(3, L, M, S); return 3 + (y - s3) / (s3 - lmsv(2, L, M, S))
    if restricted and z < -3:
        s3 = lmsv(-3, L, M, S); return -3 + (y - s3) / (lmsv(-2, L, M, S) - s3)
    return z


def half_up(x):
    return math.floor(x + 0.5)


def half_even(x):
    return round(x)


DEFAULT = dict(restrict=",".join(sorted(SKEW)), age_round="half_up", age_max="who", adjust="who",
               adapt_day="rounded", wl_select="age", wl_interp="linear", oedema="1",
               out_round="none", mfa_berkley="0")


def age_lms(ind, sex, age, cfg):
    t = table(ind)
    m = cfg["age_round"]
    if m in ("half_up", "half_even", "floor"):
        d = {"half_up": half_up, "half_even": half_even, "floor": math.floor}[m](age)
        return t.get((sex, d))
    if m == "interp":
        lo = math.floor(age); f = age - lo
        a = t.get((sex, lo))
        if a is None:
            return None
        if f == 0:
            return a
        b = t.get((sex, lo + 1))
        if b is None:
            return None
        return tuple(a[i] + f * (b[i] - a[i]) for i in range(3))
    if m == "interp_y4":   # AGD: knots at round(day/365.25, 4), x = day/365.25
        x = age / 365.25
        lo = math.floor(age)
        for k0 in (lo - 1, lo, lo + 1):
            x0, x1 = round(k0 / 365.25, 4), round((k0 + 1) / 365.25, 4)
            if x0 <= x <= x1:
                a, b = t.get((sex, k0)), t.get((sex, k0 + 1))
                if a is None or b is None:
                    return a if (a is not None and x == x0) else None
                f = (x - x0) / (x1 - x0)
                return tuple(a[i] + f * (b[i] - a[i]) for i in range(3))
        return None
    raise ValueError(m)


from decimal import Decimal as _D, ROUND_HALF_EVEN as _HE


_RR = {}
_rp = os.path.join(HERE, ".rround.csv")   # R 4.4.2 round(x, 1) for every length in cases/survey
if os.path.exists(_rp):
    for _r in csv.DictReader(open(_rp)):
        _RR[float(_r["x"])] = float(_r["r"])


def rround1(x):
    if x in _RR:
        return _RR[x]
    return float(_D(x).quantize(_D("0.1"), rounding=_HE))


BERKLEY = {(1, 1825): (-0.72895, 16.51891, 0.0867), (1, 1855): (-0.75845, 16.55158, 0.08699),
           (2, 1825): (-0.49271, 16.81684, 0.09338), (2, 1855): (-0.50464, 16.86234, 0.0938)}


def len_lms(ind, sex, x, cfg):
    t = table(ind)
    m = cfg["wl_interp"]
    if m == "round1R":
        return t.get((sex, int(round(x * 10))))
    if m == "round1":
        return t.get((sex, int(math.floor(x * 10 + 0.5 + 1e-9))))
    if m == "floor":
        return t.get((sex, int(math.floor(x * 10 + 1e-9))))
    if m == "trunc_bug":
        lo = math.trunc(x * 10); up = math.trunc(x * 10 + 1); f = (x - lo / 10) / 0.1
    else:
        lo = int(math.floor(x * 10 + 1e-9)); up = lo + 1; f = x * 10 - lo
        if abs(f) < 1e-9:
            f = 0.0
    a = t.get((sex, lo))
    if a is None:
        return None
    if f <= 0:
        return a
    b = t.get((sex, up))
    if b is None:
        return None
    return tuple(a[i] + f * (b[i] - a[i]) for i in range(3))


def fnum(s):
    if s is None:
        return None
    s = s.strip()
    if s == "" or s.upper() in ("NA", "NAN", "INF", "-INF", "NONE"):
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def compute(row, cfg):
    out = {k: None for k in IND}
    sex = {"1": 1, "2": 2}.get((row.get("sex") or "").strip())
    if sex is None:
        return out
    age = fnum(row.get("age_days"))
    if age is not None and age < 0:
        age = None
    w, lh, hc, ac, ts, ss = (fnum(row.get(k)) for k in ("weight_kg", "lenhei_cm", "headc_cm", "muac_cm", "tsf_mm", "ssf_mm"))
    w, lh, hc, ac, ts, ss = (v if (v is not None and v > 0) else None for v in (w, lh, hc, ac, ts, ss))
    meas = (row.get("measure") or "").strip().lower()
    meas = meas if meas in ("l", "h") else None
    oed = (row.get("oedema") or "").strip().lower() == "y" and cfg["oedema"] == "1"
    restr = set() if cfg["restrict"] == "none" else (SKEW | {"lhfa", "hcfa"} if cfg["restrict"] == "all" else set(cfg["restrict"].split(",")))

    if age is not None:
        dround = half_up(age)
        am = cfg["age_max"]
        age_ok = {"who": dround <= 1856, "anthro": age / 30.4375 < 60, "le1826": dround <= 1826, "le1826_he": half_even(age) <= 1826,
                  "none": True}[am]
        if cfg["adjust"] == "anthro9mo" and meas == "h" and age / 30.4375 < 9:
            meas = None
        dsw = dround if cfg["adapt_day"] == "rounded" else age
        if cfg["adapt_day"] == "agerule":
            dsw = {"half_up": half_up, "half_even": half_even, "floor": math.floor}[cfg["age_round"]](age)
    clen = lh
    if lh is not None and age is not None:
        if dsw < 731 and meas == "h":
            clen = lh + 0.7
        elif dsw >= 731 and meas == "l":
            clen = lh - 0.7

    def az(ind, y, minage=0):
        if y is None or age is None or not age_ok:
            return None
        if (age if cfg["age_round"].startswith("interp") else half_up(age)) < minage:
            return None
        lms = age_lms(ind, sex, age, cfg)
        if ind == "acfa" and cfg["mfa_berkley"] == "1" and (sex, half_even(age)) in BERKLEY:
            lms = BERKLEY[(sex, half_even(age))]
        return None if lms is None else zs(y, *lms, restricted=ind in restr)

    if not oed:
        out["waz"] = az("wfa", w)
    out["haz"] = az("lhfa", clen)
    if w is not None and clen is not None and not oed:
        out["baz"] = az("bmi", w / (clen / 100) ** 2)
    out["hcz"] = az("hcfa", hc)
    out["acz"] = az("acfa", ac, 91)
    out["tsz"] = az("tsfa", ts, 91)
    out["ssz"] = az("ssfa", ss, 91)

    if w is not None and clen is not None and not oed:
        sel = cfg["wl_select"]
        x = clen
        tab = None
        if sel == "age":
            if age is not None:
                tab = "wfl" if dsw < 731 else "wfh"
            else:
                tab = "wfl" if meas == "l" else "wfh" if meas == "h" else ("wfl" if clen < 87 else "wfh")
            ok = age is None or age_ok
        elif sel == "zscorer":   # zscorer 0.3.1 (see FINDINGS): by measure and value, not age
            ok = age is None or age_ok
            if meas == "h":
                tab, x = ("wfl", lh + 0.7) if lh < 65 else ("wfh", lh)
            elif meas == "l":
                tab, x = ("wfl", lh) if lh <= 110 else ("wfh", lh - 0.7)
            else:
                tab, x = ("wfl", lh) if lh < 87 else ("wfh", lh)
        elif sel == "zscorer_cascade":   # zscorer 0.3.1 getWGSR() sequential ifs, after round(x, 1)
            ok = age is None or age_ok
            x = rround1(lh) if cfg["wl_interp"] == "round1R" else lh
            if meas == "h":
                if x < 65:
                    x = x + 0.7
                    tab = "wfl"
                if x >= 65:
                    tab = "wfh"
            elif meas == "l":
                tab = "wfl" if x <= 110 else "wfh"
                if x > 110:
                    x = x - 0.7
            else:
                tab = "wfl" if x < 87 else "wfh"
            x = round(x, 10)
        elif sel == "wfl_only":   # cdcanthro::who_z: weight-for-length only, age <= 730 d
            ok = age is not None and age_ok and dsw < 731
            tab = "wfl"
        elif sel == "lg805":
            ok = True
            tab = "wfl" if clen < 80.5 else "wfh"
        lo, hi = (45, 110) if tab == "wfl" else (65, 120)
        if ok and lo - 1e-9 <= x <= hi + 1e-9:
            lms = len_lms(tab, sex, x, cfg)
            if lms is not None:
                out["whz"] = zs(w, *lms, restricted=tab in restr)
    r = cfg["out_round"]
    if r != "none":
        nd = int(r)
        for k in IND:
            if out[k] is not None:
                out[k] = round(out[k], nd)
    return out


def load_rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def load_res(path):
    with open(path, newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


DATA = {"cases": ("cases/cases.csv", "reference/out/cases_who.csv", "results"),
        "survey": ("cases/survey.csv", "results-survey/reference.csv", "results-survey")}


def parse_cfg(args):
    cfg = dict(DEFAULT)
    for a in args:
        k, v = a.split("=", 1)
        if k not in cfg:
            raise SystemExit(f"unknown toggle {k}")
        cfg[k] = v
    return cfg


def run(rows, cfg):
    return {r["id"]: compute(r, cfg) for r in rows}


def tol_for(cfg):
    return {"none": 1e-6, "2": 0.0051, "3": 0.00051}[cfg["out_round"]]


def diff_stats(rows, A, B, tol, ref_flip=None):
    """Per indicator: rows where A and B differ (value > tol, or NA pattern) and category flips."""
    res = {}
    for ind in IND:
        c = collections.Counter(); tags = collections.Counter(); ex = []
        for r in rows:
            a, b = A[r["id"]][ind], B[r["id"]][ind]
            if a is None and b is None:
                continue
            tag = r.get("tag", "").split(":")[0]
            if a is None or b is None:
                c["na_A" if a is None else "na_B"] += 1; tags[tag] += 1
                if len(ex) < 3: ex.append((r["id"], a, b))
                continue
            if abs(a - b) > tol:
                c["val"] += 1; tags[tag] += 1
                c["max"] = max(c["max"], abs(a - b))
                if category(ind, a) != category(ind, b):
                    c["flip"] += 1
                if len(ex) < 3: ex.append((r["id"], a, b))
        if c:
            res[ind] = (dict(c), dict(tags.most_common(6)), ex)
    return res


def impl_as_dict(res, rows):
    return {r["id"]: {k: fnum(res.get(r["id"], {}).get(k)) for k in IND} for r in rows}


def main():
    cmd, impl, ds, *rest = sys.argv[1:]
    cases_p, ref_p, res_dir = (os.path.join(REPO, p) for p in DATA[ds])
    rows = load_rows(cases_p)
    cfg = parse_cfg(rest)
    who = run(rows, DEFAULT)
    lib = impl_as_dict(load_res(os.path.join(res_dir, impl + ".csv")), rows)
    model = run(rows, cfg)
    print(f"## {impl} on {ds}  model: " + " ".join(f"{k}={v}" for k, v in cfg.items() if v != DEFAULT[k]))
    # sanity: float engine vs mpmath reference
    ref = impl_as_dict(load_res(ref_p), rows)
    s = diff_stats(rows, who, ref, 1e-6)
    print("engine vs reference (should be empty):", {k: v[0] for k, v in s.items()})
    print("-- library vs model (unexplained residue):")
    for ind, (c, tags, ex) in diff_stats(rows, model, lib, tol_for(cfg)).items():
        print(f"  {ind}: {c} tags={tags} ex={ex}")
    print("-- per-toggle impact (WHO vs WHO+toggle), na_B = toggle makes it NA, na_A = toggle adds a value:")
    for k, v in cfg.items():
        if v == DEFAULT[k]:
            continue
        one = dict(DEFAULT); one[k] = v
        st = diff_stats(rows, who, run(rows, one), 1e-6 if k != "out_round" else 1e-6)
        print(f" [{k}={v}]")
        for ind, (c, tags, ex) in st.items():
            print(f"    {ind}: {c} tags={tags}")
    print("-- library vs WHO (total):")
    for ind, (c, tags, ex) in diff_stats(rows, who, lib, tol_for(cfg)).items():
        print(f"  {ind}: {c}")


if __name__ == "__main__":
    main()
