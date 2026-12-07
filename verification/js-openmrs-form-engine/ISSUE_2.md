# DRAFT — do not file automatically

**Target:** OpenMRS Jira, O3 project — https://openmrs.atlassian.net/browse/O3 (form engine).

**Title:** Z-score helpers compute the child's age at today's date instead of the encounter date, so retrospective entries get the wrong z-score

**Versions:** `@openmrs/esm-form-engine-lib` 5.0.0 and main (0a1f823f).

`calcWeightForHeightZscore` and `calcHeightForAgeZscore` pick the WHO reference row using `getAge(birthDate, new Date())`
([L500](https://github.com/openmrs/openmrs-esm-form-engine-lib/blob/8f4fd2677aae1d8a8c522f710059b0f26b22d4bb/src/utils/common-expression-helpers.ts#L500),
[L558](https://github.com/openmrs/openmrs-esm-form-engine-lib/blob/8f4fd2677aae1d8a8c522f710059b0f26b22d4bb/src/utils/common-expression-helpers.ts#L558)).
The form context already carries `sessionDate`
([types/index.ts L14](https://github.com/openmrs/openmrs-esm-form-engine-lib/blob/8f4fd2677aae1d8a8c522f710059b0f26b22d4bb/src/types/index.ts#L14)),
but the helpers don't use it. A form filled retrospectively (back-entry of paper registers, editing a past encounter) is
scored at the child's age on the day of data entry, not the day of measurement.

**Repro:** girl measured at 80.0 cm length at 700 days; form entered 60 days later (she is now 760 days old):
`calcHeightForAgeZscore(80.0)` → `"-3"` (stunted). WHO length-for-age at 700 days: z = −1.74 (not stunted).
On main, the delay can also switch the child between the weight-for-length and weight-for-height tables at age 2.

**Expected:** age at the encounter/session date — WHO defines age as date of visit − date of birth (WHO Anthro manual §3.2.1).

**Suggested fix:** pass the session/encounter date into `CommonExpressionHelpers` and use it instead of `new Date()` in the
z-score helpers.
