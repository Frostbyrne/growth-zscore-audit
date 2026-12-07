# Operational rules of the reference (`who2006.py`) — with sources

Abbreviations (full citations in SOURCES.md):

* **TR1** — WHO MGRS Group (2006), *Methods and development* (length/height, weight, WFL/WFH, BMI). Printed page numbers.
* **TR2** — WHO MGRS Group (2007), *Methods and development* (HC, AC, TSF, SSF). Printed page numbers.
* **AM** — WHO Anthro for PC v3.2.2 manual (2011). Printed page numbers (PDF page = printed + 9).
* **SAS** — WHO igrowup SAS macro `igrowup_standard.sas` (2007), line numbers.
* **anthro** — WHO `anthro` R package 1.1.0 (CRAN 2026-01-29; GitHub b776d8a), `R/` file names.

"WHO mode" is the default; `--anthro-compat` changes exactly the rules marked **[compat]**.
Every place where sources disagree or are silent is in AMBIGUITIES.md (A-numbers).

## R1. LMS tables
WHO LMS values, by sex, age in whole days 0..1856 (ACFA/TSFA/SSFA 91..1856), and length/height in
0.1 cm steps (WFL 45.0–110.0, WFH 65.0–120.0). Source: AM §1.1 p.2 ("The standards' data tables for
all age-based indicators are in days, and in 0.1 cm for weight-for-length/height"); values from
anthro v1.0.1 `data-raw`, identical to WHO expanded tables/igrowup (SOURCES.md).
**[compat]** anthro 1.1.0 ships tables only to 1826 d (irrelevant in practice because of R3-compat).

## R2. Age in days and rounding to a table row
* Input `age_days` is exact age in days (AM §3.2.1 p.7: "Age (in days) = DoV − DoB"; tables "are by
  units of days").
* Non-integer age is rounded to the nearest whole day, **halves rounded up** (x.5 → x+1), then used to
  look up the table row. Sources: AM §3.2.1 p.8 ("when age is imported as exactly 24 months [730.5 d],
  the software will derive 731 days and not 730.5"); SAS l.319–323 (`round()` — SAS rounds half away
  from zero); anthro `utils.R::round_up` (floor(x) + (x − floor(x) ≥ 0.5)). TR1 is silent (A3).
  No interpolation between days.
* The rounded day is also what decides length- vs height-based (R5) — anthro `adjust_lenhei` and
  `anthro_zscore_weight_for_lenhei` use the rounded day; SAS uses `_age_day` = rounded.
* Negative or blank age → age unknown: all age-based z-scores NA.

## R3. Age range for which z-scores are produced
* **WHO mode:** rounded age 0..1856 days for WFA, L/HFA, BMIFA, HCFA (and WFL/WFH when age is
  known); 91..1856 for ACFA, TSFA, SSFA. Sources: AM §1.1 p.1 table ("0–60 completed months";
  ACFA/TSFA/SSFA "3 to 60 completed months"), AM §3.3.2 p.10 ("The z-scores appear as not available
  (NA) when child's age is above 60 completed months" — 60 completed months = floor(days/30.4375) ≤
  60, i.e. ≤ 1856 days, exactly the last tabulated day); SAS l.451/467/666 (`_age_day<=1856`), SAS
  l.1011 (`floor(_age_dyc/30.4375)<=60`); TR2 conclusion p.213 ("3–60 months" for AC/skinfolds).
* **[compat]** anthro: z only if `age_days/30.4375 < 60` (unrounded; i.e. age < 1826.25 d) —
  `z-score-helper.R::anthro_zscore_adjusted` ("we only compute zscores for children age < 60 months")
  and the same test in `z-score-weight-for-lenhei.R`. See A1.

## R4. LMS z-score and the restricted application beyond ±3 SD
* z_ind = ((y/M)^L − 1)/(L·S). TR1 ch.7 p.301 (L/HFA, L = 1 ⇒ (y−M)/(M·S)), p.302 (weight-based).
* For **WFA, WFL, WFH, BMIFA** (TR1 ch.7 pp.302–303) and **ACFA, TSFA, SSFA** (TR2 ch.7 pp.210–212;
  conclusion p.213):
  * |z_ind| ≤ 3 → z = z_ind
  * z_ind > 3 → z = 3 + (y − SD3pos)/SD23pos, SD3pos = M(1+3LS)^(1/L), SD23pos = SD3pos − SD2pos
  * z_ind < −3 → z = −3 + (y − SD3neg)/SD23neg, SD23neg = SD2neg − SD3neg
  * with SDk = M(1 + k·L·S)^(1/L) computed from the (possibly interpolated, R7) L, M, S at t.
* L/HFA and HCFA use plain z_ind (TR1 p.301, TR2 p.209). All their L values are exactly 1, so the
  restricted formula would give the identical result anyway (both are linear in y when L = 1).
* The published WHO SD tables confirm this: our ±4 SD values computed with the restricted rule
  reproduce WHO's SD4/SD4neg columns for all 7 skewed indicators; the unrestricted LMS would miss by
  up to 24 mm (VALIDATION.md §2).
* z is **not rounded** (SPEC: full precision). WHO software rounds to 2 dp for display/export
  (AM §3.3.2 p.10 "displayed z-score value (rounded to 2 decimals)"; SAS l.869–876; anthro
  `round(zscore, digits = 2L)`); available as `--round2`.
* L = 0 would use z = ln(y/M)/S (Cole & Green 1992); no WHO table row has L = 0.

## R5. Length vs height (0.7 cm) standardisation
* Rounded age < 731 days → length-based indicators; ≥ 731 days → height-based. TR1 p.xviii and
  §6.1 p.229 ("the length-based interval ends at 730 days and the height-based interval starts at 731
  days"); table footnotes "24 months corresponds to 731 days"; AM §3.2.3 p.9 ("up to 730 days,
  inclusive" / "731 days or more").
* measure = h and age < 731 d → length = height + 0.7 cm; measure = l and age ≥ 731 d → height =
  length − 0.7 cm. AM §3.2.3 pp.8–9, AM §3.3.2 table p.12; TR1 §3.1 p.13 (0.7 cm = MGRS mean
  length−height difference 0.73 cm, Table 8); SAS l.384–399; anthro `adjust_lenhei`.
* measure blank and age known → the measurement is assumed to have been taken in the position
  appropriate for age (length < 731 d, height ≥ 731 d) and is **not adjusted**. AM §3.2.3 p.9
  describes the conversion only for a known wrong position; SAS l.376–378 imputes `_loh` from age
  and then adjusts nothing; anthro leaves `cmeasure` NA and `adjust_lenhei` adds/subtracts nothing.
  (This is the case for `cases/survey.csv`, where `measure` is always blank.)
* Age unknown → no adjustment (AM §3.3.1 p.10: "In case the age of the child is unknown the
  measurement in cm given is used without any conversion").
* The standardised value is used for L/HFA, WFL/WFH and BMI (AM §3.2.3 p.9 "uses that converted value
  for deriving all relevant indicator results (including BMI)").
* Arithmetic is exact decimal: 109.3 + 0.7 = 110.0 exactly. **[compat]** IEEE double, as in R.
* **[compat]** anthro additionally treats `measure = h` at age_days/30.4375 < 9 (unrounded) as
  implausible: `cmeasure` set to NA, so **no +0.7 cm** is added (`z-score.R`, "we consider a height
  measure for children younger than 9 months as implausible"). Not in TR1/AM (A2).

## R6. WFL vs WFH table selection and range
* Age known: rounded age < 731 → WFL table, ≥ 731 → WFH table, applied to the standardised
  length/height (R5). AM §3.3.2 table p.12 (<24 mo → "Length table 45–110 cm", ≥24 mo → "Height
  table 65–120 cm"); SAS (merge on `_loh` set from age); anthro `join_on_l/join_on_h`.
* Age unknown: measure l → WFL, h → WFH; measure blank → WFL if value < 87 cm, else WFH.
  AM §1.1 p.1 and §3.2.3 p.9 (87 cm rule); SAS l.370–375; anthro (same).
* Defined only for 45.0 ≤ length ≤ 110.0 (WFL) and 65.0 ≤ height ≤ 120.0 (WFH), inclusive, tested on
  the standardised value; outside → NA (no extrapolation, no fallback to the other table).
  TR1 p.xviii ("weight-for-length (45 to 110 cm) and weight-for-height (65 to 120 cm)"); AM §1.1 p.1;
  anthro `valid_zscore` (`lenhei >= 45 & lenhei <= 110` / `>= 65 & <= 120`).
* WHO mode: when age is known it must also satisfy R3 (≤ 1856 d; SAS l.666). When age is unknown,
  WFL/WFH is still computed (AM §3.2.1 p.8: with unknown date of birth "only a weight-for-height
  z-score … will be calculated").

## R7. Lengths/heights between the 0.1 cm table rows
L, M and S are each linearly interpolated between the two bracketing 0.1 cm rows:
P(x) = P(lo) + (x − lo)/0.1 · (P(lo+0.1) − P(lo)). TR1/AM are silent beyond "tables … in 0.1 cm"
(AM §1.1 p.2) and "lengths may be entered with max 2 decimals" (AM §3.2.3 p.8); operational
definition from SAS l.123–200 and 613–643 (slope/intercept per 0.1 cm segment) and anthro
`z-score-weight-for-lenhei.R` (`low_lenhei <- trunc(lenhei*10)/10`, `diff_lenhei`). The
restricted-rule SD3/SD2 values are computed from the interpolated L, M, S (both SAS and anthro do
this). Exact rational arithmetic in WHO mode; **[compat]** anthro's double `trunc(lenhei*10)` bracket.

## R8. BMI
BMI = weight / (standardised length or height in m)². AM §3.3.1 p.10; TR1 §6.1. Looked up by age in
the BMI table (length-based rows ≤ 730 d, height-based ≥ 731 d), restricted rule (R4).

## R9. Oedema
oedema = y → WFA, WFL/WFH and BMIFA z = NA (all other indicators computed). AM §3.2.2 p.8 ("the
software discards the weight value … computes the weight-independent indicator z-scores");
SAS l.930–937 (`_ZWEI _ZWFL _ZBMI` set missing); anthro (`zscore_is_valid = !(oedema %in% "y")` for
wei, bmi; `!(oedema %in% "y")` in wfl). ACFA is not affected in any WHO source. (For prevalence, WHO
counts oedema as < −3 SD — a survey-analysis rule, out of scope for z output.)

## R10. Invalid / missing inputs
* sex not 1/2 (also accepts m/f) → all NA. Measurement blank or ≤ 0 → that indicator NA
  (anthro: "for all indicators a measure <= 0 should result in zscores being NA").
* measure other than l/h → treated as blank. oedema other than y/1 → no oedema (anthro/AM default "No").
* No plausibility range on raw inputs (AM §3.2.3 p.8 lists data-entry limits, e.g. weight 0.9–58 kg,
  length 38–150 cm, enforced by the PC software's entry form; this is data validation, not the
  z-score method, and anthro ≥ 1.1.0 removed it — A6).

## R11. Flags (not applied to z output)
WHO flag limits: WAZ < −6 or > 5; HAZ |z| > 6; WHZ, BAZ, HCZ, ACZ, TSZ, SSZ |z| > 5 (AM §3.4.2
p.14; SAS l.882–913; anthro docs). The reference never blanks flagged values — the SPEC output is
the z-score. Note WHO applies the flags to the 2-dp-rounded z (SAS rounds first, l.869), so a z of
5.004 is not flagged by WHO software.

## R12. Numerical precision
mpmath, mp.dps = 50; inputs parsed from decimal strings; LMS from decimal strings. Output: 17
significant digits. Inherent numerical error of the reference ≪ 1e-30, so any difference ≥ 1e-12 in
an implementation is that implementation's own.
