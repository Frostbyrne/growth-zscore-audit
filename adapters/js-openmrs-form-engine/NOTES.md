# js-openmrs-form-engine — OpenMRS 3 (O3) form engine z-score helpers

- **Library**: `@openmrs/esm-form-engine-lib` **5.0.0** (npm latest; tarball sha256
  `bff3be82d09891c31ebfc9591e0e37feb8e56e4da8ca7a3b6134a0d5f1bc010d`), files `src/utils/common-expression-helpers.ts`,
  `src/utils/zscore-service.ts`, tables `src/zscore/*.json`. MPL-2.0 (+ OpenMRS health disclaimer). TypeScript.
- **Source**: https://github.com/openmrs/openmrs-esm-form-engine-lib (main HEAD checked: `0a1f823f`, which additionally
  has WFH tables for 2–5 y — not yet released).
- **Deployment**: the O3 form engine renders clinical forms in the OpenMRS 3 reference application and distributions
  built on it (e.g. KenyaEMR 3.x, UgandaEMR+, PIH EMR, MSF); OpenMRS reports use in 40+ countries / 6,500+ facilities
  (openmrs.org). The helpers are used in form expressions, e.g. `calcWeightForHeightZscore(height, weight) < -2`.

## How we call it
Form expressions call `calcWeightForHeightZscore(height, weight)`, `calcHeightForAgeZscore(height)` and
`calcBMIForAgeZscore(height, weight)` on a `CommonExpressionHelpers` instance bound to the current patient; age comes from
`patient.birthDate` vs **today** (`new Date()`), with dayjs `diff` (truncating).
- We bundle the two vendored TS files with esbuild (stubbing unrelated imports: esm-framework, api, validators), call
  `loadZScoreReferences(schema)` as the engine does, then construct helpers with
  `patient = { birthDate: now − age_days, sex: 'M'|'F' }` (sex 1→'M', 2→'F'). TZ=UTC to avoid DST day slips.
- Decimal age_days therefore become floor(age_days) days via dayjs diff.
- measure/oedema: no such inputs (blank measure irrelevant; no ±0.7 adjustment).

## Indicators
haz, whz, baz (baz only defined > 1856 days, so blank for 0–60 m). **Unsupported**: waz (no helper), hcz, acz, tsz, ssz.

## Quirks
- **Returns an integer SD band, not a z-score**: the label of the highest SD line (SD4neg…SD4) that is ≤ the measurement
  ("floor" band) — e.g. true z −1.37 → "-2", z −0.4 → "-1", z +0.4 → "0"; below SD4neg → "-4". So a child at z = −1.1
  is reported as "-2" (same as a child at z = −1.99). The label equals floor(z) (clamped to [−4, 4]): band "-3" means
  z ∈ [−3, −2) (moderate), "-4" means z < −3. A form rule `<= -3` intended for SAM (z < −3) therefore also fires for
  MAM children, and `< -2` fires for everyone with z < −2 only via labels "-3"/"-4" (correct) — but `<= -2` fires for
  z < −1. Output values are integers.
- **WFH uses only the WHO weight-for-length table (45–110 cm) for all children < 5 years** (released 5.0.0); height
  outside 45–110 → null; children ≥ 2 y measured standing are scored on WFL without 0.7 cm adjustment.
- Height is matched to the table row via `toFixed(1)` (rounded to 0.1 cm; no interpolation).
- HFA uses the daily WHO lhfa table (length ≤ 730 d / height ≥ 731 d) at floor(age in days).
- Age depends on "today": a form evaluated on a later date for a past encounter uses the wrong age.
- SD values come from WHO expanded tables (3 dp); beyond ±3 the SD3–SD4 lines are WHO's restricted-application lines.
