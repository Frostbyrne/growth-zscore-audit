# Ambiguities, source disagreements and anthro quirks

Each item: what the sources say, what the reference does (WHO mode) and what `--anthro-compat`
does, and measured impact where we have it. Citations as in RULES.md (TR1, TR2, AM, SAS, anthro).
"survey" = cases/survey.csv (22,756 real children); "cases" = cases/cases.csv.

## A. WHO documents vs the anthro R package (substantive disagreements)

### A1. Upper age limit: ≤ 1856 days (WHO) vs < 60.0 months = < 1826.25 days (anthro)
* AM §1.1 p.1 and §3.3.2 p.10: z-scores are NA when "age is above 60 **completed** months", i.e.
  computed through 60 completed months = up to day 1856 — which is why every WHO table (expanded
  xlsx, igrowup SAS/SPSS, anthro ≤ 1.0.1) runs to day 1856. SAS macro: `_age_day<=1856`,
  `floor(age/30.4375)<=60`. TR1/TR2 call the standards "0–60 months" without saying "completed".
* anthro (all versions checked, 1.0.1 and 1.1.0): `age_in_months < 60` with unrounded months, so a
  child recorded as exactly 60.0 months (1826.25 d) or older gets NA for every indicator except
  WHZ when age is unknown. anthro 1.1.0 also deleted table rows 1827–1856 (commit 8b30b35,
  2025-08-22).
* WHO's own igrowup SAS output (survey_z_st.csv) contains z-scores for 4 children aged 1832–1852 d;
  the reference (WHO mode) reproduces them exactly; anthro returns NA for them.
* **Reference: WHO mode computes for rounded age 0..1856; compat uses < 60 months.**
* Impact: survey — 170–173 children (0.76%) recorded at exactly 60.0 months: WHO mode gives
  WAZ/HAZ/BAZ/(ACZ), anthro gives NA. cases.csv — 456 rows (grid, `age_bound:1826.25`…`1856`, `age_half`, `survey_age`).
  Libraries will split along this line; it is a genuine WHO-internal inconsistency. Coordinator may
  prefer to exclude age > 1826 d rows from the "numerical" scoring and report them separately.

### A2. Standing height recorded under 9 months (anthro-only rule)
* anthro (`z-score.R`): if measure = "h" and age_days/30.4375 < 9, the measure position is set to
  NA (flag `c9mo_flag`), so the +0.7 cm length conversion is **not** applied; the raw height is used
  as a length. Present since ≤ 1.0.1 (was optional, `remove_implausible_measures`, in mid-2025
  development; unconditional in 1.1.0).
* AM §3.2.3 p.8–9, AM table p.12, SAS: any child < 24 months measured standing gets +0.7 cm. No
  WHO document says that height under 9 months is ignored.
* **Reference: WHO mode adds 0.7 cm; compat follows anthro.** Impact: 175 cases.csv rows (tag
  `ht_under9mo` plus grid rows with a standing measure) — HAZ, WHZ, BAZ differ by up to 1.06 z; 1 WHZ becomes NA when 44.6 cm is no longer lifted over the
  45 cm WFL floor. survey: none (measure always blank).

### A3. anthro WFL/WFH interpolation bracket bug (`trunc(lenhei*10 + 1)`)
* anthro computes `low = trunc(lenhei*10)/10`, `upp = trunc(lenhei*10 + 1)/10` in IEEE double.
  When lenhei*10 lies just below an integer, `lenhei*10 + 1` rounds **up** to the next integer and
  `upp = low + 0.2`. Example: length 103.1 cm measured lying at ≥ 731 d → 103.1 − 0.7 =
  102.39999999999999; low = 102.3, upp = **102.5**, diff = 0.99999999999994 → anthro effectively uses
  the 102.5 cm LMS for a 102.4 cm child. Verified in R (anthro 1.1.0): weight 10 kg, boy 760 d:
  `lenhei=103.1, measure="l"` → zwfl −5.59, `lenhei=102.4, measure="h"` → −5.57.
