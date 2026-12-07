#!/usr/bin/env python3
"""Generate cases/cases.csv for the growth z-score audit (deterministic; seed below).

    reference/.venv/bin/python cases/gen_cases.py [out.csv]

Sections (the `tag` column starts with the section name):
  grid:*        broad random grid over sex x age (0..1856 d, ~25% non-integer) x target z in [-6,6]
                for every indicator; measurements rounded to realistic precision.
  near_<ind>_<c>:<side>:<bin>:z=<refz>
                cases whose exact reference z sits just above/below a classification cutoff c
                (waz/haz/whz/baz at -3,-2,+2,+3; whz also at -1,+1). bin = 1e-6 | 1e-3 | 5e-3 means
                0<|z-c|<=1e-6, 1e-6<|z-c|<=1e-3, 1e-3<|z-c|<=5e-3. Found by searching real-precision
                measurement grids (weight 0.01 kg, length 0.1 cm). The 1e-6 bin is rarely reachable at
                realistic precision, so finer grids are used as a tagged fallback (`prec=w0.005` ...
                `prec=w0.00001` / `prec=l0.05` ... `prec=l0.0001`); exclude `prec=` rows for
                realistic-precision-only analyses. Ages <=1826 d and the "correct" measure (l <731 d, h >=731 d) so the
                cases isolate numerical behaviour from the age/measure rules.
  wl_gridpt / wl_midway / wl_offgrid: weight-for-length/height at exact 0.1 cm table points vs
                exactly midway (x.x5) vs other 2-decimal lengths (interpolation).
  age_bound:*   ages 0,1,30,31,90,91,730,731,1825,1826,1856,1857 (+ 1826.25 etc.)
  age_half:*    ages k+0.5 / k+0.4999 / k+0.5001 (day-rounding rule; half-up vs half-even)
  switch:*      age 729..732 incl. 730.5 x measure l/h/blank
  wl_edge:*     lengths at WFL/WFH range edges, incl. edges reached only after the +-0.7 cm adjustment
  noage:*       age missing, measure l/h/blank, lengths around 87 cm and range edges
  ht_under9mo:* standing height recorded under 9 months (anthro discards the measure position)
  oedema:*      oedema = y
  missing:*     missing / zero / invalid fields
  extreme:*     weight-based indicators (and ACFA/TSFA/SSFA) at |z| in (3, 8] -- restricted-rule region
  survey_age:*  ages = months*30.4375 as produced by month-based surveys
"""
import csv
import math
import os
import random
import sys
from decimal import Decimal, ROUND_HALF_UP

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "reference"))
import who2006 as W  # noqa: E402
from mpmath import mpf  # noqa: E402

SEED = 20261206
rng = random.Random(SEED)
nrng = np.random.default_rng(SEED)

COLS = ["id", "sex", "age_days", "weight_kg", "lenhei_cm", "measure", "oedema",
        "headc_cm", "muac_cm", "tsf_mm", "ssf_mm", "tag"]
rows = []


def add(sex, age="", weight="", lenhei="", measure="", oedema="n", headc="", muac="", tsf="", ssf="", tag=""):
    rows.append({"sex": str(sex), "age_days": age, "weight_kg": weight, "lenhei_cm": lenhei, "measure": measure,
                 "oedema": oedema, "headc_cm": headc, "muac_cm": muac, "tsf_mm": tsf, "ssf_mm": ssf,
                 "tag": tag})


# ---------------------------------------------------------------- float helpers (generation only)
def load_np(ind):
    t = {}
    with open(os.path.join(HERE, "..", "reference", "tables", ind + ".csv")) as f:
        r = csv.reader(f)
        hdr = next(r)
        for row in r:
            x = Decimal(row[1])
            k = int(x) if hdr[1] == "age" else int(x * 10)
            t[(int(row[0]), k)] = (float(row[2]), float(row[3]), float(row[4]))
    return t


