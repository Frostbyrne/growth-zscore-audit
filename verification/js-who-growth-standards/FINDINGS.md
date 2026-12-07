# js-who-growth-standards — verification findings

**Library:** `who-growth-standards` 1.0.1 (npm, published 2026-08-20; MIT), Sunny Seed / Roman Koropets.
**Source:** https://github.com/SunnySeedApp/who-growth-standards. There are no git tags; 1.0.1 corresponds to HEAD
`8cc45a659fc1921488912aef02e058c2c59a0e0d`, and `src/` at that commit matches `dist/` in the tarball.
**Repo status:** active, not archived, 1 star, 0 issues ever, last commit 2026-08-20.
**Reach:** npm **4,251 downloads in the last month** (api.npmjs.org, 2026-11-07..12-06).

## Fairness check and adapter correction
The README quick start is `weightForAge(w, {sex, ageDays})`, `heightForAge`, `headCircumferenceForAge`,
`bmiForAge(bmi(w,h), …)`, `weightForLength(w, l, sex)` / `weightForHeight(w, h, sex)`. The README says these are for
"under 2 years, measured lying down" and "2 years and over, measured standing" respectively. Fractional days are
explicitly invited ("it does matter for the fractional days … real applications pass in").

**Adapter corrected (2026-12-07).** The old adapter chose WFL/WFH by `measure` first and otherwise by `age_days < 731` on
the *unrounded* age. It therefore sent children aged exactly 24.0 months (730.5 d) to `weightForLength`, although the
README's rule ("2 years and over") and WHO (round to day 731) both say height. That artefact produced **all 21 GAM / 4 SAM
survey flips** previously attributed to this library (old WHZ: 39 category flips; new: 0).
- The adapter now chooses by age rounded half up (< 731 → `weightForLength`), falls back to `measure` when age is unknown,
  and uses WHO's 87 cm rule when both are unknown.
- `results/` and `results-survey/` were re-run.
- That GAM/SAM finding is **dropped**.

## Attribution method
`attrib.mjs` re-runs the library through its own exported `lookupLms`/`lmsToZScore`/`getTable` and switches on the WHO
rules one at a time: (a) round age to a whole day; (b) restricted ±3 SD rule; (c) ±0.7 cm position adjustment.
- With no rule switched on, the output is byte-identical to the adapter on cases and survey.
- With (a)+(b)+(c) on, it matches the reference to < 1e-10 on every value the reference produces.

So the causes below are complete (plus unsupported features).

