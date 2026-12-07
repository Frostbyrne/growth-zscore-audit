"""growth-audit adapter for pygrowup-erknet 0.9.4 (https://github.com/eyal-erknet/pygrowup).

Called as the README shows: calculator = Calculator() (defaults: adjust_height_data=False,
include_cdc=False), then calculator.wfa/lhfa/wfl/wfh/bmifa/hcfa(...). The README says
"The age in the calculator is always in months. To convert days to months, divide the age by
30.4375", which is what we do. See NOTES.md.
"""
import csv
import math
import sys
from collections import Counter

from pygrowup_erknet import Calculator

COLS = ["id", "waz", "haz", "whz", "baz", "hcz", "acz", "tsz", "ssz"]


def fmt(v):
    if v is None:
        return ""
    if isinstance(v, complex):
        # the library returns a complex number for a negative measurement/index
        # (negative ** fractional L in float); not a usable z -> blank
        return ""
    f = float(v)
    return repr(f) if math.isfinite(f) else ""


def num(s):
    s = (s or "").strip()
    return float(s) if s else None


def main(inp, outp):
    calc = Calculator()
    errors = Counter()
    with open(inp, newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        res = {c: None for c in COLS}
        res["id"] = r["id"]
        sex = {"1": "M", "2": "F"}.get(r["sex"].strip())
        age_days = num(r["age_days"])
        age_m = age_days / 30.4375 if age_days is not None else None
        w, h, hc = num(r["weight_kg"]), num(r["lenhei_cm"]), num(r["headc_cm"])
        meas = r["measure"].strip().lower()
        recumbent = meas == "l"  # only used by the library if adjust_height_data=True (it is not)

        if age_days is not None:
            wl_ind = "wfl" if age_days / 30.4375 < 24 else "wfh"  # < 24 months == WHO rounded day < 731 (730.5 d -> height)
        elif meas in ("l", "h"):
            wl_ind = "wfl" if meas == "l" else "wfh"
        else:
            wl_ind = "wfl" if (h is not None and h < 87) else "wfh"

        def run(col, fn):
            try:
                res[col] = fn()
            except Exception as e:  # noqa: BLE001
                errors[(col, type(e).__name__)] += 1
                res[col] = None

        if w is not None:
            run("waz", lambda: calc.wfa(measurement=w, age_in_months=age_m, sex=sex))
        if h is not None:
            run("haz", lambda: calc.lhfa(measurement=h, age_in_months=age_m, sex=sex,
                                         is_recumbent_height=recumbent))
        if w is not None and h is not None:
            if wl_ind == "wfl":
                run("whz", lambda: calc.wfl(measurement=w, sex=sex, length=h,
                                            is_recumbent_height=recumbent))
            else:
                run("whz", lambda: calc.wfh(measurement=w, sex=sex, height=h,
                                            is_recumbent_height=recumbent))
            run("baz", lambda: calc.bmifa(measurement=w / (h / 100.0) ** 2,
                                          age_in_months=age_m, sex=sex))
        if hc is not None:
            run("hcz", lambda: calc.hcfa(measurement=hc, age_in_months=age_m, sex=sex))
        out.append(res)

    with open(outp, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(COLS)
        for res in out:
            wr.writerow([res["id"]] + [fmt(res[c]) for c in COLS[1:]])
    print(f"pygrowup-erknet: {len(out)} rows -> {outp}", file=sys.stderr)
    for (col, et), n in sorted(errors.items()):
        print(f"  exception {col} {et}: {n}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