T = {k: load_np(k) for k in ("wfa", "lhfa", "bmi", "hcfa", "acfa", "tsfa", "ssfa", "wfl", "wfh")}
RESTR = W.RESTRICTED


def inv_f(z, L, M, S, restricted):
    def c(zz):
        return M * (1 + L * S * zz) ** (1 / L) if L != 0 else M * math.exp(S * zz)
    if restricted and z > 3:
        return c(3) + (z - 3) * (c(3) - c(2))
    if restricted and z < -3:
        return c(-3) + (z + 3) * (c(-2) - c(-3))
    v = 1 + L * S * z
    if v <= 0:
        return float("nan")
    return c(z)


def z_f(y, L, M, S, restricted):
    z = ((y / M) ** L - 1) / (S * L)
    if restricted and z > 3:
        a = M * (1 + 3 * L * S) ** (1 / L)
        b = M * (1 + 2 * L * S) ** (1 / L)
        return 3 + (y - a) / (a - b)
    if restricted and z < -3:
        a = M * (1 - 3 * L * S) ** (1 / L)
        b = M * (1 - 2 * L * S) ** (1 / L)
        return -3 + (y - a) / (b - a)
    return z


def q(x, step):
    """Round x to a multiple of step (Decimal string), half-up."""
    d = (Decimal(repr(x)) / Decimal(step)).quantize(Decimal(1), rounding=ROUND_HALF_UP) * Decimal(step)
    return format(d.quantize(Decimal(step)), "f")


def lms_len_f(table, sex, x):
    x10 = x * 10
    lo = math.floor(x10 + 1e-9)
    fr = x10 - lo
    a = T[table].get((sex, lo))
    if a is None:
        return None
    if fr < 1e-9:
        return a
    b = T[table].get((sex, lo + 1))
    if b is None:
        return None
    return tuple(a[i] + fr * (b[i] - a[i]) for i in range(3))


def correct_measure(age_int):
    return "l" if age_int < 731 else "h"


def child(sex, age, zs, measure=None, wprec="0.01", lprec="0.1", by="waz", extra_tag="", oedema="n",
          skin=True):
    """Build a full case from target z-scores dict (keys waz/haz/whz/hcz/acz/tsz/ssz)."""
    a = Decimal(str(age))
    day = int((a + Decimal("0.5")).to_integral_value(rounding="ROUND_FLOOR"))
    day_t = min(day, 1856)
    if measure is None:
        measure = correct_measure(day)
    L, M, S = T["lhfa"][(sex, day_t)]
    h_std = inv_f(zs.get("haz", 0.0), L, M, S, False)   # standardised length/height
    raw = h_std
    if day < 731 and measure == "h":
        raw = h_std - 0.7
    elif day >= 731 and measure == "l":
        raw = h_std + 0.7
    lenhei = q(raw, lprec)
    w = None
    if by == "whz":
        tab = "wfl" if day < 731 else "wfh"
        hs = float(lenhei) + (0.7 if (day < 731 and measure == "h") else -0.7 if (day >= 731 and measure == "l") else 0)
        lms = lms_len_f(tab, sex, round(hs, 2)) if (45 <= hs <= 110 if tab == "wfl" else 65 <= hs <= 120) else None
        if lms:
            w = inv_f(zs.get("whz", 0.0), *lms, True)
    if w is None or not (w > 0):
        w = inv_f(zs.get("waz", 0.0), *T["wfa"][(sex, day_t)], True)
    if not (w > 0.2):
        w = 0.2
    weight = q(w, wprec)
    hc = q(inv_f(zs.get("hcz", 0.0), *T["hcfa"][(sex, day_t)], False), "0.1")
    mu = ts = ss = ""
    if skin and day_t >= 91:
        mu = q(max(inv_f(zs.get("acz", 0.0), *T["acfa"][(sex, day_t)], True), 3.0), "0.1")
        ts = q(max(inv_f(zs.get("tsz", 0.0), *T["tsfa"][(sex, day_t)], True), 1.0), "0.1")
        ss = q(max(inv_f(zs.get("ssz", 0.0), *T["ssfa"][(sex, day_t)], True), 1.0), "0.1")
    add(sex, str(age), weight, lenhei, measure, oedema, hc, mu, ts, ss, extra_tag)


