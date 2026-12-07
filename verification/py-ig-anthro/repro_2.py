"""IG2 (LOW): WFL/WFH interpolation bracket uses math.floor(length*10 + 1)/10 in IEEE double
(IG_Anthro_AP.py L379-381 / L411-413) -- a transliteration of WHO anthro R's trunc(lenhei*10 + 1)
(growth-audit AMBIGUITIES.md A3). After the -0.7 cm adjustment 103.1 -> 102.39999999999999, the upper
row becomes 102.5 instead of 102.4, so the 102.5 cm LMS is used for a 102.4 cm child."""
from _load import run_anthro
r = run_anthro(760, 2, "l", 103.1, 12.27)
print("tool : adj_length", r["adj_length"], "zwfl", r["zwfl"], r["wfl_dx"])
print("WHO  : height 102.4 cm, whz -3.0049 (-3.00 rounded) -> MAM, not SAM")
