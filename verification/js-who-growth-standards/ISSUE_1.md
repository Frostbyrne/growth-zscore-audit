**Title:** Fractional ages: interpolating between day 730 and 731 mixes the length and height medians (24.0 months gives wrong HAZ)

**File at:** https://github.com/SunnySeedApp/who-growth-standards/issues

---

Hi, and thanks for publishing this package. We're running a differential audit of open-source WHO Child Growth Standards
implementations against a reference validated on WHO's published SD tables, WHO's igrowup SAS macro and the WHO `anthro`
R package. We found one case where the linear interpolation between daily rows gives clinically different results.

**Version:** who-growth-standards 1.0.1 (npm), commit 8cc45a6, Node 22.

**Repro**
```js
import { heightForAge } from "who-growth-standards";
for (const ageDays of [730, 730.5, 731])
  console.log(ageDays, heightForAge(79.5, { sex: "female", ageDays }).zScore);
// 730   -2.1396
// 730.5 -2.0350   <- "stunted"
// 731   -1.9306
```

**Expected:** at 730.5 days, **−1.9306** (normal). WHO looks up the nearest whole day with halves rounded up:
- WHO Anthro manual v3.2.2 §3.2.1 p.8: "when age is imported as exactly 24 months [730.5 d], the software will derive 731 days".
- igrowup SAS `round()`.
- anthro R `round_up`.

**Why it matters:** the WHO length/height-for-age (and BMI-for-age) table switches from *length*-based (day 730) to
*height*-based (day 731), and the medians differ by ~0.7 cm. Interpolating at 730.5 produces a median that belongs to neither standard.
730.5 d is exactly what "24 months × 30.4375" gives, which is how ages in months are usually converted. In a real
22,756-child survey with ages recorded in months, this shifts HAZ by ~0.1 for every child aged 24 months, and **35 children cross
the −2 SD stunting cut-off** (stunting 37.77% vs 37.66%). Elsewhere the interpolation differs from WHO's whole-day lookup by
≤ 0.05 z. Ages in (1856, 1856.5) throw, although WHO rounds them to day 1856.

**Suggested fix:** for the age-based indicators, round `ageDays` to the nearest whole day (half up, `Math.floor(x + 0.5)`)
before the lookup, as WHO's software does. If you prefer to keep interpolation, at least never interpolate across the
730→731 boundary of `lhfa` and `bfa`.

Source: `src/lms.ts` L108–145 (`lookupLms`), called from `evaluate` in `src/index.ts` L73–93.
