# py-pygrowup

- **Library:** pygrowup (original, Evan Wheeler)
- **Version:** 0.8.2 (PyPI sdist, last release; latest on PyPI as of 2026-12-06)
- **Source:** https://github.com/ewheeler/pygrowup — https://pypi.org/project/pygrowup/
- **License:** BSD
- **Language:** Python (run under CPython 3.14.6)
- **Install:** `pip install pygrowup` **fails** on modern pip: `setup.py` imports `six` but the
  sdist declares no build requirements, so the isolated build env has no `six`
  (`ModuleNotFoundError: No module named 'six'`). run.sh installs `six==1.17.0` +
  `setuptools==84.2.1` first and then `pip install --no-build-isolation pygrowup==0.8.2`.
  Package code itself runs fine on 3.14.

## How it is called (README "Typical usage")

`calc = Calculator()` with documented defaults (`adjust_height_data=False`,
`adjust_weight_scores=False`, `include_cdc=False`), then
`calc.wfa(weight, age, sex)`, `calc.lhfa(lenhei, age, sex)`, `calc.wfl|wfh(weight, age, sex, lenhei)`,
`calc.bmifa(bmi, age, sex)`, `calc.hcfa(headc, age, sex)`. Measurements passed as the CSV
strings (README passes strings); sex `'M'`/`'F'`.

## Input mapping

| field | mapping |
|---|---|
| age | Library takes **age in months**. The README obtains it via `helpers.date_to_age_in_months()`, which returns `str(int(days / 30.4375))` (completed whole months). We pass exactly that: `str(int(age_days / 30.4375))`. (Set `PYGROWUP_AGE_MODE=fractional` to pass `age_days/30.4375` instead; not used for results.) |
| measure | No measure parameter. **Ignored.** No ±0.7 cm adjustment for lhfa/bmifa (`adjust_height_data` only affects wfh, and is off by default). |
| WFL vs WFH | Caller must pick the method. We pick by WHO age rule: `age_days/30.4375 < 24` → `wfl`, else `wfh`; if age blank: measure `l`→wfl / `h`→wfh; if also blank: lenhei < 87 → wfl. (But age is mandatory anyway — see below.) The library then re-routes by height: `wfl` with height > 86 cm uses the WFH table; `wfh` with height < 65 cm uses the WFL table. |
| BMI | not computed by the library; we pass `weight / (lenhei/100)^2` (raw lenhei). |
| oedema | not supported — ignored (weight-based z-scores are still returned for oedema cases). |
| muac / tsf / ssf | not supported → `acz`, `tsz`, `ssz` blank. |
| age blank | every method asserts `age_in_months is not None` → AssertionError → blank, including wfl/wfh. |

## Indicators

waz, haz, whz (WFL/WFH), baz, hcz. **Not supported:** acz, tsz, ssz.

## Quirks observed in the code (not judged against the reference)

- **Rounds every z-score to 2 dp** (`zscore.quantize(Decimal('.01'))`, ROUND_HALF_EVEN). Output values are the library's `Decimal` → `str`.
- **Decimal arithmetic** (28-digit default context) for z = ((y/M)^L − 1)/(S·L).
- **Age resolution is coarse:** age ≤ 13 weeks → weekly tables with week = floor(age_months × 30.4374 / 7) (note 30.4374, not 30.4375); otherwise monthly tables with month = floor(age_months). With the helper's integer months, a child of 0–29 days is looked up at week 0, 30–60 days at week 4, 61–91 days at week 8, then monthly. No interpolation between months.
- **WFL/WFH by height:** height rounded to the nearest 0.5 cm (table resolution of the bundled JSON) — no interpolation. Heights < 45 or > 120 raise InvalidMeasurement.
- **Restricted LMS (±3 SD rule) is OFF by default** (`adjust_weight_scores=False`; README explicitly recommends leaving it off for live data). So weight-based z beyond ±3 are raw LMS values.
- `wfl()` subtracts 0.7 from the *measurement* (the weight) when 65.7 < weight < 120.7 — i.e. the intended length adjustment is applied to the wrong variable (never triggers for real child weights).
- lhfa uses a single 0–5 y table; no length/height adjustment at 24 months.

## Crashes / exceptions

Counts are of exceptions caught per indicator (→ blank).

- sample.csv (200): none.
- survey.csv / cases.csv: see "Run log" below.

## Run log (2026-12-06/07, machine under heavy load ~20-35)

stderr of `run.sh` (exception counts per indicator; `wall`/`user` seconds from /usr/bin/time).

cases.csv (26,122 rows) → results/py-pygrowup.csv:
```
pygrowup: 26122 rows -> /home/frost/growth-audit/results/py-pygrowup.csv; age_mode=helper
  exception baz AssertionError: 390
  exception baz AttributeError: 48
  exception baz InvalidMeasurement: 4
  exception baz ZeroDivisionError: 2
  exception haz AssertionError: 390
  exception haz DataNotFound: 48
  exception haz InvalidMeasurement: 4
  exception hcz AssertionError: 388
  exception hcz DataNotFound: 48
  exception hcz InvalidMeasurement: 2
  exception waz AssertionError: 390
  exception waz DataNotFound: 48
  exception waz InvalidMeasurement: 4
  exception whz AssertionError: 390
  exception whz InvalidMeasurement: 1419
pygrowup wall=100.00 user=20.36
```

survey.csv (22,756 rows) → results-survey/py-pygrowup.csv:
```
pygrowup: 22756 rows -> /home/frost/growth-audit/results-survey/py-pygrowup.csv; age_mode=helper
  exception baz AttributeError: 420
  exception haz DataNotFound: 420
  exception waz DataNotFound: 420
  exception whz InvalidMeasurement: 593
pygrowup wall=133.99 user=15.10
```

## Verification change (2026-12-07)

WFL/WFH choice changed from `age_days < 731` (unrounded) to `age_days/30.4375 < 24`, which is
exactly WHO's rule (rounded day < 731; 730.5 d = 24.0 months → WFH). The old rule sent 730.5-d
children (722 in survey.csv) to WFL — an adapter artefact. cases + survey re-run.
See verification/_shared/pygrowup-family.md.
