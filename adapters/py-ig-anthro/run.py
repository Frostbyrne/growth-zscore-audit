"""growth-audit adapter for mattschoenbauer/Intergrowth_Anthro_AnthroPlus @ 54c8627
(https://github.com/mattschoenbauer/Intergrowth_Anthro_AnthroPlus), WHO Anthro (0-1856 d) path.

IG_Anthro_AP.py is an interactive census script (input() prompts, appends to today.csv); it is
not importable because the prompts run at module level. We load only its function definitions
(AST) and replay run_Anthro()'s control flow exactly, minus printing/plotting. Values are
emitted as display2() writes them to the census CSV: "%0.2f". See NOTES.md.
"""
import ast
import csv
import os
import sys
from collections import Counter
from decimal import ROUND_HALF_UP, Decimal
from functools import lru_cache

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")
COLS = ["id", "waz", "haz", "whz", "baz", "hcz", "acz", "tsz", "ssz"]


def load_lib():
    with open(os.path.join(SRC, "IG_Anthro_AP.py")) as f:
        tree = ast.parse(f.read())
    keep = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.Import, ast.ImportFrom))]
    # drop the matplotlib import (only used by the *_display plotting helpers we never call)
    keep = [n for n in keep
            if not (isinstance(n, ast.Import) and any(a.name.startswith("matplotlib") for a in n.names))]
    mod = ast.Module(body=keep, type_ignores=[])
    ns = {}
    exec(compile(mod, "IG_Anthro_AP.py", "exec"), ns)

    # The script re-reads the reference CSV on every call; memoise (returns a fresh copy so the
    # script's own filtering/reset_index semantics are unchanged).
    _read = lru_cache(maxsize=None)(pd.read_csv)

    class _PD:
        def __getattr__(self, k):
            return getattr(pd, k)

        @staticmethod
        def read_csv(p, *a, **k):
            return _read(p).copy()

    ns["pd"] = _PD()
    return ns


def f2(z):
    # display2() writes "%0.2f" % z; the tool would write "nan"/"inf" for non-finite z
    # (e.g. weight <= 0), which we emit as blank (NA).
    s = "%0.2f" % z
    return "" if s.lstrip("-") in ("nan", "inf") else s


def run_anthro(L, age_days, sex, lorh, length, weight, hc, od):
    """Replay of run_Anthro() (IG_Anthro_AP.py lines 566-666) returning z strings."""
    res = {}
    if age_days < 0:
        return res
    if not (weight == "" or length == ""):
        weight = float(weight)
        length = float(length)
        zbmi, cbmi = L["Anthro_get_zbmi"](weight, length, sex, age_days)  # raises if age>1856
    if not length == "":
        length = L["adjust_length"](length, lorh, age_days)
        res["haz"] = f2(L["Anthro_get_zlen"](length, sex, age_days))
    if not weight == "":
        weight = float(weight)
        res["waz"] = f2(L["Anthro_get_zwei"](weight, sex, age_days))
    if not (weight == "" or length == ""):
        if not od == "y":
            if age_days < 731:
                if 45 <= length <= 110:
                    zwfl = L["Anthro_get_zwfl"](weight, length, sex, age_days)
                    if not str(zwfl) == "":
                        res["whz"] = f2(zwfl)
            else:
                if 65 <= length <= 120:
                    zwfl = L["Anthro_get_zwfl"](weight, length, sex, age_days)
                    if not str(zwfl) == "":
                        res["whz"] = f2(zwfl)
            zbmi, cbmi = L["Anthro_get_zbmi"](weight, length, sex, age_days)
            if not str(zbmi) == "":
                res["baz"] = f2(zbmi)
    if not hc == "":
        res["hcz"] = f2(L["Anthro_get_zhc"](hc, sex, age_days))
    return res


def main(inp, outp):
    L = load_lib()
    os.chdir(SRC)  # script reads lenanthro.csv etc. relative to cwd
    errors = Counter()
    with open(inp, newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        res = {"id": r["id"]}
        a = r["age_days"].strip()
        sex = {"1": 1, "2": 2}.get(r["sex"].strip())
        if a and sex:
            # The script derives age as (visit_day - dob).days -> integer days.
            age = int(Decimal(a).quantize(Decimal(1), rounding=ROUND_HALF_UP))
            if age > 1856:
                errors[("row", "age>1856 (script routes to AnthroPlus)")] += 1
            else:
                lorh = r["measure"].strip().lower()  # '' accepted by get_lorh() -> no adjustment
                od = r["oedema"].strip().lower() or "n"
                try:
                    res.update(run_anthro(L, age, sex, lorh, r["lenhei_cm"].strip(),
                                          r["weight_kg"].strip(), r["headc_cm"].strip(), od))
                except Exception as e:  # noqa: BLE001 -- the script aborts the whole entry
                    errors[("row", type(e).__name__)] += 1
        else:
            errors[("row", "missing age or sex")] += 1
        out.append(res)
    with open(outp, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(COLS)
        for res in out:
            wr.writerow([res.get(c, "") for c in COLS])
    print(f"ig-anthro: {len(out)} rows -> {outp}", file=sys.stderr)
    for (col, et), n in sorted(errors.items()):
        print(f"  {col}: {et}: {n}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1], os.path.abspath(sys.argv[2]))
