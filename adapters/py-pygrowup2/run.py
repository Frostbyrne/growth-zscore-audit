"""growth-audit adapter for pygrowup2 1.0.0 (https://github.com/jbaldivieso/pygrowup2).

Called as the README shows: obs = Observation(sex=Observation.MALE, age_in_days=...),
then obs.wfa(w), obs.lhfa(h, recumbent=...), obs.wfl(w, l) / obs.wfh(w, h), obs.bmifa(bmi),
obs.hcfa(hc), obs.acfa(muac), obs.tsfa(tsf), obs.ssfa(ssf). See NOTES.md.
NB: the distribution is `pygrowup2` but the import name is `pygrowup`.
"""
import csv
import math
import sys
from collections import Counter
from decimal import Decimal

from pygrowup import Observation

COLS = ["id", "waz", "haz", "whz", "baz", "hcz", "acz", "tsz", "ssz"]


def fmt(v):
    if v is None:
        return ""
    if isinstance(v, Decimal):
        return str(v) if v.is_finite() else ""
    f = float(v)
    return repr(f) if math.isfinite(f) else ""


def val(s):
    s = (s or "").strip()
    return s if s else None


def main(inp, outp):
    errors = Counter()
    with open(inp, newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        res = {c: None for c in COLS}
        res["id"] = r["id"]
        sex = {"1": Observation.MALE, "2": Observation.FEMALE}.get(r["sex"].strip())
        age = val(r["age_days"])
        age_days = float(age) if age is not None else None
        w, h, hc = val(r["weight_kg"]), val(r["lenhei_cm"]), val(r["headc_cm"])
        muac, tsf, ssf = val(r["muac_cm"]), val(r["tsf_mm"]), val(r["ssf_mm"])
        meas = r["measure"].strip().lower()

        def run(col, fn):
            try:
                res[col] = fn()
            except Exception as e:  # noqa: BLE001
                errors[(col, type(e).__name__)] += 1
                res[col] = None

        obs_holder = {}

        def make_obs():
            # age_days passed raw (float); the library int()-truncates it.
            return Observation(sex=sex, age_in_days=age_days)

        try:
            obs_holder["o"] = make_obs()
        except Exception as e:  # noqa: BLE001
            errors[("Observation()", type(e).__name__)] += 1
            out.append(res)
            continue
        obs = obs_holder["o"]

        if age_days is not None:
            # WHO rule on the age rounded to the nearest day, halves up (730.5 d -> day 731 -> WFH)
            wl_ind = "wfl" if math.floor(age_days + 0.5) < 731 else "wfh"
        elif meas in ("l", "h"):
            wl_ind = "wfl" if meas == "l" else "wfh"
        else:
            wl_ind = "wfl" if (h is not None and float(h) < 87) else "wfh"

        if w is not None:
            run("waz", lambda: obs.wfa(Decimal(w)))
        if h is not None:
            if meas in ("l", "h"):
                run("haz", lambda: obs.lhfa(Decimal(h), recumbent=(meas == "l")))
            else:
                run("haz", lambda: obs.lhfa(Decimal(h)))  # library default recumbent=False
        if w is not None and h is not None:
            run("whz", lambda: getattr(obs, wl_ind)(Decimal(w), Decimal(h)))
            run("baz", lambda: obs.bmifa(Decimal(w) / (Decimal(h) / Decimal(100)) ** 2))
        if hc is not None:
            run("hcz", lambda: obs.hcfa(Decimal(hc)))
        if muac is not None:
            run("acz", lambda: obs.acfa(Decimal(muac)))
        if tsf is not None:
            run("tsz", lambda: obs.tsfa(Decimal(tsf)))
        if ssf is not None:
            run("ssz", lambda: obs.ssfa(Decimal(ssf)))
        out.append(res)

    with open(outp, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(COLS)
        for res in out:
            wr.writerow([res["id"]] + [fmt(res[c]) for c in COLS[1:]])
    print(f"pygrowup2: {len(out)} rows -> {outp}", file=sys.stderr)
    for (col, et), n in sorted(errors.items()):
        print(f"  exception {col} {et}: {n}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
