# DRAFT — do not file automatically

**Title:** `d2:zScoreHFA` (and `d2:zScoreWFH`): no way to apply WHO's 0.7 cm length/height conversion, and the docs don't mention it

**Target:** DHIS2 Jira, project DHIS2 — https://dhis2.atlassian.net/jira/software/c/projects/DHIS2/issues — component
"Rule engine". Link to epic DHIS2-22322; relates to DHIS2-22323. (Alternatively first raise in CoP thread
https://community.dhis2.org/t/77684.)

**Versions:** `@dhis2/expression-parser` 1.5.0–1.7.0 (dhis2-rule-engine 3.8.5–3.10.0; DHIS2 2.41.11, 2.42.7, 2.43.3;
Android Capture ≥ 3.5; web Capture ≥ 107.8.3 on 2.42+).

**Problem**

Thank you for the LMS rewrite in DHIS2-22201 — the z-score arithmetic now matches WHO exactly. One remaining gap:

`d2:zScoreHFA(ageInMonths, height, sex)` uses the length-for-age table below 24 months and height-for-age from 24 months,
but has no argument for how the child was measured. WHO Anthro, the WHO igrowup macros and the WHO `anthro` R package
convert the measurement when the position does not match the age: +0.7 cm when a child under 24 months (< 731 days) is
measured standing, −0.7 cm when a child aged 24 months or more is measured lying (WHO MGRS *Methods and development*
(2006) §3.1 p.13; WHO Anthro manual §3.2.3 pp.8–9: the software "uses that converted value for deriving all relevant
indicator results"). DHIS2 neither applies the conversion nor tells implementers to do it before calling the function.
Children measured in the "wrong" position — routine where no length board is available — get a HAZ off by up to 0.37 z.

**Minimal repro** (program-rule expression, `ExpressionMode.RULE_ENGINE_ACTION`, expression-parser 1.7.0):
```
d2:zScoreHFA(12, 70.4, 'M')   ->  -2.25
```
A 12.0-month-old boy measured standing at 70.4 cm.
- **Expected (WHO Anthro):** length = 70.4 + 0.7 = 71.1 cm → HAZ = **−1.95** (not stunted).
- **Actual:** −2.25 (stunted).

**Impact:** on a 26,122-case test set, 26 HAZ classifications (stunted / not / severely stunted) differ from WHO for this
reason alone; maximum error 0.375 z (at birth). For WFH the same question is part of DHIS2-22323.

**Suggested fix (any of)**
1. **Docs:** add to `d2:zScoreHFA`/`d2:zScoreWFH`: "If a child under 24 months was measured standing, add 0.7 cm; if a child
   of 24 months or more was measured lying, subtract 0.7 cm before calling the function", with an example expression
   using a measurement-position data element.
2. **Code:** optional 4th argument (`'length'`/`'height'` or `'l'`/`'h'`) applying the conversion as WHO Anthro does;
   current behaviour when absent.
3. Design together with DHIS2-22321 (age in days) and DHIS2-22323 (table selection by age/position) so the three
   functions share one age/position model.

Reference values from a high-precision WHO 2006 implementation validated against WHO's published SD tables, igrowup SAS
output and WHO `anthro` 1.1.0. Repro script: `verification/js-dhis2-expression-parser/repro_3_no_length_height_adjustment.sh`.
