"""growth-audit adapter for anthro 1.1.1 (flame-cai; https://github.com/flame-cai/anthro).

Called as the README shows: anthro.compute({...}) in default 'day' mode, passing age_days,
weight_kg, height_cm, muac_cm, measure ('L'/'H', omitted when unknown -> auto-inferred) and
oedema (bool). z-scores are read from result['z_wfa'|'z_lhfa'|'z_wflh'|'z_bmi'|'z_acfa'].
See NOTES.md.
"""
import csv
import math
import sys
from collections import Counter

from anthro import compute

COLS = ["id", "waz", "haz", "whz", "baz", "hcz", "acz", "tsz", "ssz"]
MAP = {"waz": "z_wfa", "haz": "z_lhfa", "whz": "z_wflh", "baz": "z_bmi", "acz": "z_acfa"}


def fmt(v):
    if v is None or isinstance(v, str):
        return ""
    f = float(v)
    return repr(f) if math.isfinite(f) else ""


def num(s):
    s = (s or "").strip()
    return float(s) if s else None


def main(inp, outp):
    errors = Counter()
    nulls = Counter()
    with open(inp, newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        res = {c: None for c in COLS}
        res["id"] = r["id"]
        params = {"sex": r["sex"].strip()}  # library accepts '1'/'2'
        a = num(r["age_days"])
        if a is not None:
            params["age_days"] = a
        for k, col in (("weight_kg", "weight_kg"), ("height_cm", "lenhei_cm"),
                       ("muac_cm", "muac_cm")):
            v = num(r[col])
            if v is not None:
                params[k] = v
        meas = r["measure"].strip().upper()
        if meas in ("L", "H"):
            params["measure"] = meas
        params["oedema"] = r["oedema"].strip().lower() == "y"
        try:
            R = compute(params)
        except Exception as e:  # noqa: BLE001
            errors[("compute", type(e).__name__)] += 1
            out.append(res)
            continue
        for col, key in MAP.items():
            v = R.get(key)
            res[col] = v
            if v is None:
                nulls[col] += 1
        out.append(res)

    with open(outp, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(COLS)
        for res in out:
            wr.writerow([res["id"]] + [fmt(res[c]) for c in COLS[1:]])
    print(f"anthro: {len(out)} rows -> {outp}; null z per col: {dict(nulls)}", file=sys.stderr)
    for (col, et), n in sorted(errors.items()):
        print(f"  exception {col} {et}: {n}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
