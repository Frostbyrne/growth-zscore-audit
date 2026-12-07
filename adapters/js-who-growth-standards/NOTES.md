# js-who-growth-standards — who-growth-standards (Sunny Seed)

- **Library**: `who-growth-standards` **1.0.1** (npm, pinned in package-lock.json; published 2026-08). MIT. TypeScript→JS, zero deps.
- **Source**: https://github.com/SunnySeedApp/who-growth-standards
- **Deployment**: built for the Sunny Seed baby-journal app (consumer app); no other usage evidence.

## How we call it (README quick start)
`weightForAge(w, {sex, ageDays})`, `heightForAge(h, …)`, `headCircumferenceForAge(hc, …)`, `bmiForAge(bmi(w,h), …)`,
`weightForLength(w, l, sex)` / `weightForHeight(w, h, sex)`; we read `.zScore` (full double precision).
- sex 1→'male', 2→'female'; ageDays = age_days as given (decimal allowed; library interpolates LMS linearly between days).
- whz: measure l → weightForLength, h → weightForHeight. **Blank measure**: library has no default (README: "Use
  weightForLength and weightForHeight accordingly" — under 2 y lying down, ≥ 2 y standing), so we pick by age
  (< 731 d → length); age unknown → lenhei < 87 → length.
- haz: `heightForAge` has **no measure argument and no ±0.7 cm adjustment** — raw lenhei is compared to the WHO
  combined table (length < 731 d, height ≥ 731 d).
- BMI: library's own `bmi(w, h)` with raw lenhei.
- oedema not supported (ignored).

## Indicators
waz, haz, whz, baz, hcz. **Unsupported**: acz, tsz, ssz (README lists them as not yet bundled).

## Quirks
- **No restricted application beyond ±3 SD**: pure LMS for all indicators (e.g. sample case 3 WHZ −16.55 vs ≈ −9.9 with
  the WHO rule).
- Full double precision output, no rounding.
- Out-of-range x (age > 1856 d, WFL outside 45–110, WFH outside 65–120) throws by default → blank.
- Linear interpolation of L, M, S between grid points (fractional days and lengths).
