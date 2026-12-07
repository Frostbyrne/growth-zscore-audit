# js-jsgrowup2 — verification findings

Library: **jsgrowup2 1.0.8** (npm, 2026-09-16; MIT; SPOON Foundation, author Jon Baldivieso),
https://github.com/spoon-foundation/jsgrowup2 at `5b549263c7185a5029c5784a5d7afcebed5e8674` (tag v1.0.8; npm dist
matches src). Not archived, last commit 2026-09-16, 1 star, 1 open issue (unrelated: import assertions).
Reach: npm **81 downloads/last month, 1,128/last year** (api.npmjs.org, 2026-12-07). TypeScript port of
pygrowup2 (same author), so it shares pygrowup2's design. For causes inherited from the original ewheeler/pygrowup
see ../_shared/pygrowup-family.md.

Severity: HIGH = can change a clinical classification for realistic inputs; MEDIUM = numeric error > 0.05 z or
missing results for realistic inputs; LOW = edge / documented. Output is a 2-dp string (`toFixed(2)`), judged against
`--round2`.

## Fairness check and adapter correction
README: "See demo for an example of usage". `dist/demo.js` builds `new Observation(sex, { ageInDays })` and calls
`lengthOrHeightForAge(length)` **without** `recumbent` for a 21-day-old, plus `weightForAge`, `weightForLength`.
The adapter follows the demo (blank measure → no `recumbent`; l/h → true/false; BMI from raw values).
**Corrected:** the WFL/WFH choice. The adapter used to pick the table from `measure` when it was given, and always
WFL when age was unknown and measure blank. The library's JSDoc gives weightForLength for "birth to 2 years" and
weightForHeight for "2 to 5 years", so the adapter now selects by age when age is known, using the age rounded half-up
to the nearest day as in the WHO rule (730.5 d → day 731 → WFH), else measure, else the WHO 87 cm rule. Reran cases
and survey: cases WHZ blanks 1520 → 1309, `noage` WHZ differences 32 → 0, survey GAM/SAM flips 21/4 → 0 (they came
from sending the 722 children aged 730.5 d to WFL). The findings below use the corrected results. (The earlier `noage` differences were an adapter artefact
and are dropped.)

## Root causes