def rand_age(lo=0, hi=1856, frac_p=0.25):
    d = rng.randint(lo, hi)
    if rng.random() < frac_p:
        x = Decimal(d) + Decimal(rng.randint(0, 9999)) / Decimal(10000) - Decimal("0.4999")
        x = max(Decimal(lo), min(Decimal(hi) + Decimal("0.4"), x))
        return format(x.quantize(Decimal("0.0001")), "f")
    return str(d)


def rz(lo=-6.0, hi=6.0):
    return rng.uniform(lo, hi)


# ---------------------------------------------------------------- 1. broad grid
def gen_grid(n=18000):
    for i in range(n):
        sex = rng.choice((1, 2))
        age = rand_age()
        zs = {k: rz() for k in ("waz", "haz", "whz", "hcz", "acz", "tsz", "ssz")}
        by = "whz" if i % 2 else "waz"
        meas = None
        u = rng.random()
        if u < 0.08:
            meas = "l" if rng.random() < 0.5 else "h"     # possibly the "wrong" position
        elif u < 0.13:
            meas = ""
        wprec = "0.1" if rng.random() < 0.2 else "0.01"
        child(sex, age, zs, measure=meas, wprec=wprec, by=by,
              extra_tag=f"grid:{by}:zh={zs['haz']:.2f}:z{by[0]}={zs[by]:.2f}")


# ---------------------------------------------------------------- 2. cutoff-adjacent cases
BINS = [("1e-6", 0.0, 1e-6), ("1e-3", 1e-6, 1e-3), ("5e-3", 1e-3, 5e-3)]


def bin_of(d):
    ad = abs(d)
    for name, lo, hi in BINS:
        if lo < ad <= hi:
            return name
    return None


def ref_z_case(case):
    z, _ = W.compute(case)
    return z


