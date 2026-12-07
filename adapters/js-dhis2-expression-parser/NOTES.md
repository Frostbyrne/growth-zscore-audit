# js-dhis2-expression-parser — DHIS2 d2:zScoreWFA / d2:zScoreHFA / d2:zScoreWFH (current, LMS method)

- **Library**: `@dhis2/expression-parser` (Kotlin Multiplatform, compiled to JS; same Kotlin code ships to the JVM as
  Maven `org.hisp.dhis.lib.expression:expression-parser` and is used by `dhis2-rule-engine`, which runs program rules in
  the DHIS2 server (dhis2-core), the Android Capture app and the web Capture app ("kotlin rule engine")).
- **Version**: npm 1.7.0 (package-lock.json), git tag v1.7.0 = commit `81dd57b10fa68b9a4abf28e860a703d6af5c686a`
- **Source**: https://github.com/dhis2/expression-parser — `src/commonMain/kotlin/org/hisp/dhis/lib/expression/math/ZScore.kt`
- **License**: BSD-3-Clause. **Language**: Kotlin (run as JS on node).
- **Deployment**: `@dhis2/rule-engine` 3.10.0 bundles expression-parser 1.7.0 (not yet in any DHIS2 release); deployed
  LMS builds use 1.5.0–1.6.1 (same LMS math and tables, weaker input validation): DHIS2 2.41.11, 2.42.7(.1), 2.43.3, branch
  heads/master (rule-engine 3.8.5–3.9.1), Android Capture ≥ 3.5.0, web Capture ≥ 107.8.3 on servers ≥ 2.42. Full matrix:
  verification/DHIS2_DEPLOYMENT.md. DHIS2 is used by ministries of health in 70+ countries.
- **History**: the LMS method arrived in expression-parser v1.5.0 (PR #103, commit 003c480 2026-10-06; merge = tag v1.5.0 `c8a394b`, DHIS2-22201). v1.4.4 and
  earlier use a coarse SD-line interpolation — see `js-dhis2-expression-parser-legacy`.

## How we call it
Exactly as a program rule would: we build the expression string and evaluate it with
`new ExpressionJs(expr, ExpressionMode.RULE_ENGINE_ACTION).evaluate(...)`.

Documented signature (DHIS2 docs, "Configure programs", function table):
- `d2:zScoreWFA(ageInMonths, weight, sex)` — "whole months, 0–120. A decimal age ... returns no result." weight kg.
- `d2:zScoreHFA(ageInMonths, height, sex)` — whole months 0–228, height cm.
- `d2:zScoreWFH(height, weight, sex)` — no age argument; height cm 45–120, interpolated between 0.1 cm rows.
- sex: `Male, MALE, male, ma, m, M, 0, false` = male; documented as "any other value means female" (but v1.7.0 code
  actually rejects codes outside an explicit female list — we pass `M`/`F`, both listed).
- Documented example: `d2:zScoreWFA( d2:monthsBetween(A{dateOfBirth}, V{event_date}), #{weight}, A{sex} )`

Input mapping:
- sex 1 → `'M'`, 2 → `'F'`.
- ageInMonths = `floor(age_days / 30.4375 + 1e-9)` (completed months, emulating `d2:monthsBetween`, which returns full months
  between two dates; we have no DOB so we use the WHO average month length).
- WFH: raw `lenhei_cm` passed; `measure` is ignored because the function has no measurement-type/age argument.
- oedema: not supported by the function (ignored).

## Indicators
waz, haz, whz only. **Unsupported**: baz, hcz, acz, tsz, ssz (blank).

## Quirks / oddities observed in code
- **Output rounded to 2 decimals** inside the library (`round(z*100)/100`). Columns are therefore 2-dp.
- **Monthly LMS tables only** for WFA/HFA (WHO monthly rows), no daily tables and no interpolation in age: a child aged
  N months + 29 days uses month N row. Fractional months are rejected (error → blank).
- WFA table extends to 120 months and HFA to 228 months (WHO 2007 reference rows), so no 0–60 restriction.
- **WFH switches length→height table purely on height: < 87.0 cm uses WFL, ≥ 87.0 cm uses WFH**, regardless of age or
  measurement position; no ±0.7 cm length/height adjustment. Heights between 86.9 and 87.0 extrapolate the WFL curve.
- Restricted application beyond ±3 SD (SD23 distance) is applied to all three functions, including HFA. This has **no
  effect** for HFA: every WHO length/height-for-age row has L = 1, for which the restricted formula equals the plain LMS z
  exactly (verified 2026-12-07, verification/js-dhis2-expression-parser).
- Errors (out-of-range age, non-whole month, height outside 45–120, non-positive measurement) → blank.
