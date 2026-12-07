"""IG1: bilateral oedema suppresses WFL/WFH and BMI but NOT weight-for-age.
IG_Anthro_AP.py L589-597 computes zwei unconditionally; only L600 'if(not od == 'y')' guards WFL and BMI.
WHO: with oedema all weight-based indicators (WFA, WFL/H, BMI) are not computed (WHO Anthro manual
s3.2.2 p.8 'the software discards the weight value'; igrowup SAS l.930-937 sets _ZWEI _ZWFL _ZBMI missing;
anthro R). Run: python repro_1.py (needs pandas; clones the repo at 54c8627 to $TMP)."""
from _load import run_anthro
r = run_anthro(400, 1, "l", 75.0, 7.0, od="y")
print("tool :", {k: r.get(k) for k in ("zlen", "zwei", "weight_dx", "zwfl", "zbmi")})
print("WHO  : zwei NA, zwfl NA, zbmi NA")
