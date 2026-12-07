# js-jsgrowup2 — jsgrowup2 (SPOON Foundation)

- **Library**: `jsgrowup2` **1.0.8** (npm; pinned in package-lock.json; published 2026-09). MIT. JavaScript (TS-compiled ESM).
- **Source**: https://github.com/spoon-foundation/jsgrowup2 (port of pygrowup2, fork of pygrowup).
- **Deployment**: SPOON Foundation (child-nutrition NGO; used in its "Count Me In" institutional-care nutrition tools).

## How we call it (as dist/demo.js)
`new Observation(SexSpecification.Male|Female, { ageInDays })` then `weightForAge(w)`, `lengthOrHeightForAge(h, recumbent)`,
`weightForLength(w, l)` / `weightForHeight(w, h)`, `bmiForAge(bmi)`, `headCircumferenceForAge(hc)`, `armCircumferenceForAge(muac)`.
- sex 1→male, 2→female. age_days passed as-is (the library floors it: `Math.floor(t)` when picking the daily row).
- haz: measure l → `recumbent=true`, h → `recumbent=false`; **blank measure → we omit the argument, so the library default
  `recumbent=false` (standing) applies** → children < 731 days with blank measure get +0.7 cm added.
- whz: measure l → weightForLength, h → weightForHeight; blank measure → by age (< 731 d → length; unknown age → length).
  Library has no automatic choice. If age unknown we construct the Observation with ageInDays 0 (age unused for WFL/WFH).
- baz: caller must compute BMI; we pass weight/(lenhei_cm/100)^2 using the raw measurement (no ±0.7 adjustment).
- oedema not supported (ignored).

## Indicators
waz, haz, whz, baz, hcz, acz. **Unsupported**: tsz, ssz.

## Quirks
- **Results rounded to 2 dp** (returned as strings from `toFixed(2)`).
- Daily LMS tables up to 1856 days, row = floor(age_days); no interpolation for decimal ages.
- WFL/WFH tables at 0.1 cm; the lookup key is `parseFloat(height.toFixed(2))`, so a height with two significant decimals
  (e.g. 68.95) is "not found" → error → blank; no interpolation.
- WFL valid 45–110 cm, WFH 65–120 cm (errors outside).
- Restricted application (SD23) applied to wfa, wfl, wfh, bmifa, acfa (computed with decimal.js-light).
- BMI measurement must be within 5–60, else error (blank) — extreme thinness BMIs < 5 rejected.
- ACFA from 91 days (3 months).
