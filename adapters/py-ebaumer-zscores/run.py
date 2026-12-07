"""growth-audit adapter for e-baumer/zscores @ c3462a5 (https://github.com/e-baumer/zscores).

Called as the README shows:
  test_scores = ZScores('/path/to/zscore/tables')
  test_scores.z_score(gender=1, measure='wfa', weight=11, age=23)
`age` is documented as an integer number of months (the lookup is an exact == match on the
'Month' column, so a fractional month raises IndexError). We pass completed months
int(age_days / 30.4375). See NOTES.md.
"""
import csv
import math
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
from zscore_finder import ZScores  # noqa: E402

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
    zs = ZScores(os.path.join(HERE, "src", "data"))
    errors = Counter()
    with open(inp, newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        res = {c: None for c in COLS}
        res["id"] = r["id"]
        gender = {"1": 1, "2": 0}.get(r["sex"].strip())  # 1 = boy, 0 = girl
        a = num(r["age_days"])
        age_m = int(a / 30.4375) if a is not None else None
        w, h = num(r["weight_kg"]), num(r["lenhei_cm"])
        meas = r["measure"].strip().lower()
        # Docstring: lfa/wfl for age <= 2 y, hfa/wfh for 2 < age <= 5; 'lfa' rejects age > 24,
        # 'hfa' rejects age < 24. We use completed months < 24 -> length tables.
        if age_m is not None:
            use_len = age_m < 24
        elif meas in ("l", "h"):
            use_len = meas == "l"
        else:
            use_len = h is not None and h < 87

        def run(col, fn):
            try:
                res[col] = fn()
            except Exception as e:  # noqa: BLE001
                errors[(col, type(e).__name__)] += 1
                res[col] = None

        if w is not None:
            run("waz", lambda: zs.z_score(gender=gender, measure="wfa", weight=w, age=age_m))
        if h is not None:
            if use_len:
                run("haz", lambda: zs.z_score(gender=gender, measure="lfa", length=h, age=age_m))
            else:
                run("haz", lambda: zs.z_score(gender=gender, measure="hfa", height=h, age=age_m))
        if w is not None and h is not None:
            if use_len:
                run("whz", lambda: zs.z_score(gender=gender, measure="wfl", weight=w, length=h))
            else:
                run("whz", lambda: zs.z_score(gender=gender, measure="wfh", weight=w, height=h))
        out.append(res)

    with open(outp, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(COLS)
        for res in out:
            wr.writerow([res["id"]] + [fmt(res[c]) for c in COLS[1:]])
    print(f"ebaumer-zscores: {len(out)} rows -> {outp}", file=sys.stderr)
    for (col, et), n in sorted(errors.items()):
        print(f"  exception {col} {et}: {n}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
