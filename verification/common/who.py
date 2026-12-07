#!/usr/bin/env python3
"""WHO-correct z-scores for single cases, from reference/who2006.py (WHO mode, full precision).

usage: reference/.venv/bin/python verification/common/who.py sex age_days weight_kg lenhei_cm [measure]
  sex 1/2; blank args as ''. Prints waz haz whz baz (exact and 2-dp).
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "reference"))
import who2006  # noqa: E402

def who(sex, age_days="", weight_kg="", lenhei_cm="", measure="", oedema="n"):
    z, det = who2006.compute(dict(sex=str(sex), age_days=str(age_days), weight_kg=str(weight_kg),
                                  lenhei_cm=str(lenhei_cm), measure=measure, oedema=oedema))
    return {k: (None if v is None else float(v)) for k, v in z.items()}, det

if __name__ == "__main__":
    a = sys.argv[1:] + [""] * 5
    z, det = who(*a[:5])
    for k in ("waz", "haz", "whz", "baz"):
        v = z[k]
        print(f"{k}: {'NA' if v is None else f'{v:.6f} (2dp {round(v, 2):.2f})'}")
    print("table:", det["whz_table"], "clenhei:", det["clenhei"])
