# Draft issue 1 (not filed)

**Target:** DHIS2 Jira, project DHIS2 (https://dhis2.atlassian.net/jira/software/c/projects/DHIS2/issues),
components "[App] Capture" and "[API] Program rules". Suggested link: relates to DHIS2-22201, part of epic DHIS2-22322.

**Title:** Capture web app on DHIS2 2.41 still computes d2:zScoreWFA/HFA/WFH with the pre-DHIS2-22201 JavaScript implementation (SD lines, 0.5 cm rounding, ±3.5 cap)

## Summary
DHIS2-22201 was fixed by moving the Kotlin rule engine to the LMS method (rule-engine ≥ 3.8.5, Capture ≥ 107.8.3).
The Capture web app also contains a second, JavaScript rules engine, and the z-score code in it was not changed:
`packages/rules-engine/src/d2Functions/zScoreFunctions.ts`. Capture uses that engine whenever the server is 2.41
or older, and on newer servers when the data-store key `capture/ruleEngine` is `{"version":"old"}`:

* [support.ts L18](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/src/core_modules/capture-core-utils/featuresSupport/support.ts#L18): `kotlinRuleEngine: 42`
* [rulesEngine.ts L44-L50](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/src/core_modules/capture-core/rules/rulesEngine.ts#L44-L50)

So on a DHIS2 **2.41.11** server, which bundles Capture 107.9.1 (`apps-to-bundle.json` at tag 2.41.11), and also with the latest Capture 107.9.10
from App Hub, web data entry still gets the old results.

Two things make this worse:
* The user docs ("In earlier versions (DHIS2 before 2.41.11, 2.42.7, and 2.43.3, the Capture app before 107.8.3 …)")
  and the CoP announcement (community.dhis2.org/t/77684) tell 2.41 users that updating to 2.41.11 fixes the results.
* The 2.41.11 **server** runs rule-engine 3.8.7 (`dhis-2/pom.xml`), which uses LMS. Server and web client therefore
  compute different values for the same event. The announcement itself warns that this mismatch can make the server
  reject the event.

Versions checked: capture-app master `0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d` (107.9.10, 2026-12-06), tags v107.9.1 and
v107.8.3; dhis2-core tag 2.41.11; @dhis2/rule-engine 3.8.7 from npm. The same algorithm and tables are in the AngularJS
Tracker Capture app (`d2-tracker/dhis2.angular.services.js`, tracker-capture-app 2.41.10, bundled up to 2.41).

## Minimal reproduction
`zScoreFunctions.ts` at the commit above, imported in Node unchanged, with the functions called directly:

| Call (as a program rule would make it) | Capture JS engine | rule-engine 3.8.7 (server 2.41.11) | WHO Anthro method (exact) |
|---|---|---|---|
| `d2:zScoreWFA(9, 7.1, 'M')`, boy 274 days | **−2.00** | −2.06 | −2.06 (−2.057) |
| `d2:zScoreWFH(74.3, 7.0, 'F')`, girl 18 months | **−3.5** | −2.95 | −2.95 (−2.950) |
| `d2:zScoreWFH(75, 6.6, 'M')` | **−3.5** | −4.47 | −4.47 (−4.473) |
| `d2:zScoreWFH(75, 4.0, 'M')` (implausible record) | **−3.5** | −8.79 | −8.79 (WHO flags \|WHZ\| > 5) |

WHO values: WHO Child Growth Standards 2006, LMS method with restricted application beyond ±3 SD
(WHO MGRS 2006, *Methods and development*, ch. 7 pp. 301–303). Linear interpolation between 0.1 cm rows of the
WFL/WFH tables, as in WHO igrowup and anthro.

## Causes in the JS file
1. WFA/HFA tables hold the WHO SD lines **rounded to 0.1 kg / 0.1 cm**
   ([L70-L133](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/packages/rules-engine/src/d2Functions/zScoreFunctions.ts#L70-L133)).
   Weights are also recorded to 0.1 kg, so many children fall exactly on a rounded line and get −2.00 or −3.00,
   which is outside "< −2" or "< −3". Example: boy, 9 months, 7.1 kg. Row 9 has −2 SD = 7.1; the WHO value is 7.145.
2. Height is rounded to the nearest 0.5 cm, with no interpolation
   ([L645](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/packages/rules-engine/src/d2Functions/zScoreFunctions.ts#L638-L646)).
3. Below −3 SD or above +3 SD it returns the constant ±3.5
   ([L599-L600](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/packages/rules-engine/src/d2Functions/zScoreFunctions.ts#L599-L600)).

## Impact (measured)
We applied this file to a real anthropometric survey of 22,756 children (ages in whole months, so cause 1 is not the
completed-month effect tracked in DHIS2-22321). Compared with the WHO method:
* 230 children are underweight by WHO but not by the function. Underweight prevalence is 22.0 % vs 23.1 %.
* 206 children have a different WHZ category, including 17 SAM → not SAM and 4 MAM → SAM. Causes 1–2 account for 96
  of them; the rest come from the 87 cm table rule, tracked in DHIS2-22323.
* 91 WHZ, 188 WAZ and 265 HAZ values that WHO software would flag as implausible get ±3.5 instead. SAM prevalence
  becomes 2.40 % instead of 2.14 %.

## Suggested fix
* Simplest: make the JS engine evaluate `zScoreWFA/HFA/WFH` with the same code as the Kotlin engine. Capture already
  depends on `@dhis2/rule-engine`, which bundles expression-parser with the LMS implementation. Alternatively, port
  the LMS tables and formula.
  Cover the JS engine with the same tests as expression-parser `ZScore*Test`.
* Until then, correct the docs and the CoP announcement: on 2.41 servers the web Capture app keeps the old results
  even after updating to 2.41.11 or Capture ≥ 107.8.3.
* Consider removing or documenting the `capture/ruleEngine = old` override, since it silently brings the old z-scores back on 2.42+.

Repro scripts: growth-audit `verification/js-dhis2-capture-rules-engine/{repro.mjs,deploy_repro.sh}`.
