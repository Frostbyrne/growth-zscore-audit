# r-common: shared image and helpers for R adapters

- `Dockerfile` builds `growth-audit-r:latest` FROM rocker/r-ver:4.4.2.
  - CRAN packages come from the Posit Package Manager snapshot `noble/2026-12-01`, and their versions are asserted at build time.
  - GitHub packages are pinned by commit.
  - Each `run.sh` builds the image if it is missing.
- `common.R` holds the CSV I/O (`%.15g` output) and two shared conventions:
  - `who_adjust_lenhei`: the WHO ±0.7 cm pre-adjustment, used only for libraries without a measure parameter, and skipped when measure is blank.
  - `use_length_table`: WFL/WFH choice by age < 731 d (fallbacks: measure, then lenhei < 87).

## R packages surveyed (CRAN db + GitHub search, 2026-12-06)
Covered: anthro, zscorer, childsds, cdcanthro (who_z), growthstandards, gigs, pedbp, AGD, localgrowth.

Skipped:
- **anthroplus 1.1.0**: WHO 2007, 5–19 y only (installed in the image for the later phase).
- **cdcanthro::cdc_z**: CDC 2000; `who_z` is covered.
- **sitar**: growth-curve fitting; references are UK-WHO.
- **MUACz 2.1.0**: MUAC/BMI z from its own non-WHO LMS.
- **growthcleanr 3.0.1**: data cleaning; internal z-scores are not a user API.
- **nipnTK 0.2.2**: anthropometric data-quality toolkit; it has no WHO z-score calculator of its own.
- **gamlss / gamlss.data**: no WHO 2006 tables.
- **SimKid**: simulates populations.
- **PAutilities**: CDC BMI percentile only.
- **WHO igrowup R macros**: not a package; the WHO download URL now returns 404, and the package is superseded by anthro.
- **hbgd**: archived; depends on growthstandards.
