#!/usr/bin/env python3
"""High-precision reference implementation of the WHO Child Growth Standards (2006/2007) z-scores.

    python3 reference/who2006.py <cases.csv> <out.csv> [--anthro-compat] [--round2] [--detail <detail.csv>]

Output columns (SPEC.md): id,waz,haz,whz,baz,hcz,acz,tsz,ssz with 17 significant digits; blank = NA.

Modes
  default          WHO method as published (RULES.md cites a source for every rule).
  --anthro-compat  replicate the WHO `anthro` R package v1.1.0 (CRAN, 2026-01) operationally:
                   age validity age_days/30.4375 < 60, height-under-9-months measure discard,
                   IEEE-double length adjustment / interpolation-bracket arithmetic.
  --round2         round z to 2 decimals the way WHO software (anthro, igrowup, Anthro PC) reports
                   them. Off by default: SPEC wants full precision.

All arithmetic on inputs and LMS values is done in mpmath with mp.dps = 50; inputs are parsed from
their decimal strings (no binary rounding) except in --anthro-compat mode where anthro's double
arithmetic for the length/height adjustment is reproduced on purpose.
"""
import argparse
import csv
import math
import os
import sys
from decimal import Decimal, ROUND_FLOOR

try:
    import mpmath
    from mpmath import mpf
except ImportError:  # pragma: no cover
    sys.stderr.write("who2006.py needs mpmath (pip install mpmath, or use reference/.venv)\n")
    raise

mpmath.mp.dps = 50

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE_DIR = os.path.join(HERE, "tables")

DAYS_PER_MONTH = Decimal("30.4375")  # 365.25/12, Anthro manual 3.2.1
MAX_AGE_DAYS = 1856                  # "0-60 completed months"; last tabulated day
SKINFOLD_MIN_AGE = 91                # ACFA/TSFA/SSFA tables start at 91 days (3 months)
LEN_HEI_SWITCH_DAY = 731             # <731 d -> length-based, >=731 d -> height-based
LEN_HEI_ADJ = Decimal("0.7")
WFL_RANGE = (Decimal("45"), Decimal("110"))
WFH_RANGE = (Decimal("65"), Decimal("120"))
NO_AGE_LEN_HEI_CUTOFF = Decimal("87")

# indicators to which the restricted application of the LMS method applies
RESTRICTED = {"wfa": True, "wfl": True, "wfh": True, "bmi": True, "acfa": True, "tsfa": True,
              "ssfa": True, "lhfa": False, "hcfa": False}

_TABLES = {}


def _load(ind):
    """Return {(sex, key): (L, M, S)} as mpf. Age tables keyed by int day, length tables by int mm."""
    if ind in _TABLES:
        return _TABLES[ind]
    t = {}
    with open(os.path.join(TABLE_DIR, ind + ".csv")) as f:
        r = csv.reader(f)
        hdr = next(r)
        for row in r:
            sex = int(row[0])
            x = Decimal(row[1])
            k = int(x) if hdr[1] == "age" else int(x * 10)
            t[(sex, k)] = (mpf(row[2]), mpf(row[3]), mpf(row[4]))
    _TABLES[ind] = t
    return t


# ---------------------------------------------------------------- core LMS formulas
def lms_value(z, L, M, S):
    """Centile/measurement for z under the plain LMS model: M (1 + L S z)^(1/L)."""
    z = mpf(z)
    if L == 0:
        return M * mpmath.exp(S * z)
    return M * (1 + L * S * z) ** (1 / L)


def zscore(y, L, M, S, restricted):
    """WHO 2006 report ch.7 (pp.301-303): LMS z, with restricted application beyond +-3 SD."""
    y = mpf(y)
    if y == 0:   # only reachable in --anthro-compat (anthro WFL accepts weight 0)
        z = -mpmath.inf if L <= 0 else -1 / (S * L)
    elif L == 0:
        z = mpmath.log(y / M) / S
    else:
        z = ((y / M) ** L - 1) / (S * L)
    if not restricted:
        return z
    if z > 3:
        sd3 = lms_value(3, L, M, S)
        sd23 = sd3 - lms_value(2, L, M, S)
        return 3 + (y - sd3) / sd23
    if z < -3:
        sd3n = lms_value(-3, L, M, S)
        sd23n = lms_value(-2, L, M, S) - sd3n
        return -3 + (y - sd3n) / sd23n
    return z


def inverse(z, L, M, S, restricted):
    """Measurement y with zscore(y) == z (inverse of zscore, incl. the restricted rule)."""
    z = mpf(z)
    if restricted and z > 3:
        sd3 = lms_value(3, L, M, S)
        return sd3 + (z - 3) * (sd3 - lms_value(2, L, M, S))
    if restricted and z < -3:
        sd3n = lms_value(-3, L, M, S)
        return sd3n + (z + 3) * (lms_value(-2, L, M, S) - sd3n)
    return lms_value(z, L, M, S)