| # | Root cause | Where | cases.csv | survey.csv (22,756) | Severity |
|---|---|---|---|---|---|
| WG1 | **Fractional ages are interpolated between daily LMS rows instead of being looked up at the nearest whole day (half up, WHO).** This is mostly harmless (≤ 0.05 z), except at **730.5 d = exactly 24.0 months**. There it blends day 730 (the *length*-based median) with day 731 (the *height*-based median, ~0.7 cm lower), giving a median that belongs to neither standard. It also throws for 1856 < age < 1856.5 d, which WHO rounds to 1856. | [src/lms.ts L108–145](https://github.com/SunnySeedApp/who-growth-standards/blob/8cc45a659fc1921488912aef02e058c2c59a0e0d/src/lms.ts#L108-L145), via `evaluate` [src/index.ts L73–93](https://github.com/SunnySeedApp/who-growth-standards/blob/8cc45a659fc1921488912aef02e058c2c59a0e0d/src/index.ts#L73-L93) | HAZ max 0.37 at 730.5 d; HCZ ≤ 0.046; 22 values NA per indicator (1856.x d); 2 WAZ, 2 HAZ, 3 BAZ category flips | HAZ 20,833 values off (max 0.11). **35 stunting and 14 severe-stunting flips**, 32 of the flip events at 730.5 d. **Stunting 37.77% vs WHO 37.66%**. BAZ 11 flips across −2 | **HIGH** when fractional ages are passed, as the README invites |
| WG2 | **No WHO restricted application beyond ±3 SD** for weight-for-age, weight-for-length/height and BMI-for-age; plain LMS (Box-Cox) is used for everything. No category changes at −3/−2/+2/+3 (both formulas cross ±3 at the same point), but z beyond ±3 is wrong by up to 10 units, so WHO's plausibility flags (\|WHZ\| > 5, WAZ < −6 / > 5) drop different children | [src/lms.ts L17–22](https://github.com/SunnySeedApp/who-growth-standards/blob/8cc45a659fc1921488912aef02e058c2c59a0e0d/src/lms.ts#L17-L22), [src/index.ts L73–93](https://github.com/SunnySeedApp/who-growth-standards/blob/8cc45a659fc1921488912aef02e058c2c59a0e0d/src/index.ts#L73-L93) | after removing WG1: WAZ 10,163 / WHZ ≈11,200 / BAZ ≈12,300 values beyond ±3 differ; max 10.0 (WAZ), 16.6 (WHZ), 12.3 (BAZ) | 1,667 WAZ, 599 WHZ, 670 BAZ values differ (max 8.8). With WHO flag exclusion: **15 children dropped from WHZ prevalence** (SAM 2.08% vs 2.14%, GAM 8.32% vs 8.38%) and 40 from underweight (23.00% vs 23.08%) | **MEDIUM** (error ≫ 0.05 for realistic SAM/obese children; changes survey prevalence through flags) |
| WG3 | **No length↔height (±0.7 cm) standardisation and no position input**: `heightForAge`, `bmi()` and WFL/WFH take the value "at face value". This is **documented** (README "Scope and limits": "The library takes measurements at face value"; "Use weightForLength and weightForHeight accordingly") | [src/index.ts L100–141](https://github.com/SunnySeedApp/who-growth-standards/blob/8cc45a659fc1921488912aef02e058c2c59a0e0d/src/index.ts#L100-L141) | 1,052 HAZ (max 0.37), 941 WHZ (max 1.06), 1,052 BAZ (max 0.88) on position-mismatch rows; 48 HAZ / 76 WHZ / 81 BAZ flips; 36 WHZ NA (e.g. 63.8 cm standing at 445 d is below the WFH range) | 0 (no position recorded) | LOW: documented design choice. Clinically HIGH for under-2s measured standing: 400 d boy, 71.6 cm standing → HAZ −2.25 (stunted) vs WHO −1.96 |
| WG4 | No oedema input (weight-based z returned for oedema); WFL/WFH take no age, so they are also produced for > 1856 d; ACFA/TSFA/SSFA not bundled (README) | — | 120 oedema + 80 age > 1856 extra WHZ; acz/tsz/ssz blank | 35–38 oedema children get WAZ/WHZ/BAZ | LOW (documented / out of scope) |

## Repros (run from repo root; `npm i who-growth-standards@1.0.1`, or the scripts fall back to the adapter's copy)

| repro | input | library | WHO reference |
|---|---|---|---|
| `node verification/js-who-growth-standards/repro_1.mjs` (WG1) | girl, ageDays 730.5 (24.0 mo), 79.5 cm | heightForAge −2.0350 (**stunted**) | −1.9306 (normal; day 731) |
| | boy 730.5 d, 81.1 cm | −2.0834 (stunted) | −1.9729 (normal) |
| `node verification/js-who-growth-standards/repro_2.mjs` (WG2) | boy 6.4 kg, 74.5 cm (791 d) | weightForHeight −5.1708 (WHO-flagged → excluded) | −4.8491 (SAM, kept) |
| | girl 50 d, 9.5 kg | weightForAge +5.3453 | +5.8262 |
| `node verification/js-who-growth-standards/repro_3.mjs` (WG3, documented) | boy 400 d, 71.6 cm standing | heightForAge −2.2524 (stunted) | −1.9648 (normal; +0.7 cm) |

`node verification/js-who-growth-standards/attrib.mjs cases/survey.csv /tmp/wgs/s` writes the cumulative counterfactuals
(`_asis`, `_round`, `_restrict`, `_adjust`). Score them with
`reference/.venv/bin/python verification/_tools/cmpfile.py cases/survey.csv results-survey/reference.csv /tmp/wgs/s_round.csv`.

## Clinical consequence
- **WG1:** a child recorded as "24 months" (common whenever ages come in months) is scored against a hybrid length/height
  median. HAZ is lowered by about 0.1 SD, which makes about 1 in 25 children at that age falsely "stunted" in the real survey.
- **WG2:** severe cases get the wrong z magnitude. Survey pipelines that apply WHO flags then exclude genuine SAM children
  (WHZ −4.85 reported as −5.17 → flagged).
- **WG3:** documented, but an under-2 measured standing is systematically 0.7 cm "short".

## Prior reports / status
The repo has had no issues at all. WG1 and WG2 are **NEW**, and drafts are in `ISSUE_1.md` (WG1) and `ISSUE_2.md` (WG2). WG3 and WG4 are documented, so there are no issues for them.
