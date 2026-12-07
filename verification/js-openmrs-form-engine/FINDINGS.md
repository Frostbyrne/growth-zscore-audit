# js-openmrs-form-engine — verification findings

Library: `@openmrs/esm-form-engine-lib`; helpers `calcWeightForHeightZscore(height, weight)`,
`calcHeightForAgeZscore(height)`, `calcBMIForAgeZscore(height, weight)`.
Tested: **5.0.0** (npm latest; tag v5.0.0 = `8f4fd2677aae1d8a8c522f710059b0f26b22d4bb`) and **5.0.1-pre.2830** (npm `next`
= main incl. PR #852 / 0e0d6d8; main HEAD `0a1f823f6b8d8be959fa7a341e667571593ac86f`).
WHO values: `reference/who2006.py` via `verification/common/who.py`.

## Reproduce
```
cd verification/js-openmrs-form-engine && ./setup.sh
TZ=UTC node repro.js 5.0.0 ; TZ=UTC node repro.js 5.0.1-pre.2830      # output: repro.out
reference/.venv/bin/python verification/js-openmrs-form-engine/quantify.py   # from repo root; output: quantify.out
```
`setup.sh` downloads the npm tarballs (sha256-checked) and bundles the **unmodified** helper sources (no adapter code).
`repro.js` builds `CommonExpressionHelpers` with a patient shaped as the engine's `usePatientData()` builds it (FHIR
`birthDate` YYYY-MM-DD, sex 'M'/'F') and calls the helpers as a form expression does.
Note: repro labels RC3/RC4 are swapped relative to the root-cause numbers below (repro "RC4" = root cause RC3; repro
"RC3" = root cause RC4).

## Fairness
- **Return value:** docstrings say "Z-score as a string (e.g., '-2', '0', '1')"; O3 docs say "WHO-derived score string";
  OHRI/AMPATH docs say "returns the zscore". The actual value is the label of the highest WHO SD line ≤ the measurement,
  i.e. `clamp(floor(z), -4, 4)`. This is never documented. RC1 is therefore framed as **undocumented label semantics**, not
  as a numeric error; strict lower cut-offs (`< -2`, `< -3`) classify correctly and we say so.
- Adapter calls the library correctly (sex M/F as `usePatientData`, birthDate = now − age, cm/kg). No change made.
- **DROPPED:** floor(age) vs round-half-up day (survey: 216 HAZ labels, 102 class changes). Caused by synthetic fractional
  survey ages (e.g. 730.5 d); real ages come from dates and are whole days.
