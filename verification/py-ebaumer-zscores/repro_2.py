"""e-baumer/zscores @ c3462a5 -- B2: WFL/WFH use the nearest row of the 0.5 cm tables (argmin),
no interpolation; WHO publishes 0.1 cm LMS and interpolates.
B3: no range check -- lengths below 45 / above 110 (WFL) or outside 65-120 (WFH) are silently
scored on the end row instead of NA (WHO TR 2006 p.xviii; Anthro manual 1.1).
Run: adapters/py-ebaumer-zscores/.venv/bin/python verification/py-ebaumer-zscores/repro_2.py
Source: https://github.com/e-baumer/zscores/blob/c3462a5e4d8bbc93b94ec3b75bc16b20ba7dc503/zscore_finder.py#L84-L92 and #L182-L186
"""
from _common import zs, show
show("B2 boy 70.2 cm, 7.2 kg  WFL (row 70.0)", lambda: zs.z_score(gender=1, measure='wfl', weight=7.2, length=70.2), -2.028,
     "<- WHO MAM; library normal")
show("B3 boy 5 d, 44.0 cm, 1.9 kg  WFL", lambda: zs.z_score(gender=1, measure='wfl', weight=1.9, length=44.0), "NA",
     "<- scored on the 45 cm row")
show("B3 boy 130 cm, 25 kg  WFH", lambda: zs.z_score(gender=1, measure='wfh', weight=25.0, height=130.0), "NA",
     "<- scored on the 120 cm row")
