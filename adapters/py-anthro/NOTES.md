# py-anthro

- **Library:** anthro (PyPI) = Python port of the flame-cai `@flame-cai/anthro` JS library
  (the PyPI `anthro` package *is* the flame-cai library; there is no separate one).
- **Version:** 1.1.1 (PyPI; `anthro.__version__` reports `"unknown"` because it looks for a
  repo-level VERSION file that is not in the wheel)
- **Source:** https://github.com/flame-cai/anthro — https://pypi.org/project/anthro/ — https://flame-cai.github.io/anthro
- **License:** MIT
- **Language:** Python (≥3.8; run under CPython 3.14.6). Installs cleanly, no deps.
- Tables: "day-indexed tables extracted from R package anthro v1.1.0" (bundled JSON).

## How it is called (README)

`anthro.compute({...})` in default `mode='day'` with `sex` (we pass `'1'`/`'2'`, which the
library accepts), `age_days`, `weight_kg`, `height_cm`, `muac_cm`, `measure`, `oedema`;
z-scores read from `z_wfa`, `z_lhfa`, `z_wflh`, `z_bmi`, `z_acfa`.

## Input mapping

| field | mapping |
|---|---|
| age | `age_days` passed raw (float). Library does `round(float(age_days))` — Python banker's rounding (400.5 → 400, 401.5 → 402). |
| measure | `'L'`/`'H'` passed; blank → key omitted → library infers **`L` if days < 730 else `H`** (note the 730, not 731, boundary). |
| oedema | passed as bool. **The library only adds a warning; all z-scores (incl. WFA, WFLH, BMI) are still returned.** |
| muac | `muac_cm` passed. |
| hc, tsf, ssf | not supported → blank. |

## Indicators

waz, haz, whz (WFL/WFH), baz, acz. **Not supported:** hcz, tsz, ssz.

## Quirks observed in the code

- **Rounds every z to 4 dp** (`round(z, 4)`), float.
- **MAX_AGE_DAYS = 1826** ("5 × 365.25 rounded down"): ages 1827–1856 d get no z-scores at all (all indicators return an "Age > 60 months" string → blank).
- **WFL/WFH table choice uses days < 730** (WHO: < 731) → day 730 is scored on WFH.
- **±0.7 cm adjustment is applied to LHFA and BMI only, not to WFL/WFH**: WFLH always uses the raw `height_cm`, whatever `measure` says. LHFA compares measure with the table row's `loh` flag.
- **Restricted LMS (SD23 rule) is applied to every indicator, including LHFA** (no-op numerically for L = 1).
- **Out-of-range heights leak in:** `_lookup_cm` rounds to 0.1 cm and, if absent, tries ±0.1 and ±0.2 cm neighbours, so e.g. a 44.8 cm child is scored on the 45.0 cm row (and 120.2 on 120.0) instead of NA.
- WFLH falls back to the other table (WFH↔WFL) when the height is outside the primary one's range.
- Age missing → every age-dependent indicator *and* WFLH return early (no z), even though WFLH needs no age.
- ACFA requires day ≥ 91.

## Crashes / exceptions

No exceptions (missing values come back as descriptive strings → blank).

- sample.csv: 5 rows with age 1829–1854 d → no z at all; acz blank for 12 rows (no MUAC or age < 91 d / > 1826 d).
- survey.csv / cases.csv: see "Run log" below.

## Run log (2026-12-06/07, machine under heavy load ~20-35)

stderr of `run.sh` (exception counts per indicator; `wall`/`user` seconds from /usr/bin/time).

cases.csv (26,122 rows) → results/py-anthro.csv:
```
anthro: 26122 rows -> /home/frost/growth-audit/results/py-anthro.csv; null z per col: {'waz': 1362, 'haz': 1364, 'whz': 3066, 'baz': 1850, 'acz': 6598}
anthro wall=17.08 user=2.73
```

survey.csv (22,756 rows) → results-survey/py-anthro.csv:
```
anthro: 22756 rows -> /home/frost/growth-audit/results-survey/py-anthro.csv; null z per col: {'acz': 18750, 'haz': 421, 'whz': 594, 'baz': 421, 'waz': 420}
anthro wall=16.47 user=1.69
```