def lms_age(ind, sex, day):
    return _load(ind).get((sex, int(day)))


def lms_lenhei(ind, sex, x):
    """LMS at length/height x (cm, Decimal) with linear interpolation of L, M, S between 0.1 cm rows."""
    t = _load(ind)
    x10 = Decimal(x) * 10
    lo = int(x10.to_integral_value(rounding=ROUND_FLOOR))
    frac = x10 - lo
    a = t.get((sex, lo))
    if a is None:
        return None
    if frac == 0:
        return a
    b = t.get((sex, lo + 1))
    if b is None:
        return None
    f = mpf(str(frac))
    return tuple(a[i] + f * (b[i] - a[i]) for i in range(3))


def lms_lenhei_frac(ind, sex, lo10, frac, up10=None):
    """Interpolate with an externally computed bracket (used by --anthro-compat)."""
    t = _load(ind)
    a = t.get((sex, lo10))
    if a is None:
        return None
    if not frac > 0:
        return a
    b = t.get((sex, lo10 + 1 if up10 is None else up10))
    if b is None:
        return None
    return tuple(a[i] + frac * (b[i] - a[i]) for i in range(3))


# ---------------------------------------------------------------- input parsing
def dec(s):
    s = (s or "").strip()
    if s == "" or s.upper() in ("NA", "NAN"):
        return None
    try:
        v = Decimal(s)
    except Exception:
        return None
    if not v.is_finite():
        return None
    return v


def round_half_up_int(x):
    return int((x + Decimal("0.5")).to_integral_value(rounding=ROUND_FLOOR))


def compute(row, compat=False):
    """Return dict of z-scores (mpf or None) plus detail fields for one case row."""
    out = {k: None for k in ("waz", "haz", "whz", "baz", "hcz", "acz", "tsz", "ssz")}
    det = {"age_int": None, "clenhei": None, "whz_table": None, "bmi": None, "measure_used": None}
    sex_s = (row.get("sex") or "").strip().lower()
    sex = {"1": 1, "2": 2, "m": 1, "f": 2}.get(sex_s)
    if sex is None:
        return out, det

    age = dec(row.get("age_days"))
    if age is not None and age < 0:
        age = None
    weight = dec(row.get("weight_kg"))
    lenhei = dec(row.get("lenhei_cm"))
    meas = (row.get("measure") or "").strip().lower()
    meas = meas if meas in ("l", "h") else None
    oed = (row.get("oedema") or "").strip().lower() in ("y", "1")
    headc = dec(row.get("headc_cm"))
    muac = dec(row.get("muac_cm"))
    tsf = dec(row.get("tsf_mm"))
    ssf = dec(row.get("ssf_mm"))

    def pos(v):
        return v if (v is not None and v > 0) else None

    # anthro applies "measure <= 0 -> NA" only to the age-based indicators; its WFL and BMI code
    # paths see the raw weight / length (compat replicates that; WHO mode rejects <= 0 everywhere).
    weight_raw, lenhei_raw = weight, lenhei
    weight, lenhei, headc, muac, tsf, ssf = map(pos, (weight, lenhei, headc, muac, tsf, ssf))
    if compat:
        lenhei = lenhei_raw

    age_int = round_half_up_int(age) if age is not None else None
    det["age_int"] = age_int

    if compat:
        # anthro v1.1.0: z only for age_in_months < 60 (unrounded months = age_days / 30.4375)
        age_ok = age is not None and (age / DAYS_PER_MONTH) < 60
        # anthro: standing height recorded under 9 months (unrounded) is "implausible" -> measure NA
        if meas == "h" and age is not None and (age / DAYS_PER_MONTH) < 9:
            meas = None
    else:
        age_ok = age is not None and age_int <= MAX_AGE_DAYS
    det["measure_used"] = meas or ""

    # ---- length/height standardisation (+-0.7 cm)
    clen = None      # exact Decimal (WHO mode) ; float (compat mode)
    if lenhei is not None:
        if compat:
            clen = float(lenhei)
            if age_int is not None and age_int < LEN_HEI_SWITCH_DAY and meas == "h":
                clen = clen + 0.7
            elif age_int is not None and age_int >= LEN_HEI_SWITCH_DAY and meas == "l":
                clen = clen - 0.7
        else:
            clen = lenhei
            if age_int is not None and age_int < LEN_HEI_SWITCH_DAY and meas == "h":
                clen = lenhei + LEN_HEI_ADJ
            elif age_int is not None and age_int >= LEN_HEI_SWITCH_DAY and meas == "l":
                clen = lenhei - LEN_HEI_ADJ
        det["clenhei"] = clen
    clen_mp = mpf(str(clen)) if not compat and clen is not None else (mpf(clen) if clen is not None else None)
    if compat and weight_raw is not None and clen is not None:
        weight = weight_raw

    def age_z(ind, y, minage=0):
        if y is None or not (y > 0) or not age_ok or age_int < minage:
            return None
        lms = lms_age(ind, sex, age_int)
        if lms is None:
            return None
        return zscore(y, *lms, restricted=RESTRICTED[ind])

    # weight-for-age
    if not oed:
        out["waz"] = age_z("wfa", weight)
    # length/height-for-age
    out["haz"] = age_z("lhfa", clen_mp)
    # BMI-for-age
    if weight is not None and clen_mp is not None:
        if compat:   # R: cbmi <- weight / ((clenhei / 100)^2) in double (Inf if clenhei == 0)
            bmi = mpf(float(weight) / ((clen / 100) ** 2)) if clen != 0 else mpmath.inf
        else:
            bmi = mpf(str(weight)) / (clen_mp / 100) ** 2
        det["bmi"] = bmi
        if not oed:
            out["baz"] = age_z("bmi", bmi)
    out["hcz"] = age_z("hcfa", headc)
    out["acz"] = age_z("acfa", muac, SKINFOLD_MIN_AGE)
    out["tsz"] = age_z("tsfa", tsf, SKINFOLD_MIN_AGE)
    out["ssz"] = age_z("ssfa", ssf, SKINFOLD_MIN_AGE)

    # weight-for-length / weight-for-height
    if weight is not None and clen is not None and not oed and weight >= 0:
        if age is not None:
            table = "wfl" if age_int < LEN_HEI_SWITCH_DAY else "wfh"
            wl_age_ok = age_ok
        else:
            if meas == "l":
                table = "wfl"
            elif meas == "h":
                table = "wfh"
            else:
                table = "wfl" if Decimal(str(clen)) < NO_AGE_LEN_HEI_CUTOFF else "wfh"
            wl_age_ok = True
        lo, hi = WFL_RANGE if table == "wfl" else WFH_RANGE
        det["whz_table"] = table
        if compat:
            in_range = float(lo) <= clen <= float(hi)
        else:
            in_range = lo <= clen <= hi
        if wl_age_ok and in_range:
            if compat:
                # anthro: low = trunc(lenhei*10)/10 ; upp = trunc(lenhei*10 + 1)/10 ;
                # diff = (lenhei - low)/0.1, all in IEEE double. NB upp can be low + 0.2 when
                # lenhei*10 lies just below an integer (e.g. 103.1 - 0.7): see AMBIGUITIES.
                lo10 = math.trunc(clen * 10)
                up10 = math.trunc(clen * 10 + 1)
                diff = (clen - lo10 / 10) / 0.1
                lms = lms_lenhei_frac(table, sex, lo10, mpf(diff), up10)
            else:
                lms = lms_lenhei(table, sex, clen)
            if lms is not None:
                out["whz"] = zscore(weight, *lms, restricted=RESTRICTED[table])
    return out, det


