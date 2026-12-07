# py-cgmzscore

- **Library:** cgmzscore (author per PyPI: Prajwal Kumar Singh)
- **Version:** 3.3.1 (PyPI; latest)
- **Source:** https://pypi.org/project/cgmzscore/ (PyPI metadata lists no home page / repository; source read from the installed wheel)
- **License:** GPL (per PyPI metadata)
- **Language:** Python (run under CPython 3.14.6). Installs cleanly (no deps).

## How it is called (README)

String arguments, as in the README:
`z_score_wfa(weight="7.853", age_in_days='16', sex='M')`,
`z_score_lhfa(age_in_days=..., sex=..., height=...)`,
`z_score_wfl(weight=..., age_in_days=..., sex=..., height=...)` (README: "wfl and wfh works same").
Weight/height passed as the CSV strings.

## Input mapping

| field | mapping |
|---|---|
| age | Library takes **age in days as a string** and looks it up with `table.get(str(age_in_days))` in a dict keyed `"0"`…`"1856"`. Any non-integer string (`"365.25"`, even `"365.0"`) is not found → `TypeError("Scores not found by Day")`. We therefore round decimal ages to the nearest whole day (ROUND_HALF_UP) and pass `str(int)`. (Integer ages are passed unchanged.) |
| measure | no parameter — **ignored**; no ±0.7 cm adjustment anywhere. |
| WFL vs WFH | library decides by age: `z_score_wfl`/`z_score_wfh` both route to **WFL if age_in_days ≤ 731, WFH if > 731** (note: day 731 is scored on WFL). Within that, wfl with height > 110 switches to the WFH table and wfh with height < 65 switches to WFL. Heights < 45 raise `Exception("too short")`, > 120 `TypeError("too tall")`. Height rounded to 0.1 cm via `"{:.1f}".format(Decimal(h))` (round-half-even), exact row lookup, no interpolation. |
| oedema | not supported — ignored. |
| bmi/hc/muac/tsf/ssf | not supported (MUAC is only used for a cut-off classification in `z_score_with_class`) → blank. |
| age blank | wfa/lhfa fail (`str(None)` not found); wfl fails on `Decimal(None)`. All blank. |

## Indicators

waz, haz, whz. **Not supported:** baz, hcz, acz, tsz, ssz.

## Quirks observed in the code

- **Rounds to 2 dp** (`quantize(Decimal('0.01'))`) and returns a Python float.
- **Decimal arithmetic** (L, M, S, measurement as Decimal; `Decimal ** Decimal`).
- Restricted LMS (±3 SD) applied to **all three** indicators including length/height-for-age (harmless numerically since L=1 for lhfa, where the SD23 rule is linear).
- Single 0–5 y lhfa day table; no length/height switch adjustment.
- Day tables cover 0–1856.

## Crashes / exceptions

- sample.csv (200): none (all ages integer).
- survey.csv / cases.csv: see "Run log" below (all survey ages are decimal → rounded by the adapter; the count of rounded ages is printed).

## Run log (2026-12-06/07, machine under heavy load ~20-35)

stderr of `run.sh` (exception counts per indicator; `wall`/`user` seconds from /usr/bin/time).

cases.csv (26,122 rows) → results/py-cgmzscore.csv:
```
cgmzscore: 26122 rows -> /home/frost/growth-audit/results/py-cgmzscore.csv; non-integer ages rounded: 6241
  exception haz TypeError: 464
  exception haz UnboundLocalError: 2
  exception waz InvalidOperation: 2
  exception waz TypeError: 464
  exception waz UnboundLocalError: 2
  exception whz Exception: 127
  exception whz InvalidOperation: 2
  exception whz TypeError: 1676
  exception whz UnboundLocalError: 2
cgmzscore wall=123.29 user=18.03
```

survey.csv (22,756 rows) → results-survey/py-cgmzscore.csv:
```
cgmzscore: 22756 rows -> /home/frost/growth-audit/results-survey/py-cgmzscore.csv; non-integer ages rounded: 21194
  exception haz TypeError: 420
  exception waz TypeError: 420
  exception whz TypeError: 593
cgmzscore wall=71.21 user=8.84
```
