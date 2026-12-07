#!/usr/bin/env python3
"""Root-cause attribution for the DHIS2 Capture-app JS rules engine d2:zScoreWFA/HFA/WFH.

1. Emulates the library (tables parsed from the vendored, pinned zScoreFunctions.ts) and checks the
   emulator reproduces results/js-dhis2-capture-rules-engine.csv (and results-survey/) exactly.
2. For each root cause, injects ONLY that deviation into the WHO-correct computation
   (reference/who2006.py) and counts classification changes vs exact WHO.

usage: reference/.venv/bin/python verification/js-dhis2-capture-rules-engine/quantify.py
"""
import csv, math, os, re, sys, json, collections
from decimal import Decimal, ROUND_FLOOR
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

TS = os.path.join(ROOT, "adapters/js-dhis2-capture-rules-engine/vendor/zScoreFunctions.ts")

def parse_maps():
    maps, cur = {}, None
    for line in open(TS):
        m = re.match(r"const (\w+Map\w+) = \{", line)
        if m:
            cur = m.group(1); maps[cur] = {}; continue
        if cur and line.startswith("};"):
            cur = None; continue
        m = re.match(r"\s*([\d.]+): \[([^\]]+)\]", line)
        if cur and m:
            maps[cur][float(m.group(1))] = [float(x) for x in m.group(2).split(",")]
    return maps
MAPS = parse_maps()

def jsround(x):  # Math.round
    return math.floor(x + 0.5)

def lib_from_sd(value, sd):
    if value < sd[0]: return -3.5
    if value > sd[6]: return 3.5
    lo = hi = None
    for i in range(7):
        if value >= sd[i]:
            lo = i
            if value > sd[i]: continue
        hi = i; break
    dist = sd[hi] - sd[lo]; gap = sd[hi] - value
    return hi - 3 - (gap / dist if dist > 0 else 0)

def toFixed2(z):
    if z in (3.5, -3.5): return z
    # JS toFixed uses exact binary value; Decimal(float) reproduces that
    return float(Decimal(z).quantize(Decimal("0.01"), rounding="ROUND_HALF_UP"))

def months_of(days):
    return math.floor(days / 30.4375 + 1e-9)

def lib(ind, sex, days, w, h):
    s = "male" if sex == 1 else "female"
    try:
        if ind == "waz":
            sd = MAPS[s + "MapWFA"][jsround(months_of(days))]; return toFixed2(lib_from_sd(w, sd))
        if ind == "haz":
            sd = MAPS[s + "MapHFA"][jsround(months_of(days))]; return toFixed2(lib_from_sd(h, sd))
        if ind == "whz":
            sd = MAPS[s + "MapWFH"][jsround(h * 2) / 2]; return toFixed2(lib_from_sd(w, sd))
    except KeyError:
        return None

# ---------------- WHO pieces (float re-implementation for speed; exact WHO z comes from reference CSVs)
TAB = {}
def _load(ind):
    if ind not in TAB:
        t = {}
        r = csv.reader(open(os.path.join(ROOT, "reference/tables", ind + ".csv"))); hdr = next(r)
        for row in r:
            k = int(row[1]) if hdr[1] == "age" else int(round(float(row[1]) * 10))
            t[(int(row[0]), k)] = tuple(map(float, row[2:5]))
        TAB[ind] = t
    return TAB[ind]
RESTR = {"wfa": True, "wfl": True, "wfh": True, "lhfa": False}
def sdv(k, L, M, S): return M * (1 + L * S * k) ** (1 / L)
def zf(y, lms, ind):
    L, M, S = lms
    z = ((y / M) ** L - 1) / (L * S)
    if RESTR[ind] and z > 3:
        s3 = sdv(3, L, M, S); return 3 + (y - s3) / (s3 - sdv(2, L, M, S))
    if RESTR[ind] and z < -3:
        s3 = sdv(-3, L, M, S); return -3 + (y - s3) / (sdv(-2, L, M, S) - s3)
    return z
