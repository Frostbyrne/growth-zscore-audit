# js-cht-core: verification findings

Scope: the CHT `z-score(chart, sex, x, y)` XPath function used in Enketo app forms.

* Code: `webapp/src/ts/services/z-score.service.ts` (ZScoreService) and `webapp/src/js/enketo/medic-xpath-extensions.js`
  in https://github.com/medic/cht-core. Pinned commit `4f275112a5bb045194646ecc6dc9b2748ba26d1e` (master, 2026-12-01).
  The three relevant files are byte-identical in the latest release **5.3.3** (2026-11-02); sha256 values in
  `upstream.sha256`, checked against raw.githubusercontent.com.
* Tables are **not** shipped by CHT. Each deployer uploads a `zscore-charts` CouchDB doc. The docs
  ([building/forms/app.md, "z-score"](https://github.com/medic/cht-docs/blob/57c3ec066515b189c6e5f7f5954956ccac60047b/content/en/building/forms/app.md#z-score))
  point deployers to cht-core's converter `scripts/zscore-table-to-json.js`. Our adapter builds the doc the way that
  script does, from WHO's current expanded-table downloads.

## Root causes

"cases" means cases/cases.csv (26,122 synthetic rows, many of them placed deliberately near cut-offs or at extremes).
"survey" means cases/survey.csv (22,756 real children; measure blank; weight 0.1 kg, height 0.1 cm). Flip = a change
of class at −3/−2/+2/+3 compared with the exact WHO z. All numbers are after the adapter correction below.

| # | Root cause | Where | Severity | Status | Quantification |
|---|---|---|---|---|---|
| 1 | **The `weight-for-height` chart is WHO's weight-for-*length* table, applied at every age.** The converter builds `weight-for-height` from `wfl_kg_*_z_exp.txt`, keys 45.0–110.0 cm, and there is no WFH chart. `z-score()` takes no age argument, so it cannot switch tables at 731 days. A child ≥ 2 y measured standing is scored on the length table. WHO's WFH(h) equals WFL(h + 0.7) exactly (all 444 overlapping rows checked), so this amounts to dropping WHO's 0.7 cm length/height standardisation. Heights above 110 cm get no result. | tooling and docs: [zscore-table-to-json.js L30-L48](https://github.com/medic/cht-core/blob/4f275112a5bb045194646ecc6dc9b2748ba26d1e/scripts/zscore-table-to-json.js#L30-L48); function signature: [medic-xpath-extensions.js L208-L217](https://github.com/medic/cht-core/blob/4f275112a5bb045194646ecc6dc9b2748ba26d1e/webapp/src/js/enketo/medic-xpath-extensions.js#L208-L217) | **HIGH** (only when the deployment uses converter-style charts) | NEW | survey: children ≥ 2 y read on average +0.15 z too high. **34 WHO-SAM children score as not-SAM, and 186 WHZ < −2 children score ≥ −2** (GAM 7.85 % vs WHO 8.38 %, about 10 % of wasted children missed). 67 children wrongly scored WHZ > 2. 160 children > 110 cm get no WHZ. Every survey GAM/SAM disagreement except 1 comes from this cause. cases: 660 flips and 2,288 blanks among ≥ 2 y rows. |
| 2 | **A z-score of exactly 0 comes back as an empty string.** The wrapper does `if (!result) return XPR.string('')`, and `0` is falsy. A child on the median line looks "not computable". In XPath, `'' < -2` and `'' >= -2` are both false. | [medic-xpath-extensions.js L212-L215](https://github.com/medic/cht-core/blob/4f275112a5bb045194646ecc6dc9b2748ba26d1e/webapp/src/js/enketo/medic-xpath-extensions.js#L212-L215) (since 2018-05-03, commit 684b9d8f88) | LOW (realistic inputs, but rare: needs a weight/height exactly equal to a 3-dp median) | NEW | cases: 5 rows (3 WAZ, 1 HAZ, 1 WHZ). survey: 0. |
| 3 | **Clamped to [−4, +4].** Classification at ±2/±3 is unchanged. Values WHO would flag as implausible (WHZ \|z\| > 5, HAZ \|z\| > 6, WAZ < −6 or > 5) can never be detected, so a data-entry error looks like an ordinary severe case. | [z-score.service.ts L13-L14, L51-L70](https://github.com/medic/cht-core/blob/4f275112a5bb045194646ecc6dc9b2748ba26d1e/webapp/src/ts/services/z-score.service.ts#L51-L70) | MEDIUM by the rubric (numeric error > 0.05 for realistic inputs). No clinical-class change. | KNOWN as a design choice: maintainer explains the −4 floor in [forum t/1674](https://forum.communityhealthtoolkit.org/t/1674) (2022). Its effect on WHO flagging is not discussed anywhere. | survey: 544 WAZ, 1,277 HAZ and 197 WHZ values beyond ±4 are clamped. 188 / 265 / 91 of them are WHO-flagged and would be excluded by WHO, but CHT counts them. This accounts for most of the "+255/+265 missing_vs_ref" in survey_prev. |
| 4 | **SD-line interpolation instead of LMS, nearest row.** z is interpolated linearly between the 3-dp SD lines of the nearest key. There is no interpolation between 0.1 cm rows, and ties go to the lower key. | [z-score.service.ts L35-L70](https://github.com/medic/cht-core/blob/4f275112a5bb045194646ecc6dc9b2748ba26d1e/webapp/src/ts/services/z-score.service.ts#L35-L70) | LOW | by design ([#2915](https://github.com/medic/cht-core/issues/2915) asked for "z-scores increase/decrease linearly between neighboring SD values") | survey, after removing RC1 (two-chart config): max \|Δ\| WAZ 0.026, HAZ 0.0002, WHZ 0.017. The only flips (4 WAZ, 2 HAZ, 3 WHZ) are values within 0.0003 of a cut-off that land exactly on a 3-dp SD line. A 2-decimal length (68.95 cm) uses the 68.9 row: +0.008 z. |
| 5 | **No length/height (measure) input**, so a child < 2 y measured standing, or ≥ 2 y measured lying, gets no ±0.7 cm adjustment. | function design | LOW (a form author can adjust before the call; the docs don't mention it) | NEW (documentation gap) | cases (measure-mismatch rows): HAZ 78 flips (max 0.37 z), WHZ 62 flips (max 0.54). survey: not applicable (measure blank). |

Dropped as an adapter artefact: **"decimal age → nearest day with ties to the lower day"** (730.5 d scored on the day-730
length row instead of WHO's day 731 height row; 86 survey HAZ flips, 45 stunting disagreements). CHT forms pass whole
days, so this was not a CHT problem. See "Fairness" below.

## Repros (call the pinned upstream code directly; no adapter)

```
bash verification/js-cht-core/run_all.sh        # fetches the 3 pinned files (sha256-checked), runs all repros, prints WHO values
```

`cht.js` loads the unmodified `z-score.service.ts`, stripping TypeScript-only syntax and nothing else, and `require`s the
unmodified `medic-xpath-extensions.js`. Every call therefore goes through the real XPath `z-score` function. Chart rows
are copied verbatim from WHO expanded tables and cited in each script.

| Repro | Input | CHT output | WHO (reference/who2006.py) | Clinical consequence |
|---|---|---|---|---|
| `repro_1_wfh_uses_length_table.js` | boy 1096 d, standing 90.0 cm, 10.1 kg | −2.990 | **−3.158** | SAM child classified MAM, not referred for therapeutic feeding |
|  | boy 1096 d, 90.0 cm, 11.0 kg | −1.861 | −2.027 | wasted (MAM) child classified normal |
|  | boy 1096 d, 112.0 cm, 15.0 kg | `''` (no result) | −2.917 | MAM child gets no WHZ |
|  | same algorithm with the WHO WFH row | −3.158 / −2.028 | −3.158 / −2.027 | shows the error is in the chart |
| `repro_2_zero_returned_as_blank.js` | girl 9 d, 3.4 kg | service 0, XPath `{t:'str', v:''}` | +0.001 (0.00) | normal child stored with an empty z-score |
| `repro_3_clamped_to_plus_minus_4.js` | boy 1096 d, 90.0 cm, 8.0 kg / 70.0 cm / 125 cm | −4 / −4 (HAZ) / +4 (HAZ) | −5.79 / −7.04 / +7.80 | implausible measurements are not flaggable |
| `repro_4_sd_line_interpolation.js` | girl 1522 d, 24.1 kg; boy 300 d, 68.95 cm, 9.0 kg | 2.5295; 1.1455 | 2.5559; 1.1371 | none (≤ 0.03 z) |

Quantification scripts: `decompose.js` runs the pinned code with (A) converter charts and (B) converter charts plus a
WHO WFH chart chosen by age. `quantify.py` attributes the differences. From this directory:
`node decompose.js ../../cases/cases.csv ../../reference/out/cases_who.csv /tmp/c.json && node decompose.js ../../cases/survey.csv ../../results-survey/reference.csv /tmp/s.json && python3 quantify.py /tmp/c.json /tmp/s.json`
(needs the adapter's `node_modules/xlsx`; takes a few minutes).

## Fairness check

* **Tables come from the deployer.** We found **no public deployment config** containing a `zscore-charts` doc.
  GitHub code search for `zscore-charts`, `z-score('weight-for-height'` and chart JSON found only cht-core forks and tests.
  Two artefacts made by CHT themselves agree with our adapter on the WFH question:
  1. the converter script (weight-for-height from `wfl_kg_*` only, keys 45 + i/10, days for WFA/HFA);
  2. the original 2016 `doc.json` that CHT generated for the first deployment, attached to
     [#2915](https://github.com/medic/cht-core/issues/2915) (https://github.com/medic/medic-webapp/files/596992/doc.zip).
     Its `weight-for-height` chart is WFL 45.0–110.0, extended to 120.7 with WFH rows shifted by +0.7 cm. That is still
     a pure length scale for all ages: no 110 cm cut-off, but the same ≥ 2 y error as RC1.
  RC1 is therefore a tooling/documentation finding: "CHT's reference charts and converter use a length-only WFH
  chart". It is not a bug in the interpolation code. A deployer who uploads a separate WFH chart and selects it by age
  in the form avoids it (repro_1, last line). The issue draft is worded accordingly.
* **Keys are days.** The converter, the 2016 doc, and the e2e fixture all key WFA/HFA by day (0..1856). The docs never
  state the unit ("such as age"). One forum user built month-keyed charts ([t/2313](https://forum.communityhealthtoolkit.org/t/2313)),
  which works if the form also passes months. Passing months into a day-keyed doc would be catastrophic. This is
  included as a documentation suggestion in ISSUE_1, not as a finding.
* **Sex** `'male'` / `'female'` matches the demo form and the docs. y units (kg, cm) match.
* **Adapter correction made:** the adapter used to pass fractional `age_days` (survey ages are months × 30.4375) as the
  lookup key. CHT forms pass whole days (the documented example binds age as `type="integer"`; `cht:difference-in-days`
  returns integers). The adapter now passes `floor(age_days + 0.5)`, WHO's rounding. Re-ran
  `bash adapters/js-cht-core/run.sh cases/cases.csv results/js-cht-core.csv` and the survey equivalent into
  `results-survey/`. Changes: cases 238 WAZ and 238 HAZ cells; survey 1,877 WAZ and 1,821 HAZ cells. Survey stunting
  disagreements fell from 45 to 0 and WAZ flips from 9 to 7. WHZ is unchanged. **`analysis/out/*` has not been
  regenerated** (shared file; the coordinator should re-run compare.py / prevalence.py). The new CHT line is:
  `waz flip=50/7 na=3 | haz flip=90/52 na=1 | whz flip=960/842 na=2350` (cases);
  survey `gam 186+255, sam 35+255, stunt 0+265, uw 4+226, ow 68+255`.
* The adapter keeps mirroring the XPath wrapper's `0 → ''` (RC2). This is real behaviour, verified at the pinned commit
  L212-L215.

## Deployment

* Algorithm (nearest row, SD-line interpolation, ±4 clamp) is **unchanged since 2016-11-23**: medic-webapp
  `static/js/services/z-score.js`, commits 4f3dff6db5 and 89c5333c42, issue #2915, shipped in **CHT 2.9.0**. It was
  ported to TypeScript in 2021 (087abe59f7). The only later change is a constant rename (f13b849a88, 2026-04, 5.2.0).
* The XPath wrapper with `if (!result)` has been unchanged in substance since 684b9d8f88 (2018-05-03, 3.0.0).
* Present in every CHT release from 2.9 through **5.3.3** (latest, 2026-11-02) and in master.
* The converter script has been unchanged since 2016-11-21 (c239a54a1d), apart from lint changes and the doc-id constant.
* Use requires a deployer-uploaded `zscore-charts` doc. Known users per the forum include ICM (Philippines nutrition
  programme, t/1674) and the original 2016 nutrition project (medic-projects#810, private). How many deployments use the
  function today is not publicly known.

## Prior reports searched

GitHub `medic/cht-core` issues (z-score, zscore, weight-for-height); `medic` org-wide (z-score); CHT forum search
(z-score, zscore, weight for height, weight-for-length, zscore-table-to-json, z-score blank/empty). Related but not
covering any root cause: #2915 (feature), #4457, #4548, #4848 (loading bugs, fixed 2018), cht-docs #378/#868 (docs
links), cht-conf-test-harness #278 (z-score not supported in the harness), forum t/1674 (explains the ±4 floor),
forum t/2313 (BMI chart). **No prior report of RC1, RC2 or RC5.**

## Issue drafts

* `ISSUE_1.md`: RC1 (HIGH, NEW), with doc suggestions on units, measure and the ±4 clamp.
* `ISSUE_2.md`: RC2 (LOW, NEW). Optional; it is a one-line fix.
