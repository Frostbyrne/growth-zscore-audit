# py-rcpchgrowth

- **Library:** rcpchgrowth (Royal College of Paediatrics and Child Health), `reference="who"`
- **Version:** 4.6.6 (PyPI; latest). Originally audited at 4.6.5; 4.6.6 fixes the day-1827 girls height-for-age row (#136).
- **Source:** https://github.com/rcpch/rcpchgrowth-python — https://pypi.org/project/rcpchgrowth/ — docs https://growth.rcpch.ac.uk/products/python-library/
- **License:** AGPL-3.0-or-later
- **Language:** Python (run under CPython 3.14.6). Installs cleanly (numpy, scipy, python-dateutil).

## How it is called (documented Measurement class)

One `Measurement(birth_date, observation_date, measurement_method, observation_value, sex,
reference='who')` per indicator; z = `.measurement['measurement_calculated_values']['chronological_sds']`
(gestation left at default → treated as 40 weeks, so corrected = chronological).
`measurement_method`: `weight`, `height`, `bmi`, `ofc`; sex `'male'`/`'female'`.

## Input mapping

| field | mapping |
|---|---|
| age | **Date-based API only.** We synthesise `birth_date = 2000-01-01`, `observation_date = birth_date + round_half_up(age_days)` days. Library decimal age = days / 365.25. Decimal ages are therefore rounded to whole days. |
| measure | no parameter — **ignored**. The WHO reference switches from the infant (length) to the child (height) dataset at decimal age 2.0 (day 731); no ±0.7 cm adjustment. |
| WFL/WFH | **not provided** by the library (no weight-for-length/height) → whz blank. |
| BMI | must be precalculated: `w/(h/100)^2` with raw lenhei. |
| hc | `ofc`. |
| oedema | not supported — ignored. |
| muac/tsf/ssf | not supported → blank. |
| age blank | Measurement needs dates → not called → blank. |

## Indicators

waz, haz, baz, hcz. **Not supported:** whz, acz, tsz, ssz.

## Quirks observed in the code

- **Float arithmetic, no rounding.**
- WHO 2006 data stored per day (0–730 infant, 731–1856 child, as decimal years); with integer-day ages every lookup is an exact match (no interpolation). Linear interpolation is used for WHO when not exact.
- **Restricted LMS (±3 SD) is applied to every measurement for age < 5 y** (`... or age < 5`), including height and OFC (no-op numerically for L = 1); for 5.0–5.08 y (days 1827–1856) only to weight and BMI.
- `Measurement()` also runs a plausibility check (|SDS| > 15 etc.); if it fails, an `observation_value_error` string is attached **but the SDS is still returned**, and we output it. The adapter counts these (stderr).
- Each `Measurement` does several linear scans of ~1,100-row tables → slow (~25 rows/s/indicator under load).

## Crashes / exceptions

- sample.csv (200): none; no `observation_value_error`.
- survey.csv / cases.csv: see "Run log" below.

## Run log (2026-12-06/07, machine under heavy load ~20-35)

stderr of `run.sh` (exception counts per indicator; `wall`/`user` seconds from /usr/bin/time).

cases.csv (26,122 rows) → results/py-rcpchgrowth.csv:
```
rcpchgrowth: 26122 rows -> /home/frost/growth-audit/results/py-rcpchgrowth.csv; None sds: {'hcz': 78, 'waz': 2, 'haz': 2, 'baz': 2}; sds returned with observation_value_error: {'waz': 183, 'baz': 155, 'haz': 710, 'hcz': 80}
  exception baz TypeError: 2
  exception baz ZeroDivisionError: 4
  exception waz TypeError: 2
  exception waz ZeroDivisionError: 1
rcpchgrowth wall=2631.29 user=800.56
```

survey.csv (22,756 rows) → results-survey/py-rcpchgrowth.csv:
```
rcpchgrowth: 22756 rows -> /home/frost/growth-audit/results-survey/py-rcpchgrowth.csv; None sds: {}; sds returned with observation_value_error: {'haz': 505, 'waz': 312}
rcpchgrowth wall=2647.21 user=577.34
```
