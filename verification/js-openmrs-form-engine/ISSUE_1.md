# DRAFT — do not file automatically (search talk.openmrs.org by hand first)

**Target:** OpenMRS Jira, O3 project — https://openmrs.atlassian.net/browse/O3 (GitHub issues are disabled on openmrs
repos). Component: form engine.

**Title:** calcWeightForHeightZscore / calcHeightForAgeZscore return a rounded-down SD band but are documented as z-scores; WHO cut-offs written the usual way misclassify children

**Versions:** `@openmrs/esm-form-engine-lib` 5.0.0 (npm latest, 8f4fd267); also 5.0.1-pre.2830 (`next`, main 0a1f823f) and
O3 RefApp 3.8.0 (library 5.0.1-pre.2729).

`calculateZScoreFromRef`
([common-expression-helpers.ts L39–76](https://github.com/openmrs/openmrs-esm-form-engine-lib/blob/8f4fd2677aae1d8a8c522f710059b0f26b22d4bb/src/utils/common-expression-helpers.ts#L39-L76))
returns the label of the highest WHO SD line at or below the measurement — in effect `clamp(floor(z), -4, 4)`:
`"-2"` means −2 ≤ z < −1; `"2"` means 2 ≤ z < 3; `"-4"` means z < −3.

This is not documented: the docstrings say "Z-score as a string", the O3 docs "WHO-derived score string", the
OHRI/AMPATH docs "returns the zscore". Form authors therefore reasonably treat the value as a z-score.

**Minimal repro** (patient built the way `usePatientData` builds it):
```js
const h = new CommonExpressionHelpers(null, { birthDate: /* today − 365 d */, sex: 'M' }, [], {});
h.calcWeightForHeightZscore(75.0, 8.3)   // "-2"   WHO WHZ = −1.67 (normal)
h.calcWeightForHeightZscore(75.0, 12.0)  // "2"    WHO WHZ = +2.70 (overweight, > +2)
```
**Expected:** the WHO LMS z-score, WHZ = ((W/M)^L − 1)/(L·S), with WHO's restricted application beyond ±3 SD (WHO Child
Growth Standards, *Methods and development* (2006), ch. 7, pp. 301–304). Expected values from a reference implementation
validated against WHO's published tables, igrowup SAS output and WHO `anthro`.

**Impact**
- Strict lower cut-offs (`< -2`, `< -3`) happen to classify correctly.
- Upper cut-offs and `<=` comparisons are shifted down one band; a stored/displayed "z-score" is too low by up to 1
  (mean 0.42 on a real survey of 22,756 children).
- Production example: Ethiopia EMR content (`palladium-group/ethiopiaemr-openmrs-content` @85b76b2,
  `TSFP_Register_Children_6_to_59_Months.json` l.277) maps `<= 1` → "Normal", `<= 2` → "+1 to +2 risk of overweight",
  `<= 3` → "+2 to +3 overweight". WHZ +1.51 is labelled Normal, +2.70 "+1 to +2", +3.44 "+2 to +3"; on the survey data
  8.2 % of children land one category too low. The same content stores the value in a "Weight-for-length z-score" obs
  (e.g. SAM multichart).

**Suggested fix**
- Preferred: compute a true z-score from the WHO LMS tables (as WHO's `anthro` does); keep the band as a separate helper
  if needed.
- Minimum: document that the helper returns `floor(z)` clamped to [−4, 4] and give the correct idioms
  (`< -2`, `< -3`, `>= 2`, `>= 3`).

Related: please also release the O3-6083 fix (PR #852) — it is on main but not in npm `latest` 5.0.0 or RefApp 3.8.0,
where children aged 2–5 are still scored on the length table and anyone over 110 cm gets null.
