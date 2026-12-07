#!/usr/bin/env python3
"""Build reference/tables/*.csv from the primary sources and cross-check all sources.

Primary (canonical) source: WHO anthro R package, data-raw/growthstandards/*.txt at tag v1.0.1
(the last release whose tables span the full official 0..1856-day range; later commits truncate
at 1826). Every other source is compared value-by-value against it and the result is written to
tables/CROSSCHECK.txt.

Run ./fetch_sources.sh first. Usage: .venv/bin/python -I build_tables.py
"""
import csv
import os
import sys
import warnings
from decimal import Decimal

import pandas as pd
import pyreadstat

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "sources")
OUT = os.path.join(HERE, "tables")

# name -> (anthro file, x column, has_loh, who xlsx stem, sas file, spss file)
IND = {
    "wfa": ("weianthro", "age", False, "wfa-{sx}-zscore-expanded-tables", "weianthro", "wazlms"),
    "lhfa": ("lenanthro", "age", True, "lhfa-{sx}-zscore-expanded-tables", "lenanthro", "hazlms"),
    "bmi": ("bmianthro", "age", True, "bfa-{sx}-zscore-expanded-tables", "bmianthro", "bmilms"),
    "hcfa": ("hcanthro", "age", False, "hcfa-{sx}-zscore-expanded-tables", "hcanthro", "hclms"),
    "acfa": ("acanthro", "age", False, "acfa-{sx}-zscore-expanded-tables", "acanthro", "aclms"),
    "tsfa": ("tsanthro", "age", False, "tsfa-{sx}-zscore-expanded-tables", "tsanthro", "tslms"),
    "ssfa": ("ssanthro", "age", False, "ssfa-{sx}-zscore-expanded-table", "ssanthro", "sslms"),
    "wfl": ("wflanthro", "length", True, "wfl-{sx}-zscore-expanded-table", "wflanthro", "wfllms"),
    "wfh": ("wfhanthro", "height", True, "wfh-{sx}-zscore-expanded-tables", "wfhanthro", "wfhlms"),
}


def key(sex, x):
    return (int(sex), Decimal(str(x)).normalize())


def read_anthro_txt(path):
    rows = {}
    with open(path) as f:
        r = csv.DictReader(f, delimiter="\t")
        cols = r.fieldnames
        for d in r:
            xcol = cols[1]
            rows[key(d["sex"], d[xcol])] = d
    return cols, rows


def cmp(name, ref, other, tol_rel=0.0, xs=None):
    """ref: key->(l,m,s) Decimal; other: key->(l,m,s) floats. Returns report lines."""
    lines = []
    common = set(ref) & set(other)
    only_ref = sorted(set(ref) - set(other))
    only_oth = sorted(set(other) - set(ref))
    ndiff = 0
    maxrel = 0.0
    examples = []
    for k in sorted(common):
        for i, p in enumerate("lms"):
            a = float(ref[k][i])
            b = float(other[k][i])
            if a == b:
                continue
            rel = abs(a - b) / max(abs(a), 1e-300)
            maxrel = max(maxrel, rel)
            if rel > tol_rel:
                ndiff += 1
                if len(examples) < 8:
                    examples.append(f"      sex={k[0]} x={k[1]} {p}: canonical={ref[k][i]} other={b!r}")
    lines.append(
        f"  {name}: common={len(common)} only_in_canonical={len(only_ref)} only_in_other={len(only_oth)} "
        f"values_differing(>{tol_rel:g} rel)={ndiff} max_rel_diff={maxrel:.3g}"
    )
    if only_ref:
        lines.append(f"      only canonical x-range: {only_ref[0]}..{only_ref[-1]}")
    if only_oth:
        lines.append(f"      only other x-range: {only_oth[0]}..{only_oth[-1]}")
    lines += examples
    return lines


def main():
    os.makedirs(OUT, exist_ok=True)
    report = ["Cross-check of LMS tables. Canonical = anthro v1.0.1 data-raw txt (exact decimal strings).", ""]
    for ind, (afile, xname, has_loh, xlsx, sasf, spssf) in IND.items():
        cols, canon = read_anthro_txt(os.path.join(SRC, "anthro", "v1.0.1", afile + ".txt"))
        xcol = cols[1]
        loh_col = cols[5] if has_loh else None
        # write canonical table
        outp = os.path.join(OUT, ind + ".csv")
        with open(outp, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["sex", xname, "l", "m", "s"] + (["loh"] if has_loh else []))
            for k in sorted(canon):
                d = canon[k]
                w.writerow([d["sex"], d[xcol], d["l"], d["m"], d["s"]] + ([d[loh_col].strip()] if has_loh else []))
        ref = {k: (Decimal(d["l"]), Decimal(d["m"]), Decimal(d["s"])) for k, d in canon.items()}
        xs = sorted({k[1] for k in canon})
        report.append(f"[{ind}] canonical rows={len(canon)} x-range {xs[0]}..{xs[-1]} -> tables/{ind}.csv")

        # anthro HEAD txt
        _, head = read_anthro_txt(os.path.join(SRC, "anthro", "head", afile + ".txt"))
        report += cmp("anthro HEAD b776d8a data-raw txt", ref,
                      {k: (float(d["l"]), float(d["m"]), float(d["s"])) for k, d in head.items()})
        # sysdata.rda exports (what the package actually uses at run time)
        for v in ("v1.0.1", "head"):
            p = os.path.join(SRC, "rda_export", f"{v}_growthstandards_{afile}.csv")
            if os.path.exists(p):
                d = pd.read_csv(p)
                xc = d.columns[1]
                oth = {key(r["sex"], r[xc]): (r["l"], r["m"], r["s"]) for _, r in d.iterrows()}
                report += cmp(f"anthro {v} R/sysdata.rda", ref, oth)
        # WHO expanded xlsx
        oth = {}
        for sx, sexn in (("boys", 1), ("girls", 2)):
            d = pd.read_excel(os.path.join(SRC, "who", xlsx.format(sx=sx) + ".xlsx"))
            xc = d.columns[0]
            for _, r in d.iterrows():
                oth[key(sexn, round(float(r[xc]), 1))] = (r["L"], r["M"], r["S"])
        report += cmp("WHO expanded xlsx (cdn.who.int)", ref, oth)
        # WHO igrowup SAS datasets (2007)
        d = pd.read_sas(os.path.join(SRC, "who", "igrowup-sas", sasf + ".sas7bdat"), encoding="latin1")
        d.columns = [c.lower() for c in d.columns]
        xc = d.columns[1]
        oth = {key(int(r["sex"]), round(float(r[xc]), 1)): (r["l"], r["m"], r["s"]) for _, r in d.iterrows()}
        report += cmp("WHO igrowup SAS .sas7bdat", ref, oth)
        # WHO igrowup SPSS (some stored as float32 -> relative tol 1e-7)
        d, _m = pyreadstat.read_sav(os.path.join(SRC, "who", "igrowup-spss", spssf + ".sav"))
        xc = d.columns[1]
        oth = {key(int(r["SEX"]), round(float(r[xc]), 1)): (r["L"], r["M"], r["S"]) for _, r in d.iterrows()}
        report += cmp("WHO igrowup SPSS .sav (float32 cols, tol 1e-7)", ref, oth, tol_rel=1e-7)
        report.append("")
    with open(os.path.join(OUT, "CROSSCHECK.txt"), "w") as f:
        f.write("\n".join(report) + "\n")
    print("\n".join(report))


if __name__ == "__main__":
    sys.exit(main())
