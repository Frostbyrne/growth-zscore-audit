"""cgmzscore 3.3.1 — corrupted LMS row in the bundled boys' weight-for-height table at 92.6 cm:
tables/wfh_boys_2_5_zscores.json has L=-0.929617736, M=13.6227442, S=0.076115636, but WHO's expanded table
(wfh-boys-zscore-expanded-tables.xlsx) has L=-0.3521, M=13.4937, S=0.08028 at 92.6 cm.
Every boy aged > 731 d measured at exactly 92.6 cm gets a WHZ ~0.1-0.4 too low (non-monotonic in height).
Run: adapters/py-cgmzscore/.venv/bin/python verification/py-cgmzscore/repro_3.py
"""
import json, os
from importlib.metadata import version
import cgmzscore
from cgmzscore.src.main import z_score_wfh
assert version("cgmzscore") == "3.3.1"
tab = json.load(open(os.path.join(os.path.dirname(cgmzscore.__file__), "tables", "wfh_boys_2_5_zscores.json")))
print("bundled row 92.6:", [r for r in tab if r["Height"] in ("92.6", 92.6)][0])
for h in ("92.5", "92.6", "92.7"):
    print(f"boy 1035 d, 11.7 kg, {h} cm: WHZ =", z_score_wfh(weight="11.7", age_in_days="1035", sex="M", height=h))
print("WHO (reference): 92.6 cm -> WHZ -1.82 (normal); library gives -2.15 (moderate wasting)")