| # | Root cause | Severity | Status | Evidence |
|---|---|---|---|---|
| 1 | `lengthOrHeightForAge(measurement, recumbent = false)`: the default assumes **standing**, so any length passed without the flag for a child < 731 d gets **+0.7 cm**. The package's own demo does this for a 21-day-old (55.1 cm girl: 1.73 vs 1.37 with `true`). WHO: unknown position → assume the age-appropriate one, no adjustment (AM §3.2.3; igrowup SAS; anthro). Introduced in 1.0.7 (2026-01-08, "Properly adjust height measurements for children under 2 years"); before that the flag was ignored under 2 y. The repo's own test suite assumes the WHO convention (`src/tests/test.ts`: "If lOrH is not specified, assume appropriate measurement for age"). | **HIGH** | **NEW** (shared with pygrowup2, same author) | survey (22,756, position never recorded): stunting **35.19 % vs 37.55 %** (WHO, 2 dp), **518** children change status. Passing `recumbent = age < 731` alone gives 37.54 % / 71 flips. |
| 2 | Fractional `ageInDays` is floored (`Math.floor`) when picking the daily row; WHO rounds half-up (AM §3.2.1 p.8; SAS; anthro). | MEDIUM | NEW (shared with pygrowup2) | survey: after fixing #1 the remaining **71 stunting and 15 underweight** flips all vanish when ages are rounded first (counterfactual: 0 flips). cases: WAZ up to 0.12 in neonates (19.93 d → day 19: 1.08 vs 1.00). |
| 3 | WFL/WFH use the length as an exact table key (`parseFloat(t.toFixed(2))`). A length with a second decimal (e.g. the mean of two readings, 74.25 cm) is "not found" and throws. No interpolation. | MEDIUM | NEW | cases: **1,200** `wl_midway`/`wl_offgrid` rows (2-decimal lengths) get no WHZ. survey: none (1-decimal data). WHO accepts 2-decimal lengths (AM §3.2.3 p.8) and interpolates L, M, S. |
| 4 | Day-730 length/height boundary off by one (adjustment switched at 730). | - | **FIXED-IN 1.0.8** (CHANGELOG 2026-09-16) | verified: day-730 rows now agree with WHO to within 0.01 (residual = age flooring, #2). (Still present in pygrowup2.) |
| 5 | API: WFL/WFH and caller-computed BMI take no measurement position → no ±0.7 cm conversion there (lengthOrHeightForAge does convert). | LOW | design | cases with recorded wrong position (`ht_under9mo`, grid `h` under 2 y): WHZ up to 1.06, BAZ up to 0.88. survey: none. |
| 6 | `validateT` compares the unfloored age with the upper bound: 1856.4 d → HCZ/ACZ "out of range", while 1856.5 d (floors to 1856) still gets WAZ/HAZ; WHO rounds to 1856 / 1857. | LOW | NEW (edge) | `age_bound` cases only. |
| 7 | Plausibility limits: BMI 5-60, weight >= 1 kg; no oedema handling; no TSFA/SSFA. | LOW | design | 103 BAZ blanks on extreme cases; 120 oedema rows get weight-based z. |
| 8 | Ages > 1856 d use WHO 2007 monthly tables, month = floor(days / (365/12)). | LOW | design | extra values beyond WHO 2006 range. |

Day-0 newborns work (unlike pygrowup2). LMS tables verified identical to WHO for all 7 bundled indicators.

## Repros (from repo root; assert jsgrowup2 1.0.8)
```
node verification/js-jsgrowup2/repro_1.mjs   # #1 demo call 1.73 vs 1.37 (WHO); boy 390 d 77 cm 0.41 vs 0.12
node verification/js-jsgrowup2/repro_2.mjs   # #2 floor age (1.08 vs 1.00); #3 74.25 cm -> error (WHO -1.35)
cp verification/js-jsgrowup2/counterfactual.mjs adapters/js-jsgrowup2/_cf.mjs && (cd adapters/js-jsgrowup2 && node _cf.mjs ../../cases/survey.csv); rm adapters/js-jsgrowup2/_cf.mjs
reference/.venv/bin/python verification/_tools/prev1.py /tmp/jg2_default.csv --ref reference-r2   # also _rec, _rec_rnd
```
Counterfactual (survey vs WHO 2 dp): default 35.19 % / 518 stunting flips → `recumbent = age<731` 37.54 % / 71 →
plus rounded age 37.52 % / **0 flips** in all five indicators.

## Upstream source (tag v1.0.8, commit 5b54926)
* #1: https://github.com/spoon-foundation/jsgrowup2/blob/5b549263c7185a5029c5784a5d7afcebed5e8674/src/index.ts#L367-L385 ;
  demo https://github.com/spoon-foundation/jsgrowup2/blob/5b549263c7185a5029c5784a5d7afcebed5e8674/src/demo.ts#L4-L10 ;
  introducing commit https://github.com/spoon-foundation/jsgrowup2/commit/234cc8f82295
* #2: .../src/index.ts#L125 (`Math.floor(t.toNumber())`)
* #3: .../src/index.ts#L128 (`parseFloat(t.toFixed(2))`), #L412 and #L428
* #4 fix: https://github.com/spoon-foundation/jsgrowup2/commit/5b549263c7185a5029c5784a5d7afcebed5e8674

## Prior reports
Issues: #1 (open, import assertions); nothing on #1-#3 → NEW.

## Issue drafts
* ISSUE_1.md — #1 recumbent default (HIGH)
* ISSUE_2.md — #2 age flooring + #3 two-decimal lengths (MEDIUM)