* Not a WHO rule; SAS interpolates with exact table slopes. **Reference: exact; compat replicates
  the bug** (needed to match anthro to 1e-13 on ids 282 and 9128 of cases.csv, |Δz| = 0.017–0.021).
  Only triggered by the ±0.7 adjustment (or by inputs with ≥ 2 decimals); 0 survey rows.

### A4. anthro applies "measure ≤ 0 → NA" only to age-based indicators
* anthro WFL path: weight = 0 is accepted and yields z ≈ −15 (restricted formula with y = 0);
  BMI path: length = 0 gives BMI = Inf → zbmi = Inf; a **negative** length gives a positive BMI and
  a finite zbmi (length is squared) while zlen is NA. (cases ids tagged `missing:weight=0`,
  `missing:lenhei=0`, `missing:lenhei=-75`.)
* WHO mode: any measurement ≤ 0 → NA for every indicator using it. compat replicates anthro.

### A5. Out-of-vocabulary inputs abort the whole anthro call
anthro validates the entire vector: one sex = 3, measure = "x", oedema code outside
{n,y,N,Y,1,2} or one negative age makes `anthro_zscores` stop with an error, so **no** z-scores are
returned for any child in the batch. (Discovered when an earlier cases.csv draft contained such
rows; they were removed from cases.csv so that one row cannot wipe out a library's whole run.)

## B. Places where the WHO report is silent and the reference follows operational WHO software

### B1. Rounding non-integer age to a table day
TR1/TR2 never say how to look up a non-integer age. AM §3.2.1 p.8 (730.5 d "will derive 731 days"),
SAS (`round()`, half away from zero) and anthro (`round_up`, half up) all round to the nearest day
with halves up. **Reference: round half up, no interpolation between days.** Alternatives seen in
the wild — floor (completed days), half-to-even (R/Python `round`), interpolating LMS between days,
or converting to months and using monthly tables — give different z for x.5 ages; cases tag
`age_half:*` (k+0.5, k+0.4999, k+0.5001; even and odd k).
Survey impact: ages = months·30.4375 end in exactly .5 whenever months ≡ 8 (mod 16): 8, 24, 40, 56
months → 243.5, 730.5, 1217.5, 1704.5 d. In survey.csv that is **1,917 children (8.4 %)**, of which
722 are at 730.5 d = exactly 24 months, where half-up gives day 731 (height tables, WFH) but
floor/half-to-even gives day 730 (length tables, WFL) — a different table, not just a different row.

### B2. Which age decides length vs height
The rounded day (730.5 → 731 → height-based) in AM, SAS and anthro; TR1 only says "length-based
interval ends at 730 days". Reference: rounded day. Tag `switch:730.5`.

### B3. Blank measure with known age
AM describes only conversions for a *known* wrong position. SAS imputes the position from age and
adjusts nothing; anthro leaves it NA and adjusts nothing. **Reference: no adjustment, table by age
(i.e. assume length if < 731 d, height if ≥ 731 d)** — confirmed against anthro on all 22,756 survey
rows (max |Δz| 1.4e-12). Libraries that instead require `measure`, or that *always* adjust (e.g.
assume "l" when blank), will differ for blank-measure rows (all of survey.csv).

### B4. Age unknown
AM §3.2.3 p.9 / §1.1: table from measure, or < 87 cm → WFL else WFH when measure is blank; no
±0.7 conversion (AM §3.3.1); only WHZ computable (AM §3.2.1 p.8). SAS and anthro do the same
(anthro returns zwfl for age NA even though its validity test contains `age_in_months < 60`, because
the NA comparison is skipped by R's logical subsetting). Reference = all three. Tag `noage:*`.

### B5. Interpolation between 0.1 cm rows
TR1/AM silent (tables "in 0.1 cm"; AM allows 2-decimal lengths). SAS and anthro interpolate L, M, S
linearly. **Reference: linear interpolation of L, M, S** (SPEC agrees). Impact of alternatives at
x.x5 cm: rounding the length to the nearest 0.1 cm instead changes z by up to **0.041**;
interpolating the two z-scores instead of L/M/S differs by ≤ 0.00013. Tags `wl_midway`,
`wl_offgrid`.

### B6. WFL/WFH outside 45–110 / 65–120 cm
TR1 p.xviii, AM and anthro: NA outside the range (inclusive bounds, on the standardised value, no
switch to the other table). **WHO's own igrowup SAS macro has no range check** and extrapolates using
the slope of the nearest table segment (or a stale segment from the previous sex/table), i.e. it
returns z-scores outside the defined range. Reference: NA. Tags `wl_edge:*` (incl. 44.3 h → 45.0
and 109.3 h → 110.0, 65.7 l → 65.0, 120.7 l → 120.0 which are inside only after adjustment).

### B7. Restricted application for ACFA, TSFA, SSFA (and not for HCFA, L/HFA)
TR2 ch.7 pp.210–212: yes for AC and both skinfolds. Confirmed numerically: WHO's published SD4/SD4neg
columns are matched by the restricted rule and missed by up to 24.3 mm (girls' SSFA) by plain LMS
(VALIDATION.md). HCFA and L/HFA have L ≡ 1, so restricted vs not is mathematically identical.
Libraries that skip the restriction for weight indicators or skinfolds differ only for |z| > 3
(tag `extreme:*`), but there by a lot (e.g. tens of z units for skinfolds at z ≈ 8).

### B8. Rounding of z to 2 decimals (and flagging after rounding)
TR1 is silent; every WHO tool rounds output to 2 dp (AM p.10, SAS l.869–876, anthro) and applies
flags (|z| > 5 etc.) and prevalence cut-offs to the rounded value. The reference outputs full
precision (SPEC); `--round2` reproduces WHO rounding (identical to anthro's rounded output in all
26,122 × 8 cells). Impact on classification, survey, WHO mode: classifying on the rounded instead of
the exact z flips 28 WAZ, 45 HAZ, 19 WHZ and 23 BAZ children (cut-offs −3/−2/+2/+3), i.e. ~0.1 %
per indicator; e.g. z = −3.004 is "severe" exactly but "−3.00 → not < −3" after rounding. Tags
`near_*:5e-3`. **When scoring libraries, a 2-dp-rounding library should be judged against
`--round2`, not counted as a numerical error.**

### B9. Worked example in TR1 p.304 carries rounding error
TR1's example child 2 (BMI 12.0, 28-month boy) gives z* = −3.76 using SD values pre-rounded to 2 dp;
the exact value is −3.7508 (→ −3.75). Child 1: 3.40 (exact 3.4041), child 3: 2.37 (exact 2.3652).
A library "validated" against the report example may be off by 0.01.

### B10. ACFA/TSFA/SSFA lower age
AM: "3 to 60 completed months" (3 completed months would be ≥ 91.31 d, i.e. day 92); the WHO
tables, SAS and anthro all start at day 91. Reference: from day 91 (the table). Tag
`age_bound:90/91/90.5`.

### B11. Data-entry plausibility ranges
AM §3.2.3 p.8 lists entry limits (weight 0.9–58 kg, length 38–150 cm, HC 25–64, MUAC 6–35,
skinfolds 1.8–40 mm) enforced by the PC software's entry form. anthro ≤ 1.0.1 applied the weight and
length limits inside the WFL computation only; 1.1.0 removed them ("now also computed for
observations where weight or lenhei is outside the plausible ranges"). Reference: not applied (data
validation, not the z-score method). An anthro 1.0.1 user gets NA WHZ for weight < 0.9 kg.

### B12. Oedema
Only WFA, WFL/WFH and BMIFA are suppressed (AM §3.2.2, SAS, anthro); ACFA is not, although MUAC is
also affected by oedema clinically. Reference follows WHO. Prevalence rule "count oedema as < −3 SD"
is out of scope.

### B13. Non-standard sources of error not in WHO documents
* SPSS igrowup stores AC/HC/SS/TS LMS as float32 (rel. error ≤ 5.9e-8, |Δz| ≲ 1e-6).
* WHO expanded xlsx SD columns are rounded to 3 dp with round-half-even on the binary value (1,348
  of 1,363 exact ties went to even, 15 up), so reproducing them needs that rounding rule.
