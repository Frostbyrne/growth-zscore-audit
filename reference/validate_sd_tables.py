#!/usr/bin/env python3
"""Reproduce WHO's published expanded z-score tables (SD4neg..SD4) from tables/*.csv + inverse().

For every row of every WHO expanded xlsx, compute the -4..+4 SD values with who2006.inverse
(restricted rule for weight-based / ACFA / TSFA / SSFA; plain LMS otherwise) and compare with the
published value. WHO publishes 3 decimals (some files store more), so we report the max
|published - computed| and the count of cells that do not round to the published value.

Usage: .venv/bin/python -I validate_sd_tables.py
"""
import os
import sys
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN

import pandas as pd
import mpmath
from mpmath import mpf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import who2006 as W  # noqa: E402

FILES = {
    "wfa": ("wfa-{sx}-zscore-expanded-tables", "age"),
    "lhfa": ("lhfa-{sx}-zscore-expanded-tables", "age"),
    "bmi": ("bfa-{sx}-zscore-expanded-tables", "age"),
    "hcfa": ("hcfa-{sx}-zscore-expanded-tables", "age"),
    "acfa": ("acfa-{sx}-zscore-expanded-tables", "age"),
    "tsfa": ("tsfa-{sx}-zscore-expanded-tables", "age"),
    "ssfa": ("ssfa-{sx}-zscore-expanded-table", "age"),
    "wfl": ("wfl-{sx}-zscore-expanded-table", "len"),
    "wfh": ("wfh-{sx}-zscore-expanded-tables", "len"),
}
SDCOLS = {"SD4neg": -4, "SD3neg": -3, "SD2neg": -2, "SD1neg": -1, "SD0": 0, "SD1": 1, "SD2": 2, "SD3": 3, "SD4": 4}


def main():
    lines = []
    tot_cells = tot_bad = 0
    ties = [0, 0]  # exact-tie cells; of which WHO used half-up
    nontie = [0]   # mismatches that are NOT exact .0005 ties
    for ind, (stem, kind) in FILES.items():
        for sx, sex in (("boys", 1), ("girls", 2)):
            d = pd.read_excel(os.path.join(HERE, "sources", "who", stem.format(sx=sx) + ".xlsx"))
            xc = d.columns[0]
            maxabs = 0.0
            bad = 0
            bad_ex = []
            # unrestricted alternative, to show the restricted rule is what WHO used at |z|=4
            maxabs_unres = 0.0
            for _, r in d.iterrows():
                x = r[xc]
                if kind == "age":
                    lms = W.lms_age(ind, sex, int(x))
                else:
                    lms = W.lms_lenhei(ind, sex, Decimal(str(round(float(x), 1))))
                for c, z in SDCOLS.items():
                    pub = float(r[c])
                    y = W.inverse(z, *lms, restricted=W.RESTRICTED[ind])
                    diff = abs(float(y) - pub)
                    maxabs = max(maxabs, diff)
                    yd = Decimal(mpmath.nstr(y, 30))
                    yr = float(yd.quantize(Decimal("0.001"), rounding=ROUND_HALF_EVEN))
                    yu = float(yd.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))
                    tot_cells += 1
                    if yr != yu:
                        ties[0] += 1
                        if abs(yu - round(pub, 3)) < 1e-9:
                            ties[1] += 1
                    if abs(yr - round(pub, 3)) > 1e-9:
                        is_tie = (yd * 2000) == (yd * 2000).to_integral_value() and yd * 1000 != (yd * 1000).to_integral_value()
                        if not is_tie:
                            nontie[0] += 1
                        bad += 1
                        tot_bad += 1
                        if len(bad_ex) < 5:
                            bad_ex.append(f"    x={x} {c}: published={pub!r} computed={mpmath.nstr(y, 12)}")
                    if abs(z) == 4:
                        yu = W.lms_value(z, *lms)
                        maxabs_unres = max(maxabs_unres, abs(float(yu) - pub))
            lines.append(f"{ind:5s} {sx:5s} rows={len(d):5d} cells={len(d)*9:6d} max|pub-computed|={maxabs:.3g} "
                         f"not_matching_3dp_half_even={bad}  (+-4SD with UNrestricted LMS: max diff {maxabs_unres:.3g})")
            lines += bad_ex
    lines.append(f"TOTAL cells={tot_cells} mismatching_after_3dp_round-half-even={tot_bad}; "
                 f"cells where half-up and half-even rounding differ (exact ties)={ties[0]}: WHO matches half-up in {ties[1]}, half-even in {ties[0]-ties[1]}; "
                 f"mismatches that are not exact ties: {nontie[0]}")
    txt = "\n".join(lines)
    print(txt)
    with open(os.path.join(HERE, "validation_sd_tables.txt"), "w") as f:
        f.write(txt + "\n")


if __name__ == "__main__":
    main()
