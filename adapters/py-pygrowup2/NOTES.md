# py-pygrowup2

- **Library:** pygrowup2 (Jon Baldivieso; rewrite of pygrowup with day-level tables)
- **Version:** 1.0.0 (PyPI wheel; only release)
- **Source:** https://github.com/jbaldivieso/pygrowup2 — https://pypi.org/project/pygrowup2/
- **License:** BSD-3-Clause
- **Language:** Python (requires ≥3.10; run under CPython 3.14.6). Installs cleanly.
- **Import name collision:** the distribution is `pygrowup2` but it installs the top-level
  package **`pygrowup`** (same name as the original library), so the two cannot share an env.

## How it is called (README "Usage")

`obs = Observation(sex=Observation.MALE|FEMALE, age_in_days=age_days)`, then
`obs.wfa(w)`, `obs.lhfa(h, recumbent=...)`, `obs.wfl(w, h)` / `obs.wfh(w, h)`, `obs.bmifa(bmi)`,
`obs.hcfa(hc)`, `obs.acfa(muac)`, `obs.tsfa(tsf)`, `obs.ssfa(ssf)`. Measurements passed as `Decimal(csv_string)`.

## Input mapping

| field | mapping |
|---|---|
| age | `age_in_days=age_days` passed raw (float). The library does `int(age_in_days)` → **decimal ages are truncated (floored)** to whole days. |
| measure | `lhfa(h, recumbent=True)` for `l`, `recumbent=False` for `h`. **Blank measure → we call `lhfa(h)` with the library default `recumbent=False`, i.e. the library assumes a standing height and, for t < 730 days, adds +0.7 cm** (`auto_adjust=True` default). For t ≥ 730 and recumbent it subtracts 0.7. |
| WFL vs WFH | Caller picks. We use the WHO age rule on the age rounded to the nearest day, halves up (`floor(age_days+0.5) < 731` → `wfl`, else `wfh`; *changed 2026-12-07 in verification: previously the unrounded age was used, which sent 730.5 d to WFL*); age blank → measure, then lenhei < 87. Height passed raw: **wfl/wfh do no ±0.7 adjustment**. wfl accepts 45–110, wfh 65–120 (after rounding height to 0.1 cm, ROUND_HALF_EVEN) — no cross-over to the other table. |
| BMI | not computed by the library (README: "BMI must be calculated separately"); we pass `Decimal(w)/(Decimal(h)/100)^2` with raw (unadjusted) lenhei. |
| oedema | not supported — ignored. |
| muac (cm), tsf, ssf (mm) | passed directly. |

## Indicators

All 8: waz, haz, whz, baz, hcz, acz, tsz, ssz.

## Quirks observed in the code

- **Rounds to 2 dp**: the first-pass z is `quantize(Decimal('.01'))` *before* the |z| > 3 test, and the restricted-LMS result is quantized again. Output = `str(Decimal)`.
- **Decimal arithmetic** throughout (default 28-digit context), including `Decimal ** Decimal` powers.
- Restricted LMS (±3 SD) applied to wfa, wfl, wfh, bmifa, acfa, ssfa, tsfa (comment in code: skinfolds "appear" to pass tests with it). Decision uses the already-rounded z, so 3.004 → 3.00 is not adjusted.
- **Age-switch boundary is t ≥ 730** (`365 * 2`) for the lhfa ±0.7 adjustment, while the day tables switch length→height at 731. So day 730 with blank/`h` measure gets no adjustment but is scored on the length row.
- **Age 0 crashes:** `if age_in_days:` treats 0 as "not supplied", leaves `t=None`, then `if self.t < 0` raises `TypeError` → the whole Observation fails → every indicator blank for newborns at day 0.
- **Age blank crashes** the same way (`TypeError`), even though the docstring says wfl/wfh need no age → all indicators blank, including whz.
- Generous plausibility ranges raise `MeasurementOutOfRangeError`: e.g. BMI must be 5–60, weight 1–125 kg, height 10–200, hc 10–150, muac 3–40, skinfolds 1–30 mm (outside → blank).
- acfa/tsfa/ssfa require t ≥ 91 days (3 months) → blank below.
- Tables: per-day for t ≤ 1856 (age-based); wfl/wfh at 0.1 cm.

## Crashes / exceptions

- sample.csv (200): `baz MeasurementOutOfRangeError` ×2 (BMI < 5: ids with 1.00 kg/49.6 cm and 1.85 kg/62.3 cm).
- survey.csv / cases.csv: see "Run log" below.

## Run log (2026-12-06/07, machine under heavy load ~20-35)

stderr of `run.sh` (exception counts per indicator; `wall`/`user` seconds from /usr/bin/time).

cases.csv (26,122 rows) → results/py-pygrowup2.csv:
```
pygrowup2: 26122 rows -> /home/frost/growth-audit/results/py-pygrowup2.csv
  exception Observation() ImproperlySpecifiedSex: 2
  exception Observation() TypeError: 419
  exception acz AgeOutOfRangeError: 66
  exception acz ImproperlySpecifiedMeasurement: 2
  exception baz DivisionByZero: 2
  exception baz ImproperlySpecifiedMeasurement: 2
  exception baz MeasurementOutOfRangeError: 105
  exception haz ImproperlySpecifiedMeasurement: 2
  exception haz MeasurementOutOfRangeError: 2
  exception hcz AgeOutOfRangeError: 32
  exception hcz ImproperlySpecifiedMeasurement: 2
  exception ssz AgeOutOfRangeError: 66
  exception ssz MeasurementOutOfRangeError: 164
  exception tsz AgeOutOfRangeError: 66
  exception tsz MeasurementOutOfRangeError: 292
  exception waz ImproperlySpecifiedMeasurement: 2
  exception waz MeasurementOutOfRangeError: 3
  exception whz AgeOutOfRangeError: 1435
  exception whz ImproperlySpecifiedMeasurement: 2
  exception whz MeasurementOutOfRangeError: 3
pygrowup2 wall=306.03 user=63.29
```

survey.csv (22,756 rows) → results-survey/py-pygrowup2.csv:
```
pygrowup2: 22756 rows -> /home/frost/growth-audit/results-survey/py-pygrowup2.csv
  exception acz AgeOutOfRangeError: 407
  exception acz MeasurementOutOfRangeError: 3
  exception baz MeasurementOutOfRangeError: 2
  exception whz AgeOutOfRangeError: 597
pygrowup2 wall=140.47 user=15.57
```
