# js-who-growth-standards — who-growth-standards (Sunny Seed)

- **Library**: `who-growth-standards` **1.0.1** (npm, pinned in package-lock.json; published 2026-08). MIT. TypeScript→JS, zero deps.
- **Source**: https://github.com/SunnySeedApp/who-growth-standards
- **Deployment**: built for the Sunny Seed baby-journal app (consumer app); no other usage evidence.

## How we call it (README quick start)
`weightForAge(w, {sex, ageDays})`, `heightForAge(h, …)`, `headCircumferenceForAge(hc, …)`, `bmiForAge(bmi(w,h), …)`,
`weightForLength(w, l, sex)` / `weightForHeight(w, h, sex)`; we read `.zScore` (full double precision).
- sex 1→'male', 2→'female'; ageDays = age_days as given (decimal allowed; library interpolates LMS linearly between days).
- whz: README pairs `weightForLength` with "under 2 years, measured lying down" and `weightForHeight` with "2 years and
  over, measured standing"; the library has no default. **Age decides when known** (age rounded half-up to a whole day,
  < 731 → weightForLength, i.e. "2 years" = 24.0 months = 730.5 d → height, as WHO); age unknown → measure; both unknown →
  WHO 87 cm rule. (Changed 2026-12-07 in verification: the previous measure-first / unrounded-age rule sent 730.5 d to
  weightForLength — an adapter artefact that caused 21 GAM / 4 SAM survey flips.)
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
