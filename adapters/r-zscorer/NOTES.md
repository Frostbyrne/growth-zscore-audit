# r-zscorer

- **Library:** zscorer (nutriverse)
- **Version:** 0.3.1 from CRAN, P3M snapshot 2026-12-01
- **Source:** https://github.com/nutriverse/zscorer
- **License:** AGPL-3
- **Language:** R
- **Entry point:** `addWGSR()`, the data-frame API shown in the README and man pages. One call is made per index.

## Input mapping
- Indices: `wfa` (weight, age), `hfa` (lenhei, age), `bfa` (weight, lenhei, thirdPart=age), `hca` (headc, age), `mfa` (muac cm, age), `tsa`, `ssa` (mm, age), and `wfl`/`wfh` (weight, lenhei).
- Age is passed in days, as documented. The library rounds it.
- `standing` uses the documented coding: measure h → 1 (standing), l → 2 (supine), blank → 3 (unknown).
- The index passed is wfl when age < 731, otherwise wfh. With `standing` supplied, the library re-selects wfl/wfh itself (see below), so this choice has no effect.
- The default `digits = 2` is kept. **The library rounds output to 2 dp.**
- addWGSR stops on the first row that errors. The adapter then retries row by row and logs `ERROR` lines. This did not happen on sample.csv or survey.csv.

## Indicators
All 8.

## Library behaviour noticed (not judged)
- **No oedema handling.** Weight-based z-scores are computed for oedema = y.
- Age is rounded with R `round()`, which rounds half to even (730.5 → 730, so the length table is used). Length/height for wfl/wfh is rounded to 0.1 cm before interpolation.
- **WFL/WFH selection depends on measure and height, not age:**
  - standing=1 & height < 65 → WFL with +0.7 cm
  - standing=1 & ≥ 65 → WFH (no adjustment, even under 731 d)
  - standing=2 & ≤ 110 → WFL (no adjustment, even at ≥ 731 d)
  - standing=2 & > 110 → WFH with −0.7
  - **blank measure (standing=3, the library default) → WFL if lenhei < 87 cm, else WFH, regardless of age.**

  On survey.csv (all measures blank), whz disagrees with the age-based libraries in about 4,000 rows.
- hfa/lfa is chosen by age (< 731 → lfa). The ±0.7 adjustment applies only when measure is known. Blank → no adjustment.
- BMI: +0.7 if standing & age < 731; −0.7 if supine & age ≥ 731.
- Restricted application beyond ±3 is applied to **every** index, including hfa and hca (which have L=1, so no numerical effect).
- The reference tables extend past 5 y: wfa to 3683 d, hfa/bfa to 6970 d, mfa to 6935 d. Values are therefore returned for ages > 1856 d.
- Out-of-range checks use the index's whole table range, not a per-sex range.
- A per-row progress bar is printed (it is captured). Slow: about 3 min for 22.7k rows.
