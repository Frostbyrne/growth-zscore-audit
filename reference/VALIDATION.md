# Validation of the reference (`who2006.py`)

Summary: the LMS tables are identical across all six WHO distributions; the reference reproduces
WHO's published SD tables (250,704 cells, all differences are exact .0005 rounding ties), WHO's own
igrowup SAS macro output (3,318 z-scores, 100 % identical at 2 dp), and — in `--anthro-compat`
mode — the WHO `anthro` R package 1.1.0 to ≤ 6.5e-11 on 49,078 children (unrounded) and in
100 % of cells of its rounded public output. Every WHO-mode vs anthro difference is explained by a
documented rule (AMBIGUITIES A1–A4).

## 1. LMS tables — six sources, value by value (`build_tables.py` → `tables/CROSSCHECK.txt`)

| compared with canonical (anthro v1.0.1 data-raw) | rows | differing values |
|---|---|---|
| WHO expanded xlsx, cdn.who.int (18 files) | all 23,346 | **0** |
| WHO igrowup SAS `.sas7bdat` (2007) | all | **0** |
| WHO igrowup SPSS `.sav` (2007) | all | 0 beyond float32 storage (≤ 5.9e-8 rel.) |
| anthro v1.0.1 R/sysdata.rda | all | **0** |
| anthro 1.1.0/HEAD data-raw + sysdata.rda | 0..1826 d | **0** (rows 1827..1856 deleted, A1) |

## 2. Reproducing WHO's published SD tables (`validate_sd_tables.py` → `validation_sd_tables.txt`)

