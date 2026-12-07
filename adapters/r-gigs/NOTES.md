# r-gigs

- **Library:** gigs (rOpenSci; "Guidance for International Growth Standards", LSHTM), `value2zscore(family = "who_gs", acronym = ...)`
- **Version:** 0.5.2.9000, GitHub commit `fb58fe6596d4b289d5362c5efe00f882984d3186` (2026-09-07). Not on CRAN at the pinned snapshot.
- **Source:** https://github.com/ropensci/gigs
- **License:** GPL (>= 3)
- **Language:** R

## Input mapping
- `sex` = "M"/"F"; `x` = age in days (decimal OK) or lenhei in cm for wfl/wfh.
- Acronyms: wfa, lhfa, wfl, wfh, bfa, hcfa, acfa, tsfa, ssfa.
- **No measure parameter.** lenhei is pre-adjusted ±0.7 per the WHO convention. Blank measure → no adjustment.
- wfl (< 731 d) vs wfh (≥ 731 d) is chosen by age, the same rule gigs uses internally in `gigs_wlz()`.
- BMI from the adjusted lenhei; NA when lenhei <= 0 (the library never sees the length, so the adapter must not invent a BMI from it).
- `value2zscore` was used rather than `gigs_waz()/gigs_wlz()`, because those require gestational age and switch to INTERGROWTH-21st near birth.

## Indicators
All 8.

## Library behaviour noticed (not judged)
- Decimal ages are linearly interpolated, including across the 730/731 d step. For example, lhfa at 730.5 d is halfway between the length and height tables. survey.csv has 722 rows at exactly 730.5 d (24.0 months × 30.4375), and these differ from anthro (731) and cdcanthro/zscorer (730).
- Restricted application beyond ±3 for wfa, wfl, wfh, bfa, acfa, tsfa and ssfa. None for lhfa or hcfa.
- Out-of-bounds x (age > 1856, lenhei outside 45–110 / 65–120) → NA with a warning (logged).
- No oedema handling.

## Verification
See `verification/r-gigs/` (root causes, repros, issue draft). The WFL/WFH choice and the ±0.7 cm test use the rounded day (WHO), via common.R.
