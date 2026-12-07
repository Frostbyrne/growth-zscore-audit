# py-pygrowthstandards

- **Library:** pygrowthstandards (Yannngn) — WHO + INTERGROWTH-21st
- **Version:** 0.1.3 (PyPI; latest)
- **Source:** https://github.com/Yannngn/pygrowthstandards — https://pypi.org/project/pygrowthstandards/
- **License:** MIT
- **Language:** Python (≥3.11; run under CPython 3.14.6). Installs cleanly (pandas, numpy, scipy, matplotlib, xarray, pyarrow).

## How it is called (README "Functional Approach")

`from pygrowthstandards import functional as F; F.zscore(measurement, value, sex, age_days=...)`
with measurement `"weight"`, `"stature"`, `"head_circumference"`, `"body_mass_index"`, sex `"M"`/`"F"`.

The README's other ("Object-Oriented") API cannot be used: `Patient(...)` → `Calculator()`
opens the cwd-relative path `data/pygrowthstandards_<ver>.parquet` → **`FileNotFoundError`**
outside the source checkout. (Its `Calculator._filter_measurement_data` also filters only by
measurement type and x-type, not by sex or source.)

## Input mapping

| field | mapping |
|---|---|
| age | `age_days` passed raw (float allowed). Non-tabulated ages → interpolation (`interp1d`, cubic over the 5 nearest points). Integer ages hit the day tables exactly. |
| measure | no parameter — **ignored**; `stature` table switches length→height at day 731 (age groups 0-2 / 2-5); no ±0.7 cm adjustment. |
| WFL/WFH | The data contain WFL/WFH (stored as measurement `weight` with x = stature), but **no public API reaches them**: the aliases `weight_stature`/`wfl`/`wfh` resolve to an age x-axis and always raise `InvalidChoicesError`. We call `F.zscore("weight_stature", w, sex, age_days=age)` so the failure is logged → whz always blank. |
| BMI | `body_mass_index` with `w/(h/100)^2` (raw lenhei). |
| hc | `head_circumference`. |
| sex | anything other than `"M"`/`"F"` silently becomes female (`sex.lower() if sex in ["M","F"] else "f"`). |
| oedema | not supported — ignored. |
| muac/tsf/ssf | not supported → blank. |

## Indicators

waz, haz, baz, hcz. **Not supported / unreachable:** whz, acz, tsz, ssz.

## Quirks observed in the code

- **Float arithmetic, no rounding.**
- **Most non-integer ages crash**: e.g. `F.zscore('weight', 9.5, 'M', age_days=365.25)` raises `ValueError('Expect x to be a 1D strictly increasing sequence.')` from its interpolation step, while 365, 365.0 and 400.5 work. On survey.csv (ages = months × 30.4375) this blanked waz/haz/baz for 21,180 of 22,756 rows. Root cause not traced; integer-day cases are unaffected.
- **No restricted LMS (±3 SD rule)** for any indicator.
- **L == 0 branch is wrong**: uses `(value/M − 1)/S` instead of `ln(value/M)/S` (only matters if a table row has L exactly 0).
- **Ages 1827–1856 d fail**: `get_keys` switches to the 5–19 y "growth" table for age_days > 5×365.25 = 1826.25, but that table starts at day 1857 (the WHO 2006 rows 1827–1856 are filed under "child_growth"/age group "5-10" and never selected) → `NoReferenceDataException`; head circumference raises `ValueError("No reference ... after 5 years")`.
- **Very slow**: each `F.zscore` call filters the whole reference DataFrame (pandas) and rebuilds a GrowthTable. sample.csv: 200 rows in 22 s CPU (~9 rows/CPU-s, ~4 z-scores per row); under this machine's load (~20–35) that is about 2 rows/s wall-clock, so cases.csv (26k rows) takes about 45–50 CPU-min, roughly 1.5–3.5 h wall.

## Crashes / exceptions

- sample.csv (200): whz `InvalidChoicesError` ×195 + `ValueError` ×5 (age > 5 y check fires first); waz/haz/baz `NoReferenceDataException` ×5 and hcz `ValueError` ×5 (the 5 cases aged 1829–1854 d).
- survey.csv / cases.csv: see "Run log" below.

## Run log (2026-12-06/07, machine under heavy load ~20-35)

stderr of `run.sh` (exception counts per indicator; `wall`/`user` seconds from /usr/bin/time).

cases.csv (26,122 rows) → results/py-pygrowthstandards.csv:
```
RESTARTED 2026-12-07 (detached with setsid/nohup): the first run was killed by a task time limit before finishing.
Command (from the repo root):
  adapters/py-pygrowthstandards/run.sh cases/cases.csv results/py-pygrowthstandards.csv
stderr was redirected to /tmp/ga-cases-pygrowthstandards.log.
```

survey.csv (22,756 rows) → results-survey/py-pygrowthstandards.csv:
```
pygrowthstandards: 22756 rows -> /home/frost/growth-audit/results-survey/py-pygrowthstandards.csv
  exception baz NoReferenceDataException: 13
  exception baz ValueError: 21180
  exception haz NoReferenceDataException: 13
  exception haz ValueError: 21180
  exception waz NoReferenceDataException: 13
  exception waz ValueError: 21181
  exception whz InvalidChoicesError: 22335
  exception whz ValueError: 420
pygrowthstandards wall=6565.57 user=1644.61
```
