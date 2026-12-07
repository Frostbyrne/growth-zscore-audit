#!/usr/bin/env python3
"""Compare two SPEC-format result CSVs column by column.

    python3 reference/compare.py A.csv B.csv [--cases cases.csv] [--show N] [--tol 1e-9]

Reports, per indicator: rows both non-NA, max |A-B|, count |A-B| > tol, NA in A only, NA in B only,
and up to N example rows for each kind of disagreement (with the case tag when --cases is given).
"""
import argparse
import csv

COLS = ["waz", "haz", "whz", "baz", "hcz", "acz", "tsz", "ssz"]


def load(p):
    with open(p, newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--cases")
    ap.add_argument("--show", type=int, default=3)
    ap.add_argument("--tol", type=float, default=1e-9)
    x = ap.parse_args()
    A, B = load(x.a), load(x.b)
    tags = load(x.cases) if x.cases else {}
    ids = [i for i in A if i in B]
    print(f"rows: A={len(A)} B={len(B)} common={len(ids)}")
    for c in COLS:
        both = 0
        mx = 0.0
        mxid = None
        nbad = 0
        na_a = []
        na_b = []
        bad = []
        for i in ids:
            va, vb = A[i].get(c, ""), B[i].get(c, "")
            if va == "" and vb == "":
                continue
            if va == "":
                na_a.append(i)
                continue
            if vb == "":
                na_b.append(i)
                continue
            both += 1
            d = abs(float(va) - float(vb))
            if d > mx:
                mx, mxid = d, i
            if d > x.tol:
                nbad += 1
                bad.append((d, i))
        print(f"{c}: both={both} max|diff|={mx:.3g} (id {mxid}) n(|diff|>{x.tol:g})={nbad} "
              f"NA_only_in_A={len(na_a)} NA_only_in_B={len(na_b)}")

        def tag(i):
            t = tags.get(i, {})
            return f"{t.get('tag', '')} age={t.get('age_days', '')} m={t.get('measure', '')} l={t.get('lenhei_cm', '')}" if t else ""
        for d, i in sorted(bad, reverse=True)[: x.show]:
            print(f"   diff id={i} A={A[i][c]} B={B[i][c]} {tag(i)}")
        for i in na_a[: x.show]:
            print(f"   NA in A id={i} B={B[i][c]} {tag(i)}")
        for i in na_b[: x.show]:
            print(f"   NA in B id={i} A={A[i][c]} {tag(i)}")


if __name__ == "__main__":
    main()
