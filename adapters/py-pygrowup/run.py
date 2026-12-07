"""growth-audit adapter for pygrowup 0.8.2 (https://github.com/ewheeler/pygrowup).

Called the way the README shows: Calculator() with default options, then
calculator.wfa/lhfa/wfl/wfh/bmifa/hcfa(measurement, age_in_months, sex[, height]).
See NOTES.md for the input mapping.
"""
import csv
import math
import os
import sys
from collections import Counter
from decimal import Decimal

from pygrowup import Calculator

COLS = ["id", "waz", "haz", "whz", "baz", "hcz", "acz", "tsz", "ssz"]
# "helper" (default) = what pygrowup.helpers.date_to_age_in_months returns: str(int(days/30.4375))
# "fractional"       = str(age_days/30.4375)
AGE_MODE = os.environ.get("PYGROWUP_AGE_MODE", "helper")


def fmt(v):
    if v is None:
        return ""
    if isinstance(v, Decimal):
        return str(v) if v.is_finite() else ""
    f = float(v)
    return repr(f) if math.isfinite(f) else ""


def blank(s):
    return s is None or s.strip() == ""


def main(inp, outp):
    calc = Calculator()  # documented defaults: adjust_height_data=False, adjust_weight_scores=False
    errors = Counter()
    with open(inp, newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        res = {c: None for c in COLS}
        res["id"] = r["id"]
        sex = {"1": "M", "2": "F"}.get(r["sex"].strip())
        age_days = None if blank(r["age_days"]) else float(r["age_days"])
        if age_days is None:
            age = None
        elif AGE_MODE == "fractional":
            age = repr(age_days / 30.4375)
        else:
            age = str(int(age_days / 30.4375))
        w = None if blank(r["weight_kg"]) else r["weight_kg"].strip()
        h = None if blank(r["lenhei_cm"]) else r["lenhei_cm"].strip()
        hc = None if blank(r["headc_cm"]) else r["headc_cm"].strip()
        meas = r["measure"].strip().lower()

        # WFL vs WFH: the caller must pick. WHO rule by age: < 24 months (= rounded day < 731) -> length table.
        if age_days is not None:
            wl_ind = "wfl" if age_days / 30.4375 < 24 else "wfh"  # < 24 months == WHO rounded day < 731 (730.5 d -> height)
        elif meas in ("l", "h"):
            wl_ind = "wfl" if meas == "l" else "wfh"
        else:
            wl_ind = "wfl" if (h is not None and float(h) < 87) else "wfh"

        def run(col, fn):
            try:
                res[col] = fn()
            except Exception as e:  # noqa: BLE001 -- any library failure -> blank
                errors[(col, type(e).__name__)] += 1
                res[col] = None

        if w is not None:
            run("waz", lambda: calc.wfa(w, age, sex))
        if h is not None:
            run("haz", lambda: calc.lhfa(h, age, sex))
        if w is not None and h is not None:
            run("whz", lambda: getattr(calc, wl_ind)(w, age, sex, h))
            # BMI computed by the caller (adapter); h == 0 -> ZeroDivisionError -> blank
            run("baz", lambda: calc.bmifa(repr(float(w) / (float(h) / 100.0) ** 2), age, sex))
        if hc is not None:
            run("hcz", lambda: calc.hcfa(hc, age, sex))
        out.append(res)

    with open(outp, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(COLS)
        for res in out:
            wr.writerow([res["id"]] + [fmt(res[c]) for c in COLS[1:]])
    print(f"pygrowup: {len(out)} rows -> {outp}; age_mode={AGE_MODE}", file=sys.stderr)
    for (col, et), n in sorted(errors.items()):
        print(f"  exception {col} {et}: {n}", file=sys.stderr)


if __name__ == "__main__":
    import logging
    logging.disable(logging.WARNING)  # library logs 'too long for recumbent' etc. at WARNING
    main(sys.argv[1], sys.argv[2])
