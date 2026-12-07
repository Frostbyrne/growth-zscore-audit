# js-dhis2-capture-rules-engine: verification findings

**Code under test:** DHIS2 Capture web app, JavaScript rules engine, `packages/rules-engine/src/d2Functions/zScoreFunctions.ts`
(`@dhis2/rules-engine-javascript` 107.9.10, not published to npm), capture-app commit
[`0bfdc5d6`](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/packages/rules-engine/src/d2Functions/zScoreFunctions.ts)
(2026-12-06), sha256 `2ccd5b2f…481e3`. The legacy AngularJS Tracker Capture app has the same code
(`d2-tracker/dhis2.angular.services.js` L1937–L2583 at tracker-capture-app tag
[2.41.10](https://github.com/dhis2/tracker-capture-app/blob/2.41.10/d2-tracker/dhis2.angular.services.js#L2513-L2583)).
All 546 table rows are identical, and so is the logic (checked programmatically).
The file has not changed since 2023-02-10 (commit 9b1a5238 moved it into the package; the TypeScript
conversion 1372447d renamed it .js → .ts with byte-identical content).

## Who runs this code (details in ../DHIS2_DEPLOYMENT.md, section "Capture web app")
* **Web Capture on any DHIS2 2.41.x server, including 2.41.11 (bundled Capture 107.9.1).** The Kotlin engine is enabled
  only when the server minor version is ≥ 42 ([support.ts L18](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/src/core_modules/capture-core-utils/featuresSupport/support.ts#L18),
  [rulesEngine.ts L44-L50](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/src/core_modules/capture-core/rules/rulesEngine.ts#L44-L50)).
  Capture's minimum is still 2.41 (`d2.config.js` `minDHIS2Version: '2.41'`). The same applies to 2.39 and 2.40 servers, which are now out of support.
* Web Capture on 2.42+ when the data-store key `capture/ruleEngine` is `{"version":"old"}` (undocumented override,
  [init.ts](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/src/components/AppLoader/init.ts)).
* Tracker Capture (AngularJS), bundled up to and including DHIS2 2.41 (`tracker-capture-app#2.41.10`).

## Root causes

Quantification: `quantify.py` emulates the library from the pinned file. The emulator reproduces
`results/` and `results-survey/` exactly: 0 mismatches in 3×26,120 case cells and 3×22,756 survey cells.
For each root cause the script then puts **only that deviation** into the WHO-correct computation and counts
changes of clinical category against exact WHO. Cut-offs are −3/−2 (WAZ, HAZ) and −3/−2/+2/+3 (WHZ).
cases.csv is deliberately dense near the cut-offs, so its flip counts are inflated. survey.csv
(22,756 real children) gives the realistic rates. Survey ages are whole months × 30.4375, which hides RC2 there.

| # | Root cause | Upstream lines | cases: flips / max\|Δz\| | survey: children reclassified | Severity | Status |
|---|---|---|---|---|---|---|
| RC1 | **WFA/HFA SD lines rounded to 0.1 kg / 0.1 cm**, then linear interpolation between SD lines. The linear SD-line interpolation alone is harmless (max \|Δz\| 0.029 WAZ, 0.000 HAZ, 0.019 WHZ, 0 flips). The rounding is not: survey weights are recorded to 0.1 kg, so a child whose weight equals a rounded line gets exactly −2.00 or −3.00 and drops out of the "< −2" or "< −3" category. | [L4–L133, L448–L575](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/packages/rules-engine/src/d2Functions/zScoreFunctions.ts#L70-L133), [L596–L616](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/packages/rules-engine/src/d2Functions/zScoreFunctions.ts#L596-L616) | WAZ 158 / 0.51; HAZ 130 / 0.66 | **WAZ 230** (all underweight → not underweight); HAZ 168 | HIGH | KNOWN for the Kotlin engine ([DHIS2-22201](https://dhis2.atlassian.net/browse/DHIS2-22201), fixed by switching to LMS in rule-engine ≥ 3.8.5 / Capture ≥ 107.8.3). **Not fixed in this JS engine** → NEW deployment gap, ISSUE_1 |
| RC2 | **Monthly rows, completed month (no daily tables)**. Documented input is `d2:monthsBetween` (whole months), so a child at N months + 29 days is compared with the N-month reference. The z is biased upwards, most in early infancy. | [L618–L636](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/packages/rules-engine/src/d2Functions/zScoreFunctions.ts#L618-L636) | WAZ 562 / 4.47; HAZ 728 / 2.65 | 0 (survey ages are whole months) | HIGH | KNOWN, open: [DHIS2-22321](https://dhis2.atlassian.net/browse/DHIS2-22321) (written for the Kotlin engine; the JS engine behaves the same) |
| RC3 | **WFL/WFH table chosen by height (< 87 cm WFL, ≥ 87 cm WFH), not by age; no ±0.7 cm length/height standardisation.** Stunted children ≥ 2 y are scored on the length table. | WFH map rows < 87 come from `wfl_*_z_exp`: [L134–L136](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/packages/rules-engine/src/d2Functions/zScoreFunctions.ts#L134-L136), [L221–L222](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/packages/rules-engine/src/d2Functions/zScoreFunctions.ts#L221-L222) | WHZ 423 / 1.06 | **WHZ 124** (70 MAM→normal, 15 SAM→MAM, 30 normal→overweight, 8 overweight→obese, 1 other) | HIGH | KNOWN, open: [DHIS2-22323](https://dhis2.atlassian.net/browse/DHIS2-22323) (DHIS2 calls 87 cm the documented default; WHO uses age when it is known) |
| RC4 | **Height rounded to the nearest 0.5 cm** (`Math.round(h*2)/2`), no interpolation between rows. Error in both directions. | [L638–L646](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/packages/rules-engine/src/d2Functions/zScoreFunctions.ts#L638-L646) | WHZ 460 / 0.34 | **WHZ 96** (42 MAM→normal, 30 normal→MAM, 9 MAM→SAM, 4 SAM→MAM, 7 normal→overweight, 4 other) | HIGH | KNOWN for Kotlin ([DHIS2-22201](https://dhis2.atlassian.net/browse/DHIS2-22201); the current docs describe it as old behaviour). Not fixed in JS → ISSUE_1 |
| RC5 | **Beyond ±3 SD it returns the constant ±3.5** (no WHO restricted application). Classification at −3/−2/+2/+3 is unchanged, but severity is lost. WHO's implausibility flags (\|WHZ\| > 5, WAZ < −6 or > 5, \|HAZ\| > 6) can never fire, so data-entry errors are counted as real severe cases. | [L599–L600](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/packages/rules-engine/src/d2Functions/zScoreFunctions.ts#L599-L600) | max \|Δz\| WAZ 16.3, HAZ 27.6, WHZ 19.6; 0 flips | 91 WHZ, 188 WAZ, 265 HAZ WHO-flagged records get ±3.5 and enter the numerators. **Survey SAM prevalence 2.40 % vs 2.14 % WHO** (mainly the 72 children with WHO WHZ < −5) | MEDIUM | KNOWN: [ANDROAPP-5063](https://dhis2.atlassian.net/browse/ANDROAPP-5063) (2022, answered "not a bug"); [CoP 71052](https://community.dhis2.org/t/71052) (2026-03); fixed in Kotlin ≥ 3.8.5; not in JS → ISSUE_1 |
| RC6 | **Empty inputs give a value**: an empty or 0 weight/height → −3.5; an unknown or empty sex code → female table (only `Male, MALE, male, ma, m, M, 0, false` count as male; e.g. an option set coded `1`/`2` puts every boy on the girls' table). | [L1](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/packages/rules-engine/src/d2Functions/zScoreFunctions.ts#L1), [L599](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/packages/rules-engine/src/d2Functions/zScoreFunctions.ts#L599), [L620–L624](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/packages/rules-engine/src/d2Functions/zScoreFunctions.ts#L618-L626) | n/a (our inputs are complete) | n/a | MEDIUM (documented: "check all inputs with d2:hasValue") | KNOWN, open: [DHIS2-22320](https://dhis2.atlassian.net/browse/DHIS2-22320) (reproduced on 2.41.10) |
| RC7 | Output rounded to 2 dp with `toFixed(2)`, on the binary value. | L615 | 2-dp rounding alone: 138/154/280 flips vs exact WHO (cases) | 27/44/19 | LOW: WHO software also rounds to 2 dp; not a defect | by design |
| — | No oedema input (WHO: weight-based z = NA with oedema). The function has no such argument, so rules must handle oedema themselves. | — | — | 38 survey WAZ values where WHO gives NA | LOW | by design |

**Whole library vs WHO.**

| | WAZ | HAZ | WHZ |
|---|---|---|---|
| cases.csv flips vs exact WHO (vs exact *and* 2-dp WHO); from analysis/out/cases_vs_who.json, whose WHZ bins also include +1 | 623 (494) | 796 (644) | 947 (765) |
| survey children reclassified | 326 | 217 | 206 |

Survey prevalence, library vs WHO (analysis/out/survey_prev.json):

| | library | WHO |
|---|---|---|
| underweight | 22.01 % | 23.08 % |
| stunting | 37.14 % | 37.66 % |
| GAM | 8.29 % | 8.38 % |
| SAM | 2.40 % | 2.14 % |
| overweight | 1.72 % | 1.47 % |

Survey WHZ reclassifications: 17 children are SAM by WHO and not SAM by the library, 4 the other way;
111 are MAM by WHO and normal by the library.

## Minimal repros (call the upstream file directly)

`lib.mjs` downloads `zScoreFunctions.ts` at commit 0bfdc5d6 from GitHub (sha256-checked) and imports it unchanged.

    node verification/js-dhis2-capture-rules-engine/repro.mjs        # library outputs + WHO values + source links
    bash verification/js-dhis2-capture-rules-engine/repro_who.sh     # recompute the WHO values with reference/who2006.py
    bash verification/js-dhis2-capture-rules-engine/deploy_repro.sh  # JS engine vs server 2.41.11 engine vs Capture-in-2.42.7 engine
    python3 verification/js-dhis2-capture-rules-engine/quantify.py   # attribution table above (~2 min)

| RC | Input | Call | Library | WHO (exact) | Clinical consequence |
|---|---|---|---|---|---|
| RC1 | boy, 274 d (9 mo), 7.1 kg | `d2:zScoreWFA(9, 7.1, 'M')` | −2.00 | −2.06 (−2.0572) | underweight child reported as not underweight. Table row 9 has −2 SD = 7.1; WHO's value is 7.145 |
| RC2 | boy, 60 d (DOB 2026-07-01, visit 2026-08-30 → `d2:monthsBetween` = 1), 3.7 kg | `d2:zScoreWFA(1, 3.7, 'M')` | −1.40 | −3.12 (−3.1199) | severely underweight infant reported as normal |
| RC3 | boy, 761 d (25 mo), standing 77.5 cm, 7.9 kg | `d2:zScoreWFH(77.5, 7.9, 'M')` | −2.94 | −3.10 (−3.1039) | SAM child classified MAM (scored on the weight-for-length table) |
| RC4 | girl, 548 d (18 mo), 74.3 cm, 7.0 kg | `d2:zScoreWFH(74.3, 7.0, 'F')` | −3.5 | −2.95 (−2.9502) | MAM child classified SAM (scored at 74.5 cm) |
| RC5 | boy, 396 d, 75.0 cm, 6.6 kg / 4.0 kg | `d2:zScoreWFH(75, 6.6, 'M')` / `(75, 4.0, 'M')` | −3.5 / −3.5 | −4.47 / −8.79 | severity lost; an implausible record (WHO flags \|WHZ\| > 5) looks like a genuine SAM child |
| RC6 | weight empty | `d2:zScoreWFA(12, '', 'M')` | −3.5 | no result | missing weight saved as a SAM-range z-score |

## Fairness check (our adapter vs the documented API)
* **Age argument.** The DHIS2 docs (current and pre-Oct-2026) define `ageInMonths` as whole months. The documented
  example is `d2:zScoreWFA( d2:monthsBetween(A{dateOfBirth}, V{event_date}), … )`, and `d2:monthsBetween` returns
  completed months. The adapter passes `floor(age_days/30.4375)`. `Math.round` (L625, L635) is a no-op on whole
  months. A user passing fractional months would get the nearest month instead, which is better than completed
  months. That is not the documented usage, so we keep completed months. RC2 is shown with real calendar dates
  so that the calendar-month vs 30.4375-day approximation does not matter.
* **Heights.** No DHIS2 doc tells users to pre-round heights. The JS engine rounds internally to 0.5 cm, so passing
  the raw cm value (as the adapter does) is what a program rule does.
* **Sex.** `'M'` and `'F'` are listed codes. Units are kg and cm, as documented.
* **WFH.** The function has no age or position argument, so the measured value is passed. RC3 is measured on
  survey.csv (blank measure), where WHO also applies no 0.7 cm adjustment, so the 124 survey flips come purely
  from table selection.
* **Rounding.** The library rounds to 2 dp. Flips are also reported against 2-dp-rounded WHO; RC1–RC4 hold against both.
* **Result:** no adapter error found. No adapter change was made and no re-run was needed (the emulator already
  matches results/ and results-survey/ cell for cell).

## Prior reports searched
* GitHub: issues are disabled on dhis2/capture-app; PR search found only #704 (2019, adding the functions) and #4788
  (2026-10-15, bumping the *Kotlin* rule-engine to 3.8.5 for DHIS2-22201; the JS file is untouched).
* DHIS2 Jira (REST `search/jql`, text ~ "zScore" / "z-score" / "zScoreWFH" / "rules-engine-javascript" / "kotlinRuleEngine"):
  DHIS2-22201 (Done), DHIS2-22320/22321/22323/22324/22311 (open), DHIS2-22322 (epic, in development), ANDROAPP-5063, DHIS2-7833, DHIS2-8120.
  None of them mentions that the Capture web app on 2.41 keeps the JS engine.
* community.dhis2.org: [76679](https://community.dhis2.org/t/76679) (2026-09-09; 2.40/2.41 vs 2.42 Capture differ; DHIS2 PM
  confirms "2.42 using a different rule engine in Capture than 2.40/2.41"), [77159](https://community.dhis2.org/t/77159)
  (origin of DHIS2-22201), [77684](https://community.dhis2.org/t/77684) (2026-10-22 announcement: fix "coming in 41.11",
  "Capture Web 107.8.3 and later"), [50435](https://community.dhis2.org/t/50435), [71052](https://community.dhis2.org/t/71052).

## Status summary
* RC1, RC4, RC5: fixed in the Kotlin engine, **still live in this JS engine**. The docs and the 2026-10-22
  announcement imply that DHIS2 2.41.11 and Capture ≥ 107.8.3 are fixed. On a 2.41.11 server the web Capture app
  (bundled 107.9.1, or the latest 107.9.10) still runs this code, while the 2.41.11 server runs rule-engine 3.8.7 (LMS).
  The two disagree on the same event (deploy_repro.sh). **NEW → ISSUE_1.md.**
* DHIS2 2.42.7 / 2.42.7.1 bundle Capture **107.8.1**, which contains rule-engine 3.8.2 (the pre-fix SD-line
  Kotlin engine). The docs say the fix is in 2.42.7. **NEW → ISSUE_2.md.** This is a Capture-bundle fact;
  the Kotlin-engine fork may report the same thing from the core side.
* RC2, RC3, RC6: KNOWN, open tickets. Those tickets should state that the JS engine needs the same change.
