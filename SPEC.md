# Growth Z-Score Audit — harness interface spec

Goal: differential-test every runnable open-source implementation of the **WHO Child Growth
Standards (2006, 0–60 months)** z-scores (later: WHO 2007 5–19y references, CDC 2000/2022)
against a high-precision reference implementation of WHO's published method, and quantify
how often implementations disagree on **clinical classification** (SAM/MAM/normal, stunting,
overweight) — the decisions that drive therapeutic-feeding admission and survey prevalence.

## Input: `cases/cases.csv`

| column | meaning |
|---|---|
| `id` | integer case id |
| `sex` | `1` = male, `2` = female |
| `age_days` | exact age in days (decimal allowed; integer for most cases). Blank = unknown |
| `weight_kg` | weight in kg (blank = missing) |
| `lenhei_cm` | length/height in cm as measured (blank = missing) |
| `measure` | `l` = recumbent length, `h` = standing height, blank = unknown |
| `oedema` | `n` or `y` |
| `headc_cm`, `muac_cm`, `tsf_mm`, `ssf_mm` | optional (blank = missing) |
| `tag` | free text describing why the case exists (e.g. `grid`, `near_whz_-3`, `switch_730`) — adapters ignore it |

## Output: `results/<impl>.csv`

Columns: `id,waz,haz,whz,baz,hcz,acz,tsz,ssz` — z-scores as decimals with **full available
precision** (do not round unless the library itself rounds; if it does, note it). Blank = the
library returned NA/None/error for that indicator. `whz` is weight-for-length *or*
weight-for-height, whichever the library selects. `haz` is length/height-for-age.

Unsupported indicator → leave the column blank AND list it in NOTES.md.

## Adapter layout

`adapters/<impl>/run.sh <cases.csv> <out.csv>` — self-contained, idempotent. R adapters run
inside docker image `rocker/r-ver:4.4.2` (mount the repo at /work). Python adapters use a venv
at `adapters/<impl>/.venv` (gitignored). Pin exact library versions.

`adapters/<impl>/NOTES.md` must record: library name, exact version / commit, source URL,
license, language, how inputs were mapped (e.g. "library takes age in months: we pass
age_days/30.4375"; "library has no measure param, so we pre-adjust ±0.7 cm" — prefer passing
raw inputs and letting the library do its own adjustment when it supports it), which
indicators are supported, and any crashes.

**Principle: call each library the way its documentation tells a typical user to.** We are
measuring what real users get, not what an expert could coax out. When the documented API is
ambiguous, use the most natural reading and record it.

## Reference

`reference/` — Python, exact/high-precision (mpmath, 50 digits) implementation of the WHO
method from primary sources (WHO 2006 Methods & Development report; WHO anthro manual):
LMS z = ((y/M)^L − 1)/(L·S); restricted application beyond ±3 SD for weight-based indicators
(WFA, WFL, WFH, BMI, and for ACFA/TSFA/SSFA per WHO); age in days 0–1856; length/height
±0.7 cm adjustment at 731 days (<731 days → length, ≥731 → height); WFL defined 45–110 cm,
WFH 65–120 cm; linear interpolation of L, M, S at non-tabulated lengths/heights; oedema →
weight-based z-scores NA. Every rule cites its source page/section in reference/RULES.md.
