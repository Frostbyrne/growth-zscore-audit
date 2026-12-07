"""growth-audit adapter for PediaZ v.01 @ 9a74ace (https://github.com/asharifi1983/PediaZ).

PediaZ is a Tkinter desktop tool: the user picks a file with columns sex / age_months /
weight_kg / height_cm, confirms the column mapping, and gets an Excel file whose z_scores
sheet holds HFA_z, WFA_z, WFH_z, BFA_z. We drive the same non-GUI functions the GUI calls
(prepare() then, as in run_analysis(), compute_indicator() + np.round(z, 2)) without the
dialogs. See NOTES.md.
"""
import csv
import importlib.util
import math
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("pediaz", os.path.join(HERE, "src", "PediaZ v.01.py"))
pz = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pz)

COLS = ["id", "waz", "haz", "whz", "baz", "hcz", "acz", "tsz", "ssz"]
MAP = {"HFA": "haz", "WFA": "waz", "WFH": "whz", "BFA": "baz"}


def fmt(v):
    if v is None:
        return ""
    f = float(v)
    return repr(f) if math.isfinite(f) else ""


def main(inp, outp):
    cases = pd.read_csv(inp, dtype=str, keep_default_na=False)
    raw = pd.DataFrame({
        "sex": cases["sex"].map({"1": "m", "2": "f"}).fillna(""),
        "age_months": pd.to_numeric(cases["age_days"], errors="coerce") / 30.4375,
        "weight_kg": pd.to_numeric(cases["weight_kg"], errors="coerce"),
        "height_cm": pd.to_numeric(cases["lenhei_cm"], errors="coerce"),
    })
    colmap = {c: c for c in pz.STANDARD_COLS}
    df, checks = pz.prepare(raw, colmap)
    out = {c: [None] * len(df) for c in MAP.values()}
    for ind, col in MAP.items():
        z = np.round(pz.compute_indicator(df, ind), 2)  # exactly what run_analysis() writes
        out[col] = [None if np.isnan(v) else float(v) for v in z]
    with open(outp, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(COLS)
        for i, cid in enumerate(cases["id"]):
            wr.writerow([cid] + [fmt(out[c][i]) if c in out else "" for c in COLS[1:]])
    print(f"pediaz: {len(df)} rows -> {outp}", file=sys.stderr)
    print(checks.to_string(index=False), file=sys.stderr)
    for col in out:
        print(f"  blank {col}: {sum(v is None for v in out[col])}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
