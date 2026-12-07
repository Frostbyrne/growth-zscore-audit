"""growth-audit adapter for cgmzscore 3.3.1 (https://pypi.org/project/cgmzscore/).

Called as the README shows, with string arguments:
  z_score_wfa(weight="7.853", age_in_days='16', sex='M')
  z_score_lhfa(age_in_days='16', sex='M', height='73')
  z_score_wfl(weight=..., age_in_days=..., sex=..., height=...)   # auto-switches to WFH >731 d
See NOTES.md.
"""
import csv
import math
import sys
from collections import Counter
from decimal import ROUND_HALF_UP, Decimal

from cgmzscore.src.main import z_score_lhfa, z_score_wfa, z_score_wfl

COLS = ["id", "waz", "haz", "whz", "baz", "hcz", "acz", "tsz", "ssz"]


def fmt(v):
    if v is None:
        return ""
    f = float(v)
    return repr(f) if math.isfinite(f) else ""


def val(s):
    s = (s or "").strip()
    return s if s else None


def main(inp, outp):
    errors = Counter()
    nonint_age = 0
    with open(inp, newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        res = {c: None for c in COLS}
        res["id"] = r["id"]
        sex = {"1": "M", "2": "F"}.get(r["sex"].strip())
        a = val(r["age_days"])
        age = None
        if a is not None:
            d = Decimal(a)
            # The library looks ages up as str(age_in_days) in a dict keyed "0".."1856": a
            # non-integer string ("365.25", even "365.0") raises TypeError. Ages in days come from
            # date differences in normal use, so round to the nearest whole day.
            if d != d.to_integral_value():
                nonint_age += 1
            age = str(int(d.quantize(Decimal(1), rounding=ROUND_HALF_UP)))
        w, h = val(r["weight_kg"]), val(r["lenhei_cm"])

        def run(col, fn):
            try:
                res[col] = fn()
            except Exception as e:  # noqa: BLE001
                errors[(col, type(e).__name__)] += 1
                res[col] = None

        if w is not None:
            run("waz", lambda: z_score_wfa(weight=w, age_in_days=age, sex=sex))
        if h is not None:
            run("haz", lambda: z_score_lhfa(age_in_days=age, sex=sex, height=h))
        if w is not None and h is not None:
            run("whz", lambda: z_score_wfl(weight=w, age_in_days=age, sex=sex, height=h))
        out.append(res)

    with open(outp, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(COLS)
        for res in out:
            wr.writerow([res["id"]] + [fmt(res[c]) for c in COLS[1:]])
    print(f"cgmzscore: {len(out)} rows -> {outp}; non-integer ages rounded: {nonint_age}",
          file=sys.stderr)
    for (col, et), n in sorted(errors.items()):
        print(f"  exception {col} {et}: {n}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