- Not counted: survey HAZ > 60 mo (420 rows; library correctly switches to WHO 2007, out of scope); BAZ null < 5 y
  (documented); no oedema input (form author's responsibility).

## Root causes
(cases = cases.csv, 26,122 rows; survey = survey.csv, 22,756 children; class changes vs exact WHO z)

| # | cause | sev | status | evidence |
|---|---|---|---|---|
| RC1 | Floor-SD-band label documented as "Z-score" ([common-expression-helpers.ts L39-76](https://github.com/openmrs/openmrs-esm-form-engine-lib/blob/8f4fd2677aae1d8a8c522f710059b0f26b22d4bb/src/utils/common-expression-helpers.ts#L39-L76)); all versions since 2023 incl. main | HIGH where forms apply WHO cut-offs with `<=`/upper bounds or read the stored value; MEDIUM otherwise | **NEW** → ISSUE_1.md | survey: mean \|label − z\| 0.42; cut-offs <−3/<−2/>2/>3: 294 children change class (232 overweight→normal, 62 obese→overweight); overweight 0.51 % vs WHO 1.47 %. Ethiopia EMR TSFP register expression (`palladium-group/ethiopiaemr-openmrs-content@85b76b2`, `TSFP_Register_Children_6_to_59_Months.json` l.277): 1,800 survey children (8.2 %) one category too low. cases: 1,624 (2,3]→normal; 1,437 >3→(2,3] |
| RC2 | WFL table (45–110 cm) used for every child < 5 y; null above 110 cm (zscore-service.ts L74-84; helpers L506-511 @v5.0.0) | HIGH | KNOWN [O3-6083](https://openmrs.atlassian.net/browse/O3-6083); FIXED on main ([PR #852](https://github.com/openmrs/openmrs-esm-form-engine-lib/pull/852), npm next 5.0.1-pre.2830; Jira fixVersion RefApp 3.9.0). **Not released**: npm latest 5.0.0 and RefApp 3.8.0 affected | survey: 2,293 labels differ; 220 class changes (186 MAM→normal, 34 SAM→MAM); 160 null (> 110 cm). cases: 327 class changes (168 SAM→MAM, 159 MAM→normal); 2,200 null |
| RC3 | Age = `new Date()` − birthDate, not the encounter/session date (helpers L500, L558; context has `sessionDate`, types/index.ts L14) | MEDIUM | **NEW** → ISSUE_2.md | not measurable on cases/survey (adapter evaluates "today" by construction) |
| RC4 | WFH null for ages 1826–1856 d (dayjs age < 5 y; zscore-service.ts L77/L80) while HFA goes to day 1856 | LOW | NEW (no draft) | cases 372 null; survey 0 |
| RC5 | No ±0.7 cm length/height standardisation (no position input) | LOW | NEW (no draft) | cases 46 HAZ + 11 WHZ class changes; survey 0 |
| RC6 | `toFixed(1)` snapping of height to a 0.1 cm row (L513-517) | LOW | – | cases 6 labels |
| RC7 | SD lines rounded to 3 dp move band edges slightly | LOW | inherent to SD-line method | cases 92 WHZ / 91 HAZ labels; survey 3 |
| hist. | `'-4'` (SAM label) returned outside 45–110 cm in ≤ 4.2.x (RefApp 3.7.1) | HIGH | FIXED 4.3.0 ([O3-6046](https://openmrs.atlassian.net/browse/O3-6046), PR #830) | – |
| hist. | Girls 5–17 scored on boys' HFA | – | FIXED ([O3-6045](https://openmrs.atlassian.net/browse/O3-6045), PR #834); out of scope | – |

### Repro cases (5.0.0)
| repro | input | library | WHO | consequence |
|---|---|---|---|---|
| RC1a | boy 365 d, 75.0 cm, 8.3 kg | "-2" | −1.67 | a `<= -2` rule fires for a normal child |
| RC1b | boy 365 d, 75.0 cm, 12.0 kg | "2" | +2.70 | overweight; `> 2` is false |
| RC1d/e/f | Ethiopia TSFP form expression | z 1.51 → "Normal"; 2.70 → "+1 to +2"; 3.44 → "+2 to +3" | | one category too low |
| RC2a | boy 1100 d, 95.0 cm standing, 12.0 kg | "-2" | −2.02 | MAM missed |
| RC2b | boy 1100 d, 95.0 cm standing, 11.1 kg | "-3" | −3.06 | **SAM → MAM** |
| RC2c | boy 1650 d, 112 cm, 19 kg | null | −0.14 | no result |
| RC3 (repro "RC4") | girl measured at 700 d, 80.0 cm, form entered 60 d later | "-3" | −1.74 | not stunted → stunted |
| RC4 (repro "RC3") | girl 1840 d, 100 cm, 13 kg | null | −1.79 (WHZ) | no result |
On `next`: RC2a/b/c → "-3", "-4", "-1", all = floor(WHO z).

## Deployment
- O3 RefApp **3.8.0** (tag 2026-10-20) pins `esm-form-engine-app` 13.0.1 → library `@next` → patient-chart v13.0.1
  yarn.lock resolves **5.0.1-pre.2729** (z-score code byte-identical to 5.0.0): RC1–RC7 are live.
- RefApp 3.7.1 → app 12.3.4 → library 4.2.2-pre.2449 (also has both historical bugs).
- RefApp main → next (5.0.1-pre.2830), includes the RC2 fix; Jira target RefApp 3.9.0.
- Real forms: Ethiopia national EMR content (`palladium-group/ethiopiaemr-openmrs-content@85b76b2`, 2026-11-30), ~20 forms
  (OTP, SAM multichart, TSFP/TFPR registers, nutrition screening, paediatric triage); also AMPATH Kenya POC forms, Liberia
  EMR, MSF/Madiro UVL-EMR. Library build per distribution not determined.
- The Angular form engine has its own copy, fixed via patient-chart PRs #3753/#3810 (out of scope).

## Prior reports
OpenMRS Jira (text ~ "zscore" / "z-score" / "calcWeightForHeightZscore" / "weight for height"): O3-2030, O3-6025, O3-6044,
O3-6045, O3-6046, O3-6048, O3-6083 — none covers RC1, RC3 or RC4. GitHub issues are disabled on openmrs repos; PR search
found nothing on RC1/RC3/RC4. talk.openmrs.org search API refused automated requests and web search found nothing —
**search the forum by hand before filing.**
