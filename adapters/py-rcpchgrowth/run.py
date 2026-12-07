"""growth-audit adapter for rcpchgrowth 4.6.5 (https://github.com/rcpch/rcpchgrowth-python).

Called as documented (https://growth.rcpch.ac.uk/products/python-library/): one
Measurement(birth_date, observation_date, measurement_method, observation_value, sex,
reference='who') per indicator; z = measurement['measurement_calculated_values']
['chronological_sds']. The API is date-based, so we synthesise birth_date = 2000-01-01 and
observation_date = birth_date + round(age_days). See NOTES.md.
"""
import csv
import math
import sys
from collections import Counter
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

from rcpchgrowth import Measurement

COLS = ["id", "waz", "haz", "whz", "baz", "hcz", "acz", "tsz", "ssz"]
BIRTH = date(2000, 1, 1)


def fmt(v):
    if v is None:
        return ""
    f = float(v)
    return repr(f) if math.isfinite(f) else ""


def num(s):
    s = (s or "").strip()
    return float(s) if s else None


def main(inp, outp):
    errors = Counter()
    flagged = Counter()  # SDS returned together with an observation_value_error string
    nulls = Counter()
    with open(inp, newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        res = {c: None for c in COLS}
        res["id"] = r["id"]
        sex = {"1": "male", "2": "female"}.get(r["sex"].strip())
        a = (r["age_days"] or "").strip()
        obs_date = None
        if a:
            days = int(Decimal(a).quantize(Decimal(1), rounding=ROUND_HALF_UP))
            obs_date = BIRTH + timedelta(days=days)
        w, h, hc = num(r["weight_kg"]), num(r["lenhei_cm"]), num(r["headc_cm"])

        def run(col, method, value):
            try:
                m = Measurement(
                    birth_date=BIRTH,
                    observation_date=obs_date,
                    measurement_method=method,
                    observation_value=value,
                    sex=sex,
                    reference="who",
                )
                mcv = m.measurement["measurement_calculated_values"]
                res[col] = mcv["chronological_sds"]
                if res[col] is None:
                    nulls[col] += 1
                if m.measurement["child_observation_value"].get("observation_value_error"):
                    flagged[col] += 1
            except Exception as e:  # noqa: BLE001
                errors[(col, type(e).__name__)] += 1
                res[col] = None

        if obs_date is not None:
            if w is not None:
                run("waz", "weight", w)
            if h is not None:
                run("haz", "height", h)
            if w is not None and h is not None:
                try:
                    bmi = w / (h / 100.0) ** 2  # BMI precomputed by the caller (adapter)
                except ZeroDivisionError:
                    errors[("baz", "ZeroDivisionError")] += 1
                else:
                    run("baz", "bmi", bmi)
            if hc is not None:
                run("hcz", "ofc", hc)
        out.append(res)

    with open(outp, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(COLS)
        for res in out:
            wr.writerow([res["id"]] + [fmt(res[c]) for c in COLS[1:]])
    print(f"rcpchgrowth: {len(out)} rows -> {outp}; None sds: {dict(nulls)}; "
          f"sds returned with observation_value_error: {dict(flagged)}", file=sys.stderr)
    for (col, et), n in sorted(errors.items()):
        print(f"  exception {col} {et}: {n}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