def gen_cutoffs(per_bin=20):
    cutoffs = {"waz": [-3, -2, 2, 3], "haz": [-3, -2, 2, 3], "baz": [-3, -2, 2, 3],
               "whz": [-3, -2, -1, 1, 2, 3]}
    for ind, cs in cutoffs.items():
        for c in cs:
            for sex in (1, 2):
                want = {(side, b[0]): per_bin // 2 if True else 0 for side in ("below", "above") for b in BINS}
                got = {k: 0 for k in want}
                for prec_tier in range(5):
                    if all(got[k] >= want[k] for k in want):
                        break
                    cand = search(ind, c, sex, prec_tier)
                    rng.shuffle(cand)
                    for case, zf in cand:
                        d = zf - c
                        if abs(d) < 1e-11:
                            continue
                        b = bin_of(d)
                        if b is None:
                            continue
                        side = "above" if d > 0 else "below"
                        if got[(side, b)] >= want[(side, b)]:
                            continue
                        # confirm with the high-precision reference
                        zr = ref_z_case(case)[ind]
                        dr = float(zr - c)
                        if bin_of(dr) != b or (dr > 0) != (d > 0):
                            continue
                        got[(side, b)] += 1
                        case = dict(case)
                        case["tag"] = (f"near_{ind}_{c:+d}:{side}:{b}:z={W.mpmath.nstr(zr, 12)}"
                                       + (f":{case['tag']}" if case.get("tag") else ""))
                        rows.append(case)
                missing = {k: want[k] - got[k] for k in want if got[k] < want[k]}
                if missing:
                    print(f"  note: {ind} c={c} sex={sex} short {missing}", file=sys.stderr)


def search(ind, c, sex, tier):
    """Return [(case_dict, float_z)] candidates near cutoff c. tier 0 = standard precision."""
    wsteps = ["0.01", "0.005", "0.001", "0.0001", "0.00001"]
    lsteps = ["0.1", "0.05", "0.01", "0.001", "0.0001"]
    ws, ls = wsteps[tier], lsteps[tier]
    ptag = "" if tier == 0 else (f"prec=w{ws}" if ind in ("waz", "whz") else f"prec=l{ls}" if ind == "haz" else f"prec=w{ws}")
    out = []
    if ind == "waz":
        for day in range(0, 1827):
            L, M, S = T["wfa"][(sex, day)]
            y0 = inv_f(c, L, M, S, True)
            st = float(ws)
            base = round(y0 / st)
            for k in range(base - 2, base + 3):
                y = k * st
                if y <= 0:
                    continue
                zf = z_f(y, L, M, S, True)
                if bin_of(zf - c):
                    out.append((case_dict(sex, day, weight=q(y, ws), tag=ptag), zf))
    elif ind == "haz":
        st = float(ls)
        for day in range(0, 1827):
            L, M, S = T["lhfa"][(sex, day)]
            y0 = inv_f(c, L, M, S, False)
            base = round(y0 / st)
            for k in range(base - 2, base + 3):
                y = k * st
                zf = (y / M - 1) / S
                if bin_of(zf - c):
                    out.append((case_dict(sex, day, lenhei=q(y, ls), tag=ptag), zf))
    elif ind == "whz":
        st = float(ws)
        for tab, lo, hi in (("wfl", 450, 1100), ("wfh", 650, 1200)):
            for x10 in range(lo, hi + 1):
                L, M, S = T[tab][(sex, x10)]
                y0 = inv_f(c, L, M, S, True)
                base = round(y0 / st)
                for k in range(base - 2, base + 3):
                    y = k * st
                    zf = z_f(y, L, M, S, True)
                    if bin_of(zf - c):
                        day = rng.randint(274, 730) if tab == "wfl" else rng.randint(731, 1826)
                        out.append((case_dict(sex, day, weight=q(y, ws), lenhei=f"{x10 / 10:.1f}", tag=ptag), zf))
    elif ind == "baz":
        st = float(ws)
        for day in range(0, 1827, 1):
            L, M, S = T["bmi"][(sex, day)]
            Lh, Mh, Sh = T["lhfa"][(sex, day)]
            for _ in range(3):
                h = round(inv_f(rng.uniform(-2.5, 2.5), Lh, Mh, Sh, False), 1)
                b0 = inv_f(c, L, M, S, True)
                y0 = b0 * (h / 100) ** 2
                base = round(y0 / st)
                for k in range(base - 2, base + 3):
                    y = k * st
                    zf = z_f(y / (h / 100) ** 2, L, M, S, True)
                    if bin_of(zf - c):
                        out.append((case_dict(sex, day, weight=q(y, ws), lenhei=f"{h:.1f}", tag=ptag), zf))
    return out


def case_dict(sex, day, weight="", lenhei="", tag=""):
    return {"sex": str(sex), "age_days": str(day), "weight_kg": weight, "lenhei_cm": lenhei,
            "measure": (correct_measure(day) if lenhei else ""), "oedema": "n", "headc_cm": "",
            "muac_cm": "", "tsf_mm": "", "ssf_mm": "", "tag": tag}


# ---------------------------------------------------------------- 3. targeted rule cases
def typical(sex, day):
    d = min(max(int(day), 0), 1856)
    L, M, S = T["lhfa"][(sex, d)]
    return M


def gen_wl_points():
    for sex in (1, 2):
        for tab, lo, hi in (("wfl", 45.0, 110.0), ("wfh", 65.0, 120.0)):
            for _ in range(150):
                x10 = rng.randint(int(lo * 10), int(hi * 10) - 1)
                day = rng.randint(274, 730) if tab == "wfl" else rng.randint(731, 1826)
                meas = correct_measure(day)
                for kind, x in (("wl_gridpt", x10 / 10), ("wl_midway", x10 / 10 + 0.05),
                                ("wl_offgrid", x10 / 10 + rng.choice((0.01, 0.02, 0.03, 0.04, 0.06, 0.07, 0.08, 0.09)))):
                    lms = lms_len_f(tab, sex, round(x, 2))
                    z = rz(-4.5, 4.5)
                    w = inv_f(z, *lms, True)
                    add(sex, str(day), q(w, "0.01"), f"{x:.2f}".rstrip("0").rstrip("."), meas, tag=f"{kind}:{tab}:zw={z:.2f}")


def gen_age_bounds():
    ages = ["0", "1", "30", "31", "90", "91", "730", "731", "1825", "1826", "1826.24", "1826.25", "1826.26",
            "1856", "1856.4", "1856.5", "1856.69", "1857", "1900", "0.4", "90.5", "90.49"]
    for sex in (1, 2):
        for a in ages:
            for rep in range(4):
                zs = {k: rz(-2.5, 2.5) for k in ("waz", "haz", "whz", "hcz", "acz", "tsz", "ssz")}
                af = float(a)
                d = int(math.floor(af + 0.5)) if af >= 0 else 0
                for meas in (None, ""):
                    if af < 0:
                        L, M, S = T["lhfa"][(sex, 0)]
                        add(sex, a, "3.3", "49.9", "l", "n", "34.5", "", "", "", f"age_bound:{a}")
                        continue
                    child(sex, a, zs, measure=meas, by="whz" if rep % 2 else "waz",
                          extra_tag=f"age_bound:{a}:measure={'blank' if meas == '' else 'std'}")


def gen_age_half():
    for sex in (1, 2):
        for _ in range(60):
            k = rng.randint(0, 1855)
            for frac in ("0.5", "0.4999", "0.5001"):
                a = f"{k}.{frac.split('.')[1]}"
                zs = {kk: rz(-3.5, 3.5) for kk in ("waz", "haz", "whz", "hcz", "acz", "tsz", "ssz")}
                child(sex, a, zs, extra_tag=f"age_half:{frac}:{'odd' if k % 2 else 'even'}")
        for k in (90, 729, 730, 1825, 1826, 1855, 1856):
            for frac in ("0.5", "0.4999", "0.5001"):
                a = f"{k}.{frac.split('.')[1]}"
                zs = {kk: rz(-2, 2) for kk in ("waz", "haz", "whz", "hcz", "acz", "tsz", "ssz")}
                for meas in ("l", "h", ""):
                    child(sex, a, zs, measure=meas, extra_tag=f"age_half:{frac}:{k}:measure={meas or 'blank'}")


def gen_switch():
    for sex in (1, 2):
        for a in ("729", "730", "730.4", "730.4999", "730.5", "730.5001", "731", "732"):
            for meas in ("l", "h", ""):
                for _ in range(6):
                    zs = {k: rz(-3.5, 3.5) for k in ("waz", "haz", "whz", "hcz", "acz", "tsz", "ssz")}
                    child(sex, a, zs, measure=meas, by=rng.choice(("whz", "waz")),
                          extra_tag=f"switch:{a}:measure={meas or 'blank'}")


def gen_wl_edges():
    edges_l = ["44.9", "44.95", "45", "45.05", "45.1", "109.9", "109.95", "110", "110.05", "110.1"]
    edges_h = ["64.9", "64.95", "65", "65.05", "65.1", "119.9", "119.95", "120", "120.05", "120.1"]
    for sex in (1, 2):
        for _ in range(3):
            for x in edges_l:
                day = rng.randint(0, 730)
                for meas in ("l", ""):
                    lms = lms_len_f("wfl", sex, min(max(float(x), 45.0), 110.0))
                    add(sex, str(day), q(inv_f(rz(-3, 3), *lms, True), "0.01"), x, meas, tag=f"wl_edge:wfl:{x}:measure={meas or 'blank'}")
            for x in edges_h:
                day = rng.randint(731, 1826)
                for meas in ("h", ""):
                    lms = lms_len_f("wfh", sex, min(max(float(x), 65.0), 120.0))
                    add(sex, str(day), q(inv_f(rz(-3, 3), *lms, True), "0.01"), x, meas, tag=f"wl_edge:wfh:{x}:measure={meas or 'blank'}")
            # edges reached only via the 0.7 cm adjustment
            for raw, std in (("44.2", "44.9"), ("44.3", "45"), ("44.4", "45.1"), ("109.2", "109.9"), ("109.3", "110"), ("109.4", "110.1")):
                day = rng.randint(274, 730)
                lms = lms_len_f("wfl", sex, min(max(float(std), 45.0), 110.0))
                add(sex, str(day), q(inv_f(rz(-3, 3), *lms, True), "0.01"), raw, "h", tag=f"wl_edge:wfl_adj:h{raw}->{std}")
            for raw, std in (("65.6", "64.9"), ("65.7", "65"), ("65.8", "65.1"), ("120.6", "119.9"), ("120.7", "120"), ("120.8", "120.1")):
                day = rng.randint(731, 1826)
                lms = lms_len_f("wfh", sex, min(max(float(std), 65.0), 120.0))
                add(sex, str(day), q(inv_f(rz(-3, 3), *lms, True), "0.01"), raw, "l", tag=f"wl_edge:wfh_adj:l{raw}->{std}")
            # in the WFL/WFH overlap but on the "wrong" table for age
            for x in ("60", "64.9", "112", "115"):
                day = rng.randint(274, 730)
                add(sex, str(day), q(inv_f(0, *lms_len_f('wfh' if float(x) >= 65 else 'wfl', sex, min(float(x), 110.0)), True), "0.01"), x, "l", tag=f"wl_edge:wfl_out:{x}")
            for x in ("50", "64.9", "70", "100"):
                day = rng.randint(731, 1826)
                add(sex, str(day), q(inv_f(0, *lms_len_f('wfl', sex, max(float(x), 45.0)), True), "0.01"), x, "h", tag=f"wl_edge:wfh_low:{x}")


def gen_noage():
    for sex in (1, 2):
        for x in ("44.9", "45", "50", "64.9", "65", "70", "86.9", "86.95", "87", "87.1", "100", "110", "110.1", "115", "120", "120.1"):
            for meas in ("l", "h", ""):
                xf = float(x)
                tab = "wfl" if (meas == "l" or (meas == "" and xf < 87)) else "wfh"
                lo, hi = (45.0, 110.0) if tab == "wfl" else (65.0, 120.0)
                lms = lms_len_f(tab, sex, min(max(xf, lo), hi))
                for z in (-3.2, -2.1, 0.3, 2.4):
                    add(sex, "", q(inv_f(z, *lms, True), "0.01"), x, meas, "n", "45.0", "14.0", "8.0", "6.0",
                        f"noage:{x}:measure={meas or 'blank'}:zw={z}")


def gen_under9():
    for sex in (1, 2):
        for a in ("10", "100", "200", "273", "273.9", "273.94", "274", "300", "400"):
            for meas in ("h", "l"):
                for _ in range(4):
                    zs = {k: rz(-3, 3) for k in ("waz", "haz", "whz", "hcz", "acz", "tsz", "ssz")}
                    child(sex, a, zs, measure=meas, by="whz", extra_tag=f"ht_under9mo:{a}:measure={meas}")


def gen_oedema():
    for sex in (1, 2):
        for _ in range(60):
            a = rand_age()
            zs = {k: rz(-5, 3) for k in ("waz", "haz", "whz", "hcz", "acz", "tsz", "ssz")}
            child(sex, a, zs, by=rng.choice(("whz", "waz")), oedema="y", extra_tag="oedema:y")


def gen_missing():
    base = dict(sex=1, age="400", weight="9.50", lenhei="75.0", measure="l", oedema="n", headc="45.5",
                muac="14.5", tsf="8.5", ssf="6.5")
    # only SPEC-legal values (sex 1/2/blank, measure l/h/blank, oedema n/y): an out-of-vocabulary
    # code such as sex=3, measure=x or a negative age makes some libraries (e.g. anthro) abort the
    # whole batch, which would wreck every other row of that library's run.
    variants = [("sex", ""), ("age", ""), ("weight", ""), ("lenhei", ""), ("measure", ""),
                ("headc", ""), ("muac", ""), ("tsf", ""), ("ssf", ""), ("weight", "0"),
                ("lenhei", "0"), ("headc", "0"), ("muac", "0"), ("weight", "-1"), ("lenhei", "-75"),
                ("age", "50"), ("age", "50.0")]
    for sex in (1, 2):
        for k, v in variants:
            d = dict(base)
            d["sex"] = sex
            d[k] = v
            add(d["sex"], d["age"], d["weight"], d["lenhei"], d["measure"], d["oedema"], d["headc"], d["muac"],
                d["tsf"], d["ssf"], f"missing:{k}={v or 'blank'}")
        add(sex, "", "", "", "", "n", "", "", "", "", "missing:all")
        add(sex, "800", "11.0", "", "", "n", "", "", "", "", "missing:only_weight_age")
        add(sex, "", "11.0", "85.0", "", "n", "", "", "", "", "missing:noage_nomeasure")


def gen_extreme(n=1500):
    for i in range(n):
        sex = rng.choice((1, 2))
        a = rand_age(0, 1826)
        sign = rng.choice((-1, 1))
        z = sign * rng.uniform(3.0, 8.0)
        tgt = rng.choice(("waz", "whz", "baz", "acz", "tsz", "ssz"))
        zs = {k: rz(-2, 2) for k in ("waz", "haz", "whz", "hcz", "acz", "tsz", "ssz")}
        if tgt in ("waz", "whz", "acz", "tsz", "ssz"):
            zs[tgt] = z
            child(sex, a, zs, by="whz" if tgt == "whz" else "waz", extra_tag=f"extreme:{tgt}:z={z:.3f}")
        else:   # baz: set weight from BMI target at the constructed length
            day = min(int(math.floor(float(a) + 0.5)), 1856)
            meas = correct_measure(day)
            Lh, Mh, Sh = T["lhfa"][(sex, day)]
            h = round(inv_f(zs["haz"], Lh, Mh, Sh, False), 1)
            b = inv_f(z, *T["bmi"][(sex, day)], True)
            if not (b > 0):
                continue
            add(sex, a, q(b * (h / 100) ** 2, "0.01"), f"{h:.1f}", meas, tag=f"extreme:baz:z={z:.3f}")


def gen_survey_ages():
    for sex in (1, 2):
        for m in range(0, 61):
            for fr in ("0", "0.25", "0.5", "0.75"):
                mm = Decimal(m) + Decimal(fr)
                if mm > Decimal("60.9"):
                    continue
                a = mm * Decimal("30.4375")
                zs = {k: rz(-3.5, 3.5) for k in ("waz", "haz", "whz", "hcz", "acz", "tsz", "ssz")}
                child(sex, format(a.normalize(), "f"), zs, measure="", by=rng.choice(("whz", "waz")),
                      extra_tag=f"survey_age:months={mm}")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "cases.csv")
    gen_grid()
    gen_cutoffs()
    gen_wl_points()
    gen_age_bounds()
    gen_age_half()
    gen_switch()
    gen_wl_edges()
    gen_noage()
    gen_under9()
    gen_oedema()
    gen_missing()
    gen_extreme()
    gen_survey_ages()
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS, lineterminator="\n")
        w.writeheader()
        for i, r in enumerate(rows, 1):
            r = dict(r)
            r["id"] = i
            w.writerow(r)
    from collections import Counter
    cnt = Counter(r["tag"].split(":")[0] for r in rows)
    print(f"wrote {len(rows)} rows to {out}", file=sys.stderr)
    for k, v in sorted(cnt.items()):
        print(f"  {k}: {v}", file=sys.stderr)


if __name__ == "__main__":
    main()
