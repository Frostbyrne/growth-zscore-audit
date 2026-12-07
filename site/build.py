#!/usr/bin/env python3
"""Build docs/ (GitHub Pages) from analysis outputs + verification findings.

usage: python3 site/build.py
Reads analysis/out/cases_vs_who.json, analysis/out/survey_prev.json,
site/impls.json (hand-curated metadata + verified findings), writes docs/index.html + docs/data.json.
"""
import json, os, html, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda p: json.load(open(os.path.join(ROOT, p)))

cases = J("analysis/out/cases_vs_who.json")
surv = J("analysis/out/survey_prev.json")
meta = J("site/impls.json")
REPO = meta["_repo"]
CORE = ["waz", "haz", "whz", "baz"]


def agreement(name):
    imp = cases["impls"].get(name)
    if not imp:
        return None
    worst, flips, flips_u, sup = 0.0, 0, 0, []
    for ind in CORE:
        s = imp["ind"].get(ind, {})
        if not s.get("supported") or s.get("max_abs") is None:
            continue
        sup.append(ind)
        worst = max(worst, s["max_abs"])
        flips += s.get("flip_vs_both", 0)
        flips_u += s.get("flip_vs_both_untargeted", 0)
    sp = surv["impls"].get(name, {}).get("diff_children", {})
    surv_diff = sum(sp.get(k) or 0 for k in ["gam", "sam", "stunt", "uw"])
    if worst <= 1e-6:
        cls = "exact"
    elif flips == 0 and worst <= 0.0051:
        cls = "rounding"
    elif surv_diff > 0:
        cls = "major"      # misclassifies real survey children
    elif flips > 0:
        cls = "edge"       # wrong category only on synthetic edge cases
    else:
        cls = "consistent" # numeric differences only where WHO's own sources disagree
    return {"supported": sup, "max_abs": worst, "flips": flips, "flips_untargeted": flips_u, "survey_diff": surv_diff, "class": cls}


rows = []
for name, m in meta["impls"].items():
    if name.startswith("_"):
        continue
    sp = surv["impls"].get(name, {})
    rows.append({
        "id": name, **m,
        "agreement": agreement(name),
        "survey": {k: {"prev": sp.get("prev", {}).get(k), "diff": sp.get("diff_children", {}).get(k),
                       "missing": sp.get("missing_vs_ref", {}).get(k), "coverage": sp.get("coverage", {}).get(k)}
                   for k in ["gam", "sam", "stunt", "uw", "ow"]} if sp else None,
    })
ref = surv["impls"]["reference"]["prev"]
data = {"repo": REPO, "n_cases": cases["n_cases"], "n_survey": surv["n_children"],
        "ref_prev": ref, "rows": rows, "headline": meta.get("_headline", {})}
os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
json.dump(data, open(os.path.join(ROOT, "docs/data.json"), "w"), indent=1)
tpl = open(os.path.join(ROOT, "site/template.html")).read()
open(os.path.join(ROOT, "docs/index.html"), "w").write(tpl.replace("/*__DATA__*/null", json.dumps(data)))
open(os.path.join(ROOT, "docs/.nojekyll"), "w").write("")
print(f"wrote docs/index.html with {len(rows)} implementations")