COLS = ["waz", "haz", "whz", "baz", "hcz", "acz", "tsz", "ssz"]


def fmt(z, round2=False):
    if z is None:
        return ""
    if mpmath.isinf(z):
        return "Inf" if z > 0 else "-Inf"
    if round2:
        return repr(round(float(z), 2))
    s = mpmath.nstr(z, 17, min_fixed=-mpmath.inf, max_fixed=mpmath.inf)
    return s


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cases")
    ap.add_argument("out")
    ap.add_argument("--anthro-compat", action="store_true")
    ap.add_argument("--round2", action="store_true")
    ap.add_argument("--detail", help="optional CSV with derived fields (age_int, clenhei, table, bmi)")
    a = ap.parse_args(argv)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.cases, newline="") as f, open(a.out, "w", newline="") as g:
        r = csv.DictReader(f)
        w = csv.writer(g, lineterminator="\n")
        w.writerow(["id"] + COLS)
        dw = None
        if a.detail:
            dg = open(a.detail, "w", newline="")
            dw = csv.writer(dg, lineterminator="\n")
            dw.writerow(["id", "age_int", "measure_used", "clenhei", "whz_table", "bmi"] +
                        [c + "_r2" for c in COLS])
        for row in r:
            z, det = compute(row, compat=a.anthro_compat)
            w.writerow([row["id"]] + [fmt(z[c], a.round2) for c in COLS])
            if dw:
                dw.writerow([row["id"], det["age_int"] if det["age_int"] is not None else "",
                             det["measure_used"], "" if det["clenhei"] is None else str(det["clenhei"]),
                             det["whz_table"] or "", "" if det["bmi"] is None else mpmath.nstr(det["bmi"], 17)]
                            + [fmt(z[c], True) for c in COLS])
        if dw:
            dg.close()


if __name__ == "__main__":
    main()
