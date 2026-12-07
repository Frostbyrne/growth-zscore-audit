#!/usr/bin/env python3
"""Validate who2006.py against WHO's own igrowup SAS macro output (survey_z_st.csv, 2007).

Input survey.sas7bdat (498 children, age in months) -> SPEC cases (age_days = agemons*30.4375,
weight/height rounded to their 1-decimal recording precision; SAS stored them as float32) ->
who2006.py (WHO mode) -> compare with the SAS macro's 2-dp z-scores.
Usage: reference/.venv/bin/python -I reference/igrowup_check/check_igrowup.py
"""
import csv
import os
import subprocess
import sys
from decimal import Decimal, ROUND_HALF_UP

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.dirname(HERE)
SAS = os.path.join(REF, "sources", "who", "igrowup-sas")


def r1(x):
    return "" if pd.isna(x) else format(Decimal(repr(float(x))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP), "f")


def main():
    d = pd.read_sas(os.path.join(SAS, "survey.sas7bdat"), encoding="latin1")
    cases = os.path.join(HERE, "igrowup_cases.csv")
    with open(cases, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "sex", "age_days", "weight_kg", "lenhei_cm", "measure", "oedema", "headc_cm", "muac_cm", "tsf_mm", "ssf_mm", "tag"])
        for _, r in d.iterrows():
            age = "" if pd.isna(r["agemons"]) else format(Decimal(repr(float(r["agemons"]))) * Decimal("30.4375"), "f")
            w.writerow([int(r["id"]), "" if pd.isna(r["GENDER"]) else int(r["GENDER"]), age, r1(r["WEIGHT"]), r1(r["HEIGHT"]),
                        ("" if pd.isna(r["measure"]) else str(r["measure"]).strip().lower()), ("n" if pd.isna(r["oedema"]) else str(r["oedema"]).strip().lower() or "n"),
                        r1(r["HEAD"]), r1(r["MUAC"]), r1(r["TRI"]), r1(r["SUB"]), "igrowup_survey"])
    out = os.path.join(HERE, "igrowup_reference.csv")
    subprocess.run([sys.executable, os.path.join(REF, "who2006.py"), cases, out], check=True)
    sasz = pd.read_csv(os.path.join(SAS, "survey_z_st.csv"))
    ref = pd.read_csv(out)
    m = sasz.merge(ref, on="id")
    pairs = [("_ZWEI", "waz"), ("_ZLEN", "haz"), ("_ZWFL", "whz"), ("_ZBMI", "baz"), ("_ZHC", "hcz"),
             ("_ZAC", "acz"), ("_ZTS", "tsz"), ("_ZSS", "ssz")]
    lines = [f"igrowup SAS sample survey: {len(m)} children"]
    for s, c in pairs:
        both = m[s].notna() & m[c].notna()
        rr = m.loc[both, c].map(lambda v: float(Decimal(repr(v)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)))
        diff = (rr - m.loc[both, s]).abs()
        bad = m.loc[both][diff > 1e-9]
        na_s = m[m[s].isna() & m[c].notna()]
        na_r = m[m[s].notna() & m[c].isna()]
        lines.append(f"  {c}: both={int(both.sum())} identical_after_2dp={int((diff <= 1e-9).sum())} differ={len(bad)} "
                     f"max|diff|={diff.max() if len(diff) else 0:.3g} NA_only_SAS={len(na_s)} NA_only_reference={len(na_r)}")
        for _, r in bad.head(5).iterrows():
            lines.append(f"     id={int(r['id'])} SAS={r[s]} ref={r[c]!r} age_mo={r['agemons']} ht={r['HEIGHT']} meas={r['measure']}")
        for _, r in na_r.head(5).iterrows():
            lines.append(f"     NA in ref id={int(r['id'])} SAS={r[s]} age_mo={r['agemons']} ht={r['HEIGHT']} clen={r['_CLENHEI']} meas={r['measure']}")
        for _, r in na_s.head(5).iterrows():
            lines.append(f"     NA in SAS id={int(r['id'])} ref={r[c]!r} age_mo={r['agemons']} ht={r['HEIGHT']} meas={r['measure']} oed={r['oedema']}")
    txt = "\n".join(lines)
    print(txt)
    open(os.path.join(HERE, "igrowup_check.txt"), "w").write(txt + "\n")


if __name__ == "__main__":
    main()
