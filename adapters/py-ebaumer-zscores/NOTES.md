# py-ebaumer-zscores

- **Library:** e-baumer/zscores (`zscore_finder.ZScores`) — GitHub only, not on PyPI
- **Version:** commit `c3462a5e4d8bbc93b94ec3b75bc16b20ba7dc503` (2018-05-29, last commit)
- **Source:** https://github.com/e-baumer/zscores
- **License:** MIT
- **Language:** Python (run under CPython 3.14.6 with numpy 2.5.5 / pandas 2.3.3; the repo asks only for numpy>=1.14, pandas>=0.22). run.sh clones the repo at the pinned commit into `src/` (gitignored).

## How it is called (README)

`zs = ZScores('<repo>/data')`; `zs.z_score(gender=1|0, measure='wfa'|'lfa'|'hfa'|'wfl'|'wfh', weight=, length=, height=, age=)`.

## Input mapping

| field | mapping |
|---|---|
| age | documented as "integer, age of child in months"; the lookup is an exact `== age` on the `Month` column (fractional months → IndexError). We pass **completed months `int(age_days / 30.4375)`**. |
| sex | `gender=1` boy, `0` girl (any non-1 value is treated as girl). |
| measure | no parameter — **ignored**; no ±0.7 cm adjustment. |
| lfa vs hfa, wfl vs wfh | caller picks; docstring says length/WFL for age ≤ 2 y and height/WFH for 2–5 y, and `lfa` rejects age > 24, `hfa` rejects age < 24. We use completed months < 24 → `lfa` + `wfl`, ≥ 24 → `hfa` + `wfh`. Age blank → measure, then lenhei < 87. |
| oedema | not supported — ignored. |
| bmi/hc/muac/tsf/ssf | not supported → blank. |

## Indicators

waz, haz, whz. **Not supported:** baz, hcz, acz, tsz, ssz.

## Quirks observed in the code

- **Rounds to 2 dp** (`np.round(z, 2)`, numpy float64).
- **Monthly tables only** (WHO "zscores" month tables), no interpolation: the age is the completed month.
- **WFL/WFH: nearest 0.5 cm row** (`argmin |Height − h|`, ties → lower row), **no range check**: heights outside 45–110 / 65–120 are silently scored on the end row (e.g. 44.8 cm → 45.0 row; 120.4 → 120.0 row; 130 cm → 120 row).
- **No restricted LMS (±3 SD rule).**
- Age > 60 months raises ValueError (completed month 60 is still allowed, i.e. up to day 1856).

## Crashes / exceptions

- sample.csv (200): none.
- survey.csv / cases.csv: see "Run log" below.

## Run log (2026-12-06/07, machine under heavy load ~20-35)

stderr of `run.sh` (exception counts per indicator; `wall`/`user` seconds from /usr/bin/time).

cases.csv (26,122 rows) → results/py-ebaumer-zscores.csv:
```
ebaumer-zscores: 26122 rows -> /home/frost/growth-audit/results/py-ebaumer-zscores.csv
  exception haz ValueError: 436
  exception waz ValueError: 436
ebaumer-zscores wall=389.35 user=87.72
```

survey.csv (22,756 rows) → results-survey/py-ebaumer-zscores.csv:
```
ebaumer-zscores: 22756 rows -> /home/frost/growth-audit/results-survey/py-ebaumer-zscores.csv
  exception haz ValueError: 420
  exception waz ValueError: 420
ebaumer-zscores wall=528.08 user=83.61
```
