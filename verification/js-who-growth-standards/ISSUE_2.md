**Title:** Weight-for-age, weight-for-length/height and BMI-for-age beyond ±3 SD should use WHO's restricted LMS rule

**File at:** https://github.com/SunnySeedApp/who-growth-standards/issues

---

**Version:** who-growth-standards 1.0.1 (commit 8cc45a6).

The library uses the plain LMS formula `((X/M)^L − 1)/(L·S)` for every indicator (`src/lms.ts` L17–22). For the
weight-based WHO 2006 indicators (weight-for-age, weight-for-length, weight-for-height, BMI-for-age), WHO defines the z-score
beyond ±3 SD differently. It is computed linearly from the distance between the 2 SD and 3 SD curves, so that the tails are
not stretched by the skewness model:

- WHO MGRS (2006), *Child Growth Standards: Methods and development*, ch. 7, pp. 302–303:
  - z > 3: z = 3 + (y − SD3pos)/(SD3pos − SD2pos)
  - z < −3: z = −3 + (y − SD3neg)/(SD2neg − SD3neg)
  - where SDk = M(1 + L·S·k)^(1/L).
- The same rule is used by WHO's igrowup macros and the `anthro` R package. WHO's published ±4 SD table columns are only reproduced with it.

**Repro**
```js
import { weightForHeight, weightForAge } from "who-growth-standards";
weightForHeight(6.4, 74.5, "male").zScore;                // -5.1708   WHO: -4.8491
weightForAge(9.5, { sex: "female", ageDays: 50 }).zScore;  //  5.3453   WHO: +5.8262
```

**Impact:**
- Categories at −3/−2/+2/+3 do not change, because both formulas cross ±3 at the same point.
- Severe values can be off by several z units (up to ~10 in our test grid).
- Survey pipelines apply WHO's plausibility flags (|WHZ| > 5, WAZ < −6 or > 5), so genuinely severely wasted children get excluded. In a real 22,756-child survey, 15 children drop out of the wasting estimate (SAM 2.08% instead of 2.14%) and 40 drop out of the underweight estimate.

**Suggested fix:** in `evaluate`, for `wfa`, `wfl`, `wfh` and `bfa` only, replace z by the restricted formula when |z| > 3
(a few lines using `zScoreToValue(±2/±3, l, m, s)`). Length/height- and head-circumference-for-age need no change (L = 1).
