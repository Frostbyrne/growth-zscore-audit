# py-pygrowup-erknet

- **Library:** pygrowup-erknet (Eyal / erknet fork of ewheeler/pygrowup, float rewrite)
- **Version:** 0.9.4 (PyPI; latest)
- **Source:** https://github.com/eyal-erknet/pygrowup — https://pypi.org/project/pygrowup-erknet/
- **License:** BSD
- **Language:** Python (README: ≥3.8; run under CPython 3.14.6). Installs cleanly (deps: requests, openpyxl).

## Tables are downloaded at runtime

The wheel ships **no WHO data**. On first use each table class downloads the WHO "expanded"
z-score xlsx from `cdn.who.int` (day-indexed age tables 0–1856 d; WFL 45–110 and WFH 65–120 at
0.1 cm) and caches it as CSV inside the installed package (`pygrowup_erknet/tables/cache/`).
For reproducibility we keep the cache fetched on 2026-12-06 in `who_cache/` (with
`SHA256SUMS`) and run.sh copies it into the package cache if absent (i.e. a fresh venv does
not hit the network). Results therefore depend on whatever WHO serves at first use for a real
user.

## How it is called (README)

`calc = Calculator()` (defaults `adjust_height_data=False`, `include_cdc=False`), then
`calc.wfa(measurement=w, age_in_months=m, sex='M'|'F')`, `calc.lhfa(..., is_recumbent_height=...)`,
`calc.wfl(measurement=w, sex=, length=h)` / `calc.wfh(measurement=w, sex=, height=h)`,
`calc.bmifa(...)`, `calc.hcfa(...)`. Floats.

## Input mapping

| field | mapping |
|---|---|
| age | README: "The age in the calculator is always in months. To convert days to months, divide the age by 30.4375." → `age_days / 30.4375` (float, decimal days kept). Internally the table index is day/30.4375 and the **nearest** tabulated day is used (no interpolation), so effectively round-to-nearest-day. |
| measure | passed as `is_recumbent_height=(measure=='l')`, but this is **ignored** because `adjust_height_data=False` by default (README shows the default). So no ±0.7 cm adjustment anywhere. Blank measure → False (irrelevant). |
| WFL vs WFH | caller picks; WHO age rule (`age_days/30.4375 < 24` → wfl, else wfh); age blank → measure, then lenhei < 87. If the length is outside the WFL range the library silently falls back to the WFH table (alias lookup) and vice-versa is not done; out of both ranges → DataNotFoundError. Nearest 0.1 cm row, no interpolation. |
| BMI | not computed by the library; we pass `w/(h/100)^2` (raw lenhei). |
| oedema | not supported — ignored. |
| muac/tsf/ssf | not supported → blank. |
| age blank | age-based indicators raise InvalidAgeError → blank; whz still computed (needs no age). |

## Indicators

waz, haz, whz, baz, hcz. **Not supported:** acz, tsz, ssz.

## Quirks observed in the code

- **Float arithmetic, no rounding** (full double precision output).
- **Restricted LMS (±3 SD) applied only to WFL, WFH and BMI tables — NOT to weight-for-age** (`WhoWeightForAge*` subclass the plain table class). So waz beyond ±3 is raw LMS.
- Lookup = nearest key by |key − x| over all keys (O(n) per call); ties → first key in table order.
- **Negative measurement → complex result**: e.g. weight −1 kg gives `(neg/M)**L` = a Python `complex`, returned as the z-score without error. The adapter writes blank for complex values (the first cases.csv run crashed on this in our `float()` formatting).
- Upper age bound is 1856 d (60.977 months); beyond → DataNotFoundError.

## Crashes / exceptions

- sample.csv (200): none.
- survey.csv / cases.csv: see "Run log" below.

## Run log (2026-12-06/07, machine under heavy load ~20-35)

stderr of `run.sh` (exception counts per indicator; `wall`/`user` seconds from /usr/bin/time).

cases.csv (26,122 rows) → results/py-pygrowup-erknet.csv:
```
pygrowup-erknet: 26122 rows -> /home/frost/growth-audit/results/py-pygrowup-erknet.csv
  exception baz DataNotFoundError: 98
  exception baz InvalidAgeError: 388
  exception baz InvalidSexError: 2
  exception baz TypeError: 2
  exception baz ZeroDivisionError: 4
  exception haz DataNotFoundError: 98
  exception haz InvalidAgeError: 388
  exception haz InvalidSexError: 2
  exception hcz DataNotFoundError: 98
  exception hcz InvalidAgeError: 386
  exception hcz InvalidSexError: 2
  exception waz DataNotFoundError: 98
  exception waz InvalidAgeError: 388
  exception waz InvalidSexError: 2
  exception waz ZeroDivisionError: 1
  exception whz DataNotFoundError: 1523
  exception whz InvalidSexError: 2
  exception whz TypeError: 2
  exception whz ZeroDivisionError: 2
pygrowup-erknet wall=279.05 user=51.99
```

survey.csv (22,756 rows) → results-survey/py-pygrowup-erknet.csv:
```
pygrowup-erknet: 22756 rows -> /home/frost/growth-audit/results-survey/py-pygrowup-erknet.csv
  exception baz DataNotFoundError: 420
  exception haz DataNotFoundError: 420
  exception waz DataNotFoundError: 420
  exception whz DataNotFoundError: 597
pygrowup-erknet wall=260.15 user=33.68
```

## Verification change (2026-12-07)

WFL/WFH choice changed from `age_days < 731` (unrounded) to `age_days/30.4375 < 24`, which is
exactly WHO's rule (rounded day < 731; 730.5 d = 24.0 months → WFH). The old rule sent 730.5-d
children (722 in survey.csv) to WFL — an adapter artefact. cases + survey re-run.
See verification/_shared/pygrowup-family.md.
Note: the previously committed results/py-pygrowup-erknet.csv was stale (≈2,000 blank z per indicator, e.g.
WAZ NA 2,027); the re-run gives 22 NA (invalid-sex/age>1856.0 rows), matching the exception log above.
