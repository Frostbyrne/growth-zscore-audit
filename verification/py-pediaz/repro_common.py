"""Shared loader: imports the z-score core of PediaZ v.01 @ 9a74ace (GUI not started)."""
import importlib.util, os, sys, subprocess
import numpy as np, pandas as pd
SRC = os.environ.get("PEDIAZ_SRC", os.path.join(os.path.dirname(__file__), "..", "..", "adapters", "py-pediaz", "src"))
rev = subprocess.run(["git", "-C", SRC, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
assert rev == "9a74ace4201eeb3581455cb7b35999a163253bae", rev
spec = importlib.util.spec_from_file_location("pediaz", os.path.join(SRC, "PediaZ v.01.py"))
pz = importlib.util.module_from_spec(spec); spec.loader.exec_module(pz)

def pediaz(rows):
    """rows: list of (sex 'm'/'f', age_months, weight_kg, height_cm) -> DataFrame of 2-dp z as written to Excel."""
    raw = pd.DataFrame(rows, columns=pz.STANDARD_COLS)
    df, _ = pz.prepare(raw, {c: c for c in pz.STANDARD_COLS})
    return pd.DataFrame({ind: np.round(pz.compute_indicator(df, ind), 2) for ind in ["WFA", "HFA", "WFH", "BFA"]})