def lms_len(ind, sex, x):
    t = _load(ind); x10 = round(x * 10, 9); lo = math.floor(x10); f = x10 - lo
    a = t.get((sex, lo))
    if a is None: return None
    if f < 1e-9: return a
    b = t.get((sex, lo + 1))
    if b is None: return None
    return tuple(a[i] + f * (b[i] - a[i]) for i in range(3))
def lms_month(ind, sex, m):  # WHO monthly tables = daily LMS at day round(m*30.4375)
    return _load(ind).get((sex, math.floor(m * 30.4375 + 0.5)))
def sdlines(lms): return [sdv(k, *lms) for k in range(-3, 4)]

CUTS = {"whz": [-3, -2, 2, 3], "waz": [-3, -2], "haz": [-3, -2]}
def cat(ind, z):
    k = 0
    for c in CUTS[ind]:
        if (c < 0 and z >= c) or (c > 0 and z > c): k += 1
    return k

def fl(s):
    return float(s) if s not in ("", None) else None

def variants(row, ref):
    sex = int(row["sex"]) if row["sex"] in ("1", "2") else None
    if sex is None: return {}
    who = {k: fl(ref[k]) for k in ("waz", "haz", "whz")}
    days, w, h = fl(row["age_days"]), fl(row["weight_kg"]), fl(row["lenhei_cm"])
    meas = row.get("measure", "")
    age_int = math.floor(days + 0.5) if days is not None else None
    clen = h
    if h is not None and age_int is not None:
        if age_int < 731 and meas == "h": clen = h + 0.7
        elif age_int >= 731 and meas == "l": clen = h - 0.7
    out = {}
    for ind, y, tbl in (("waz", w, "wfa"), ("haz", clen, "lhfa")):
        if days is None or y is None or who[ind] is None: continue
        m = jsround(months_of(days))
        v = {"who": who[ind], "lib": lib(ind, sex, days, w, h)}
        # sanity: float WHO
        v["_chk"] = zf(y, _load(tbl)[(sex, age_int)], tbl)
        lmsm = lms_month(tbl, sex, m)
        v["C_month"] = zf(y, lmsm, tbl) if lmsm else None            # monthly row (completed month), LMS
        zi = lib_from_sd(y, sdlines(_load(tbl)[(sex, age_int)]))
        v["C_sdline"] = who[ind] if abs(who[ind]) > 3 else zi          # SD-line interpolation (exact SDs, daily)
        try:
            sdlib = MAPS[("male" if sex == 1 else "female") + ("MapWFA" if ind == "waz" else "MapHFA")][m]
            zl, ze = lib_from_sd(y, sdlib), lib_from_sd(y, sdlines(lmsm))
            v["C_round01"] = who[ind] + (zl - ze) if abs(who[ind]) <= 3 and abs(zl) != 3.5 else who[ind]
        except KeyError:
            v["C_round01"] = None                                      # SD values rounded to 0.1 in the table
        v["C_clamp"] = (3.5 if who[ind] > 3 else -3.5) if abs(who[ind]) > 3 else who[ind]
        v["C_2dp"] = round(who[ind], 2)
        out[ind] = v
    if w is not None and h is not None and who["whz"] is not None:
        v = {"who": who["whz"], "lib": lib("whz", sex, days, w, h)}
        tbl = ("wfl" if age_int < 731 else "wfh") if age_int is not None else ("wfl" if (meas == "l" or (meas == "" and clen < 87)) else "wfh")
        v["_chk"] = zf(w, lms_len(tbl, sex, clen), tbl)
        tb = "wfl" if h < 87 else "wfh"
        lo, hi = (45, 110) if tb == "wfl" else (65, 120)
        lmsx = lms_len(tb, sex, h) if lo <= h <= hi else None
        v["C_87cm"] = zf(w, lmsx, tb) if lmsx else None                 # table by height 87 cm, raw height
        key = jsround(clen * 2) / 2
        lmsr = lms_len(tbl, sex, key)
        v["C_halfcm"] = zf(w, lmsr, tbl) if lmsr else None              # nearest 0.5 cm row
        zi = lib_from_sd(w, sdlines(lms_len(tbl, sex, clen)))
        v["C_sdline"] = who["whz"] if abs(who["whz"]) > 3 else zi
        v["C_clamp"] = (3.5 if who["whz"] > 3 else -3.5) if abs(who["whz"]) > 3 else who["whz"]
        v["C_2dp"] = round(who["whz"], 2)
        out["whz"] = v
    return out

