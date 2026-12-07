# java-opensrp-growth-monitoring — OpenSRP Android growth-monitoring library

- **Library**: `opensrp-client-growth-monitoring` (Android library `org.smartregister:opensrp-client-growth-monitoring`),
  https://github.com/OpenSRP/opensrp-client-growth-monitoring, **commit `7f97c0a431bd6bfea5fd8149d620fa8ac8802425`**
  (master HEAD, 2022-12-13; repo inactive since). License Apache-2.0. Java.
- **Deployment**: used by OpenSRP client apps (Ona / OpenSRP Foundation) such as the Zambia Electronic Immunization
  Registry (ZEIR) and other OpenSRP-based child-health registers (growth chart + z-score per visit).
- **What is vendored** (sha256 in vendor.sha256, verified by run.sh):
  - `domain/ZScore.java` — **verbatim** (contains the LMS formula `getZ`).
  - `src/main/assets/*.csv` — the library's bundled LMS tables (WFA/HFA monthly 0–60 m, WFH 65–120 cm @0.1).
  - The table-lookup static methods (`WeightZScore.calculate`, `HeightZScore.calculate`, `getAgeInMonths`,
    `WeightForHeightZScore.getZScore` + `WeightForHeightRepository.findZScoreVariables`) depend on Android SQLite /
    Timber / R, so `src/Harness.java` reproduces them line-for-line with an in-memory table; `Gender` is a stub of the
    opensrp-api enum.

## How we call it
As the library's fragments do: `WeightZScore.calculate(gender, dateOfBirth, weighingDate, weight)`,
`HeightZScore.calculate(gender, dob, date, height)`, `WeightForHeightZScore.getZScore(gender=="MALE"?"1":"2", kg, cm)`.
- sex 1→Gender.MALE, 2→FEMALE.
- Dates: DOB fixed at 2020-01-01 UTC; measurement date = DOB + age_days (decimal days → ms). The library zeroes the time
  of day, so fractional days are truncated. JVM default TZ forced to UTC (no DST artefacts).
- WFH: raw lenhei_cm; no measure/age input exists (blank measure irrelevant — library has no notion of it).

## Indicators
waz, haz, whz. **Unsupported**: baz, hcz, acz, tsz, ssz.

## Quirks
- **Age in months = round(days / 30.436875)** (ms / 2629746000) and the **nearest** monthly row is used — e.g. an
  18-day-old uses the 1-month row; 45 days → month 1, 46 days → month 2. No daily tables, no interpolation.
- **Out-of-range / not-found returns 0.0, not null**: age > 60.5 months, or a height not exactly on the 0.1 cm grid or
  outside 65–120 cm, yields z = 0.0 (indistinguishable from a median child). We output the 0.0 the library returns.
- **WFH uses only the WHO weight-for-height (standing) table, 65–120 cm, for all ages** — no weight-for-length table,
  so infants < 65 cm get 0.0 and children under 2 measured lying down are scored against the height table without the
  0.7 cm adjustment.
- Exact-match lookup of height (SQL `height = ?` on a REAL column); 2-decimal heights (68.95) → 0.0.
- **No restricted application** beyond ±3 SD (pure LMS) for WFA and WFH.
- HFA: no measure argument, no ±0.7 adjustment.
- Full double precision returned (library's `roundOff` to 1 dp is used only for display).
