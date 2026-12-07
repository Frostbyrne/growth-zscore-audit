# py-pediaz

- **Library:** PediaZ v.01 (desktop GUI tool, Tkinter) — GitHub only
- **Version:** commit `9a74ace4201eeb3581455cb7b35999a163253bae` (2026-11-20); `VERSION = "v.01"`
- **Source:** https://github.com/asharifi1983/PediaZ
- **License:** GPL-3.0
- **Language:** Python (README: ≥3.13; run under CPython 3.14.6, numpy 2.5.5, pandas 2.3.3, openpyxl 3.1.5, XlsxWriter). run.sh clones the repo at the pinned commit into `src/` (gitignored).
- **App, not a library**, included because its z-score core is importable (module-level code only defines functions; the GUI starts under `if __name__ == "__main__"`).

## How it is called

A typical user runs the GUI, selects a file with `sex`, `age_months`, `weight_kg`, `height_cm`,
confirms the column mapping, and gets an Excel workbook whose `z_scores` sheet has
`HFA_z`, `WFA_z`, `WFH_z`, `BFA_z`. We load `PediaZ v.01.py` with importlib and call the same
functions the GUI calls: `prepare(raw, colmap)` then, exactly as in `run_analysis()`,
`np.round(compute_indicator(df, ind), 2)` for HFA/WFA/WFH/BFA. The dialogs (column
confirmation, years→months / m→cm prompts) are skipped; our inputs never trigger the unit prompts.

## Input mapping

| field | mapping |
|---|---|
| age | tool takes `age_months` (completed or decimal); we pass `age_days / 30.4375`. |
| sex | `m`/`f`. |
| measure | no such input — **ignored**; no ±0.7 cm adjustment. README: "height_cm (length for children younger than 24 months)". |
| WFL vs WFH | tool decides: floor(age_months) < 24 → WFL table, 24–60 → WFH table. |
| BMI | computed by the tool from weight and height. |
| oedema | not supported — ignored. |
| hc/muac/tsf/ssf | not supported → blank. |

## Indicators

waz, haz, whz, baz. **Not supported:** hcz, acz, tsz, ssz.

## Quirks observed in the code

- **Output rounded to 2 dp** (`np.round(z_raw, 2)` is what the tool writes to Excel; z computed in float64).
- **Monthly WHO tables with linear interpolation of L, M, S by decimal age in months** (README: "LMS method with linear interpolation by age"); age-based lookups clip the age to the table range (so 60.9 months uses the 60-month row). WFL/WFH interpolate linearly in height; out-of-range height → NaN.
- **Age 0 is treated as missing**: `prepare()` sets every value ≤ 0 to NaN (`num.where(num > 0)`), so newborns at day 0 get no z-scores.
- Restricted LMS (±3 SD) for WFA, WFH, BFA; not HFA.
- Table switch for HFA/BFA/WFH at floor(age_months) = 24 (i.e. day 730.5).

## Crashes / exceptions

No exceptions (non-computable → NaN → blank).

- sample.csv (200): no blanks.
- survey.csv / cases.csv: see "Run log" below.

## Run log (2026-12-06/07, machine under heavy load ~20-35)

stderr of `run.sh` (exception counts per indicator; `wall`/`user` seconds from /usr/bin/time).

cases.csv (26,122 rows) → results/py-pediaz.csv:
```
pediaz: 26122 rows -> /home/frost/growth-audit/results/py-pediaz.csv
  blank haz: 909
  blank waz: 907
  blank whz: 2918
  blank baz: 1395
pediaz wall=37.44 user=3.88
```

survey.csv (22,756 rows) → results-survey/py-pediaz.csv:
```
pediaz: 22756 rows -> /home/frost/growth-audit/results-survey/py-pediaz.csv
  blank haz: 1
  blank waz: 0
  blank whz: 598
  blank baz: 1
pediaz wall=21.87 user=2.29
```
