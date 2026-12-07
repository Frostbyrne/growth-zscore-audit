#!/usr/bin/env python3
"""WHO-correct z-scores for one hand-written child, from the validated reference (who2006.py).

usage: reference/.venv/bin/python verification/tools/who1.py sex=1 age_days=760 weight_kg=10 \
           lenhei_cm=103.1 measure=l [oedema=y headc_cm= muac_cm= tsf_mm= ssf_mm=] [--compat]

Prints exact (17 digits) and WHO-software-rounded (2 dp) values for every indicator.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "reference"))
import who2006  # noqa: E402

row = {"sex": "", "age_days": "", "weight_kg": "", "lenhei_cm": "", "measure": "", "oedema": "n",
       "headc_cm": "", "muac_cm": "", "tsf_mm": "", "ssf_mm": ""}
compat = False
for a in sys.argv[1:]:
    if a == "--compat":
        compat = True
        continue
    k, v = a.split("=", 1)
    if k not in row:
        raise SystemExit(f"unknown field {k}")
    row[k] = v
z, det = who2006.compute(row, compat=compat)
print("mode:", "anthro-compat" if compat else "WHO", "| input:", {k: v for k, v in row.items() if v})
print("derived:", {k: (str(v) if v is not None else None) for k, v in det.items()})
for k in who2006.COLS:
    print(f"  {k}: {who2006.fmt(z[k]) or 'NA':>24}   2dp: {who2006.fmt(z[k], True) or 'NA'}")