For every row of the 18 WHO expanded z-score xlsx files (all 9 indicators × 2 sexes, ages 0–1856 d /
lengths 45–110 / heights 65–120 cm in 0.1 cm), the −4, −3, −2, −1, 0, +1, +2, +3, +4 SD values were
computed from tables/*.csv with `who2006.inverse()` (restricted rule for WFA, WFL, WFH, BMI, ACFA,
TSFA, SSFA):

* 250,704 cells; max |published − computed| = **0.0005** (half a unit of the 3rd decimal).
* After rounding to 3 dp with round-half-even: 31 mismatches, **all exact .xxx5 ties** of SD0 = M
  (M has 4 decimals) — WHO's rounding of the binary double went the other way. 0 non-tie mismatches.
* The ±4 SD columns are only reproduced with the **restricted** rule. Plain LMS would miss by up to
  0.68 kg (WFA boys), 1.28 kg (WFA girls), 0.46 kg/m² (BMI), 0.53 kg (WFH), 0.29 cm (ACFA), 2.8 mm
  (TSFA), 24.3 mm (SSFA girls). For L/HFA and HCFA (L = 1) both give the same value (diff 0.0005 =
  rounding). This confirms R4 and that WHO applies the restriction to ACFA/TSFA/SSFA too.

## 3. WHO igrowup SAS macro output (`igrowup_check/check_igrowup.py` → `igrowup_check/igrowup_check.txt`)

WHO ships `survey.sas7bdat` (498 children; ages in months, 45 lying ≥ 24 mo, 2 standing < 24 mo,
23 blank measure, 6 oedema, 4 aged 60.2–60.8 months) with the macro's output `survey_z_st.csv`
(z rounded to 2 dp). Reference (WHO mode, age_days = months × 30.4375), rounded half-up to 2 dp:

| | WAZ | HAZ | WHZ | BAZ | HCZ | ACZ | TSZ | SSZ |
|---|---|---|---|---|---|---|---|---|
| both non-NA | 489 | 475 | 467 | 468 | 94 | 446 | 443 | 436 |
| identical | 489 | 475 | 467 | 468 | 94 | 446 | 443 | 436 |
| NA mismatch | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

This includes the 4 children aged 1832–1852 d, for whom WHO's macro (and the reference) produce
z-scores but anthro returns NA (A1).

## 4. WHO `anthro` R package (`anthro_check/run_anthro.R`)

Pinned: anthro **1.1.0** (CRAN tarball, 2026-01-29; same R code as GitHub b776d8a), survey 4.4.2,
R 4.4.2 in `rocker/r-ver:4.4.2`. Run twice per input: the public API (anthro rounds z to 2 dp
itself) and a copy with the two `round(zscore, digits = 2L)` calls removed via `assignInNamespace`
(so arithmetic can be compared). Inputs passed raw (age in days, `measure`/`oedema` as given, blank
measure → NA) — anthro does its own adjustment.

```
docker run --rm --user $(id -u):$(id -g) -v $PWD:/work rocker/r-ver:4.4.2 \
  Rscript /work/reference/anthro_check/run_anthro.R cases/cases.csv reference/anthro_check/out/cases
python3 reference/compare.py reference/out/cases_compat.csv reference/anthro_check/out/cases_unrounded.csv --tol 1e-9
```

### 4a. `--anthro-compat` vs anthro (max |Δz| over cells where both non-NA; NA patterns)

| input | rows | WAZ | HAZ | WHZ | BAZ | HCZ | ACZ | TSZ | SSZ | NA mismatches |
|---|---|---|---|---|---|---|---|---|---|---|
| cases/sample.csv | 200 | 2.9e-13 | 5.1e-15 | 4.4e-14 | 1.5e-11 | 8.2e-15 | 4.2e-13 | 2.3e-13 | 4.4e-15 | 0 |
| cases/cases.csv | 26,122 | 6.5e-11 | 7.1e-15 | 7.5e-14 | 5.4e-12 | 9.8e-15 | 1.3e-11 | 7.2e-12 | 1.7e-14 | 0 |
| cases/survey.csv | 22,756 | 1.4e-12 | 5.8e-15 | 3.6e-14 | 4.4e-14 | – | 4.6e-13 | – | – | 0 |

The residuals are anthro's own double-precision error (largest at extreme |z| in the restricted
region, e.g. WAZ 6.74 at id 25224: anthro 6.73714914744, exact 6.73714914738). **A double-precision
implementation of the WHO method can legitimately be ~1e-10 off; use tolerance ≥ 1e-9 for
"numerically exact".**

`--anthro-compat --round2` vs anthro's public (rounded) output: **identical in 100 % of cells**
(sample 1,600, cases 208,976, incl. NA pattern and the `Inf` BAZ for length 0).

### 4b. WHO mode vs anthro (cases.csv 26,122 rows; survey.csv 22,756 rows)

Every difference falls in one of these classes (counts are rows; cases.csv tags in brackets):

| cause | cases.csv | survey.csv |
|---|---|---|
| A1 age ≥ 60.0 months (1826.25–1856 d): anthro NA, WHO value | 456 rows, all indicators [`grid`, `age_bound`, `age_half`, `survey_age`, `oedema`] | **170–173** (children recorded at exactly 60 months) |
| A2 standing height < 9 months: no +0.7 cm in anthro | 175 rows: HAZ, BAZ, WHZ value diffs (max 1.06 z), 1 WHZ NA [`ht_under9mo`, `grid`, `age_half`] | 0 |
| A3 anthro trunc(x·10+1) bracket bug | 2 WHZ (|Δz| 0.017, 0.021) | 0 |
| A4 anthro accepts weight 0 / length ≤ 0 in WFL/BMI | 6 rows: 2 WHZ, 4 BAZ (WHO NA) [`missing`] | 0 |

These 639 rows are all of them (script-classified; nothing unexplained). No other differences: in particular all `near_*` cutoff cases, `switch`, `wl_edge`, `noage`,
`oedema`, `extreme` and `wl_midway/offgrid` rows agree to < 1e-9.

## 5. Worked examples in TR1 p.304 (BMI-for-age, boys)

| child | report | reference (exact) |
|---|---|---|
| 1: 44 mo, BMI 20.5 (z_ind 3.37 > 3) | 3.40 | 3.4041454724 |
| 2: 28 mo, BMI 12.0 (z_ind −3.83 < −3) | −3.76 | −3.7507623046 (report used 2-dp-rounded SD values; AMBIGUITIES B9) |
| 3: 52 mo, BMI 18.8 | 2.37 | 2.3652092742 |

## 6. Determinism / reproduction

```
reference/fetch_sources.sh                       # downloads, sha256 in reference/sources.sha256
reference/.venv/bin/python -I reference/build_tables.py
reference/.venv/bin/python -I reference/validate_sd_tables.py
reference/.venv/bin/python -I reference/igrowup_check/check_igrowup.py
reference/.venv/bin/python cases/gen_cases.py     # seed 20261206; byte-identical on rerun (verified)
reference/.venv/bin/python reference/who2006.py cases/cases.csv results/reference.csv
reference/.venv/bin/python reference/who2006.py cases/cases.csv results/reference-anthrocompat.csv --anthro-compat
```
Python deps (reference/.venv): mpmath 1.4.1 (the only runtime dependency of who2006.py), pandas
3.1.2, openpyxl 3.1.5, pyreadstat 1.3.8 (table building/validation only). Runtime ≈ 4 min for
26k rows (mpmath, 50 digits).