def run(cases, libcsv, refcsv):
    refres = {r["id"]: r for r in csv.DictReader(open(refcsv))}
    libres = {r["id"]: r for r in csv.DictReader(open(libcsv))}
    rows = list(csv.DictReader(open(cases)))
    emu_mismatch = collections.Counter(); emu_n = collections.Counter(); emu_ex = []
    st = collections.defaultdict(lambda: collections.Counter())
    maxd = collections.defaultdict(float)
    trans = collections.defaultdict(collections.Counter)
    for r in rows:
        vs = variants(r, refres[r["id"]])
        # emulator check over every row (incl. those where WHO is NA)
        sex = int(r["sex"]) if r["sex"] in ("1", "2") else None
        if sex:
            d = float(r["age_days"]) if r["age_days"] else None
            w = float(r["weight_kg"]) if r["weight_kg"] else None
            h = float(r["lenhei_cm"]) if r["lenhei_cm"] else None
            for ind in ("waz", "haz", "whz"):
                need = (w if ind != "haz" else h) is not None and (d is not None if ind != "whz" else h is not None)
                e = lib(ind, sex, d, w, h) if need else None
                a = libres[r["id"]][ind]; a = float(a) if a != "" else None
                emu_n[ind] += 1
                if (e is None) != (a is None) or (e is not None and abs(e - a) > 1e-9):
                    emu_mismatch[ind] += 1
                    if len(emu_ex) < 5: emu_ex.append((r["id"], ind, e, a))
        for ind, v in vs.items():
            cw = cat(ind, v["who"])
            if abs(v["_chk"] - v["who"]) > 1e-6: st[(ind, "_chk")]["bad"] += 1
            for k, z in v.items():
                if k in ("who", "_chk"): continue
                if z is None:
                    st[(ind, k)]["na"] += 1; continue
                st[(ind, k)]["n"] += 1
                dz = abs(z - v["who"])
                if dz > 0.05: st[(ind, k)]["gt005"] += 1
                maxd[(ind, k)] = max(maxd[(ind, k)], dz)
                if cat(ind, z) != cw:
                    st[(ind, k)]["flip"] += 1
                    trans[(ind, k)][f"{cw}->{cat(ind, z)}"] += 1
    return emu_mismatch, emu_n, emu_ex, st, maxd, trans

if __name__ == "__main__":
    out = {}
    for name, cases, res, ref in (("cases", "cases/cases.csv", "results/js-dhis2-capture-rules-engine.csv", "reference/out/cases_who.csv"),
                             ("survey", "cases/survey.csv", "results-survey/js-dhis2-capture-rules-engine.csv", "results-survey/reference.csv")):
        em, en, ex, st, maxd, trans = run(os.path.join(ROOT, cases), os.path.join(ROOT, res), os.path.join(ROOT, ref))
        print(f"== {name}: emulator mismatches {dict(em)} of {dict(en)} {ex}")
        for (ind, k), c in sorted(st.items()):
            print(f"  {ind:4s} {k:16s} n={c['n']:6d} na={c['na']:5d} |dz|>0.05={c['gt005']:6d} max={maxd[(ind,k)]:.3f} flips={c['flip']:5d} {dict(trans[(ind,k)])}")
        out[name] = {f"{i}:{k}": {**c, "max": maxd[(i, k)], "trans": dict(trans[(i, k)])} for (i, k), c in st.items()}
    json.dump(out, open(os.path.join(os.path.dirname(__file__), "quantify.json"), "w"), indent=1)
