#!/usr/bin/env python3
"""Attribute js-openmrs-form-engine (5.0.0) disagreements to root causes.

usage: reference/.venv/bin/python verification/js-openmrs-form-engine/quantify.py
Reads cases/{cases,survey}.csv, results*/js-openmrs-form-engine.csv and the WHO reference.
Counterfactual WFL-at-raw-height z uses reference/who2006.py with age blank + measure 'l'
(= WHO weight-for-length table at the unadjusted value, which is what the library looks up).
"""
import csv, math, os, sys, collections
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.join(here, "..", "..")
sys.path.insert(0, os.path.join(root, "reference"))
import who2006  # noqa

def f(s):
    try:
        v = float(s); return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None

def band(z):  # library's label = floor(z) clamped to [-4, 4] (SD-line labels, '-5' etc. -> -4)
    return None if z is None else max(-4, min(4, math.floor(z)))

def cls(v, ind):  # typical form thresholds applied to the returned value, as compare.py / prevalence.py do
    if v is None: return None
    if v < -3: return "<-3"
    if v < -2: return "[-3,-2)"
    if ind == "whz":
        if v > 3: return ">3"
        if v > 2: return "(2,3]"
    return "normal"

def run(cases_p, lib_p, ref_p, label):
    cases = list(csv.DictReader(open(os.path.join(root, cases_p))))
    lib = {r["id"]: r for r in csv.DictReader(open(os.path.join(root, lib_p)))}
    ref = {r["id"]: r for r in csv.DictReader(open(os.path.join(root, ref_p)))}
    out = collections.OrderedDict()
    C = collections.Counter
    for ind in ("whz", "haz"):
        c = C(); flips = C()
        for row in cases:
            i = row["id"]; zw = f(ref[i][ind]); zl = f(lib[i][ind])
            age = f(row["age_days"]); meas = row["measure"]
            age_int = None if age is None else int(math.floor(age + 0.5))
            if zw is None and zl is None:
                continue
            if zw is None:
                if ind == "whz" and row["oedema"] == "y": c["extra: oedema ignored (no oedema input)"] += 1
                elif ind == "whz" and age_int is not None and age_int >= 731: c["extra: WFL value where WHO WFH is undefined (<65 cm) or age>1856"] += 1
                else: c["extra: other"] += 1
                continue
            if zl is None:
                h = f(row["lenhei_cm"])
                if ind == "whz" and age is not None and age >= 1826: c["NA: age >= 5 completed years (dayjs) but <= 1856 d"] += 1
                elif ind == "whz" and h is not None and h > 110: c["NA: height > 110 cm (WFL range used for 2-5 y)"] += 1
                elif ind == "whz" and h is not None and h < 45: c["NA: height < 45 cm before +0.7 adj"] += 1
                else: c["NA: other"] += 1
                continue
            c["both"] += 1
            ideal = band(zw)
            if ind == "whz":
                wrong_table = age_int is not None and age_int >= 731
                adj = (meas == "h" and age_int is not None and age_int < 731)
                twod = len((row["lenhei_cm"].split(".") + [""])[1]) > 1
                if wrong_table:
                    cf, _ = who2006.compute(dict(sex=row["sex"], age_days="", weight_kg=row["weight_kg"],
                                                 lenhei_cm=row["lenhei_cm"], measure="l", oedema="n"))
                    cfz = None if cf["whz"] is None else float(cf["whz"])
                    key = "RC2 WFL table at raw height for >=731 d"
                    exp = band(cfz)
                elif adj:
                    key = "RC4 no +0.7 cm for standing <731 d"; exp = None
                elif twod:
                    key = "RC3 2-decimal height rounded to 0.1 cm row"; exp = None
                else:
                    key = None; exp = None
            else:
                adj = (meas == "h" and age_int is not None and age_int < 731) or (meas == "l" and age_int is not None and age_int >= 731)
                fl = age is not None and math.floor(age) != age_int
                key = "RC4 no +-0.7 cm length/height adjustment" if adj else ("RC5 floor(age) vs round-half-up day" if fl else None)
                exp = None
            if zl == ideal:
                c["label == floor(WHO z) (RC1 only)"] += 1
                k2 = "RC1"
            else:
                k2 = key or ("table 3-dp SD rounding / boundary" if abs(zw - round(zw)) < 0.01 else "unattributed")
                c["label != floor(WHO z): " + k2] += 1
            a, b = cls(zw, ind), cls(zl, ind)
            if a != b:
                flips[(k2 if zl != ideal else "RC1 floor label vs threshold"), a, b] += 1
        out[ind] = (c, flips)
    print(f"===== {label}")
    for ind, (c, flips) in out.items():
        print(f"-- {ind}")
        for k, v in sorted(c.items()): print(f"   {v:6d}  {k}")
        print("   classification changes (typical thresholds <-3,<-2,>2,>3 applied to returned value):")
        for k, v in sorted(flips.items(), key=lambda kv: -kv[1]): print(f"   {v:6d}  {k[0]}: WHO {k[1]} -> lib {k[2]}")

run("cases/cases.csv", "results/js-openmrs-form-engine.csv", "reference/out/cases_who.csv", "cases.csv")
run("cases/survey.csv", "results-survey/js-openmrs-form-engine.csv", "results-survey/reference.csv", "survey.csv")

# ---- Real-form check: Ethiopia EMR TSFP register expression (palladium-group/ethiopiaemr-openmrs-content@85b76b2,
# TSFP_Register_Children_6_to_59_Months.json l.277): <-3 SAM, <-2 MAM, <=1 "-2 to +1 Normal",
# <=2 "+1 to +2 possible risk", <=3 "+2 to +3 overweight", else "above +3 obese" -- applied to the returned value,
# versus the same labels applied to the WHO z (WHO convention: z<-3, -3<=z<-2, -2<=z<=1, 1<z<=2, 2<z<=3, z>3).
def eth_lib(v):
    return "SAM" if v < -3 else "MAM" if v < -2 else "normal" if v <= 1 else "risk" if v <= 2 else "overweight" if v <= 3 else "obese"
def eth_who(z):
    return "SAM" if z < -3 else "MAM" if z < -2 else "normal" if z <= 1 else "risk" if z <= 2 else "overweight" if z <= 3 else "obese"
for cases_p, lib_p, ref_p in (("cases/survey.csv", "results-survey/js-openmrs-form-engine.csv", "results-survey/reference.csv"),
                              ("cases/cases.csv", "results/js-openmrs-form-engine.csv", "reference/out/cases_who.csv")):
    lib = {r["id"]: r for r in csv.DictReader(open(os.path.join(root, lib_p)))}
    ref = {r["id"]: r for r in csv.DictReader(open(os.path.join(root, ref_p)))}
    cnt = collections.Counter(); n = 0
    for i in ref:
        zw, zl = f(ref[i]["whz"]), f(lib[i]["whz"])
        if zw is None or zl is None: continue
        n += 1
        a, b = eth_who(zw), eth_lib(zl)
        if a != b: cnt[(a, b)] += 1
    print(f"===== Ethiopia TSFP expression, {cases_p}: {sum(cnt.values())} of {n} children in a different category")
    for k, v in cnt.most_common(): print(f"   {v:6d}  WHO {k[0]} -> form {k[1]}")
