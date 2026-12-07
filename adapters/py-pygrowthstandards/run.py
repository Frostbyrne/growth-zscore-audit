"""growth-audit adapter for pygrowthstandards 0.1.3 (https://github.com/Yannngn/pygrowthstandards).

Called via the documented functional API (README "Functional Approach"):
  from pygrowthstandards import functional as F
  F.zscore("weight", 5, "F", age_days=30)
for "weight", "stature", "head_circumference", "body_mass_index". The documented OOP API
(Patient/Calculator) cannot be used: Calculator() opens a cwd-relative 'data/*.parquet'
and raises FileNotFoundError outside the source checkout. See NOTES.md.
"""
import csv
import math
import sys
import warnings
from collections import Counter

from pygrowthstandards import functional as F

COLS = ["id", "waz", "haz", "whz", "baz", "hcz", "acz", "tsz", "ssz"]


def fmt(v):
    if v is None:
        return ""
    f = float(v)
    return repr(f) if math.isfinite(f) else ""


def num(s):
    s = (s or "").strip()
    return float(s) if s else None


def main(inp, outp):
    warnings.simplefilter("ignore")
    errors = Counter()
    with open(inp, newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        res = {c: None for c in COLS}
        res["id"] = r["id"]
        sex = {"1": "M", "2": "F"}.get(r["sex"].strip(), "U")
        age = num(r["age_days"])  # passed raw (decimal allowed; library interpolates)
        w, h, hc = num(r["weight_kg"]), num(r["lenhei_cm"]), num(r["headc_cm"])

        def run(col, meas, value):
            try:
                res[col] = F.zscore(meas, value, sex, age_days=age)
            except Exception as e:  # noqa: BLE001
                errors[(col, type(e).__name__)] += 1
                res[col] = None

        if w is not None:
            run("waz", "weight", w)
        if h is not None:
            run("haz", "stature", h)
        if w is not None and h is not None:
            # WFL/WFH: the only alias ("weight_stature"/"wfl"/"wfh") is resolved with an age
            # x-axis and always raises InvalidChoicesError; we still call it so the failure
            # is recorded as the library's behaviour.
            run("whz", "weight_stature", w)
            try:
                bmi = w / (h / 100.0) ** 2  # BMI precomputed by the caller (adapter)
            except ZeroDivisionError:
                errors[("baz", "ZeroDivisionError")] += 1
            else:
                run("baz", "body_mass_index", bmi)
        if hc is not None:
            run("hcz", "head_circumference", hc)
        out.append(res)

    with open(outp, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(COLS)
        for res in out:
            wr.writerow([res["id"]] + [fmt(res[c]) for c in COLS[1:]])
    print(f"pygrowthstandards: {len(out)} rows -> {outp}", file=sys.stderr)
    for (col, et), n in sorted(errors.items()):
        print(f"  exception {col} {et}: {n}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
