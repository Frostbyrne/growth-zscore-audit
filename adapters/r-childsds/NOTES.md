# r-childsds

- **Library:** childsds, `sds()` with the bundled `who.ref` RefGroup
- **Version:** 0.9.11 from CRAN, P3M snapshot 2026-12-01
- **Source:** https://cran.r-project.org/package=childsds (bug reports: git.sc.uni-leipzig.de/my221hepi/childsds; mirror github.com/mvogel78/childsds)
- **License:** GPL-3
- **Language:** R

## Input mapping
- `age` = age_days / 365.25. The documented unit is years, and who.ref is tabulated at day/365.25.
- `male=1, female=2`.
- Items used: weight, height, bmi, hc, armc, sftriceps, sfsubscap, wfl2, wfl.
- **No measure parameter.** lenhei is pre-adjusted to the WHO convention: +0.7 if measure=h & age < 731; −0.7 if measure=l & age ≥ 731. Blank measure → no adjustment.
- BMI = weight / (adjusted lenhei / 100)^2.
- WFL vs WFH is chosen by the adapter: age < 731 → item `wfl2` (45–110 cm), else item `wfl` (65–120 cm). If age is missing: by measure, then lenhei < 87.
- The 731-day tests for the ±0.7 cm adjustment and the WFL/WFH choice use the age rounded half-up to a whole day (WHO rule; `who_day()` in r-common). Before 2026-12-07 they used the raw decimal age, which sent the 722 survey children aged exactly 24.0 months (730.5 d) to the length side: an adapter artefact, now fixed.
- BMI is computed by the adapter, so it is set to NA when the (adjusted) length is ≤ 0. Earlier, the adapter's own arithmetic turned length 0 / −75 into BMI = Inf / a positive value.

## Indicators
All 8 (whz is assembled from the two weight-for-length items as above).

## Library behaviour noticed (not judged)
- who.ref stores the WHO LMS values as gamlss **BCCG** parameters (nu=L, mu=M, sigma=S), and z = qnorm(pBCCG(y)). **No WHO restricted application** for weight-based indicators. Extreme values diverge strongly from libraries that use it (e.g. waz −8.08 vs −6.50).
- At extremes pBCCG returns 0/1, so qnorm gives ±Inf. These are written blank (e.g. 77.4 kg at 1826 d in survey.csv).
- Item naming is confusing: `wfl` is weight-for-*height* 65–120 cm, `wfl2` is weight-for-length 45–110 cm. Both RefGroup titles say "(65-120 cm)".
- Linear interpolation of the parameters in age (decimal ages are interpolated, including across the 730→731 d length/height step). Out of range → NA (approx rule=1). The table runs 0–5.0815 y.
- No oedema handling.
