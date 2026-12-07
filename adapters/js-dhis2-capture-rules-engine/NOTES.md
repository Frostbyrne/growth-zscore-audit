# js-dhis2-capture-rules-engine — DHIS2 Capture web app JS rules engine d2:zScore*

- **Code**: `packages/rules-engine/src/d2Functions/zScoreFunctions.ts` in https://github.com/dhis2/capture-app,
  workspace package `@dhis2/rules-engine-javascript` 107.9.10 (NOT published to npm, so we vendor the single file).
- **Pinned commit**: `0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d` (2026-12-06); file sha256
  `2ccd5b2f0a1504245ab0d11b275bf42a8e7d3693f60c29d502675e2a136481e3` (checked by run.sh).
- **License**: BSD-3-Clause. **Language**: JavaScript (file has .ts extension but no type annotations; loaded as ESM).
- **Deployment**: DHIS2 Capture web app; used when the server lacks the `kotlinRuleEngine` feature (older DHIS2 servers)
  or when the "old" rule engine is selected (`src/core_modules/capture-core/rules/rulesEngine.ts`). The **identical**
  algorithm and tables (546 identical rows, byte-for-byte same logic) also live in the legacy AngularJS Tracker Capture
  app library `dhis2/d2-tracker` (`src/dhis2.angular.services.js`, commit 63eca17e, 2023) used by DHIS2 ≤ 2.3x
  Tracker Capture — so this adapter represents both.

## How we call it
We import `getZScoreWFA/HFA/WFH(param, value, gender)` and call them directly, which is what `d2:zScoreXXX` executes.
Mapping same as the other DHIS2 adapters: sex 1→'M', 2→'F'; ageInMonths = floor(age_days/30.4375) (documented argument
is `d2:monthsBetween(...)` whole months); raw lenhei_cm to WFH; measure/oedema ignored.

## Indicators
waz, haz, whz. **Unsupported**: baz, hcz, acz, tsz, ssz.

## Quirks (from source)
- SD-line interpolation, not LMS. WFA/HFA rows: WHO SD values rounded to 0.1. WFH rows: 3-decimal SD values.
- **Beyond ±3 SD returns ±3.5** constant.
- Age is `Math.round(ageInMonths)` (so 9.6 months → month 10 row) — differs from the Kotlin versions (which reject decimals).
- Height for WFH is rounded to nearest 0.5 cm (`Math.round(h*2)/2`); WFL for < 87 cm, WFH ≥ 87 cm by height only.
- Age > 60 months or height outside 45–120 → `map[key]` undefined → TypeError → blank.
- Returns a string from `toFixed(2)` (2-dp rounding) or numeric ±3.5.
- Sex: any value not in the male code list → female.
