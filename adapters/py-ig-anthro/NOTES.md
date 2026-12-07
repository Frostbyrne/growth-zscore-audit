# py-ig-anthro

- **Library:** mattschoenbauer/Intergrowth_Anthro_AnthroPlus — `IG_Anthro_AP.py`, WHO Anthro (0–1856 d) path. Interactive census tool "implemented in censuses by the Centre for Nutritional Recovery and Education" (CREN). GitHub only.
- **Version:** commit `54c86277a932c76c086249764f9695f00847c158` (2019-05-31, last commit)
- **Source:** https://github.com/mattschoenbauer/Intergrowth_Anthro_AnthroPlus
- **License:** none declared in the repo (GitHub reports no license) — used here for testing only.
- **Language:** Python (run under CPython 3.14.6 with numpy 2.5.5, pandas 2.3.3, scipy 1.18.1, matplotlib 3.11.2). run.sh clones the repo at the pinned commit into `src/` (gitignored).
- **App, not a library.** Tables are WHO igrowup/anthro day tables (`weianthro.txt`, `lenanthro.txt`, `wflanthro.txt`, `wfhanthro.txt`, `bmianthro.txt`, `hcanthro.txt` + CSV copies).

## How it is called

The script prompts with `input()` at module level (DOB, visit date, sex, weight, length,
measure l/h, oedema, head circumference) and appends a row to `today.csv`; it cannot be
imported. The adapter parses the file with `ast`, executes only the function definitions,
and replays `run_Anthro()` line-for-line (lines 566–666) without printing/plotting. Output is
what `display2()` writes to the census CSV: `"%0.2f" % z`. The reference CSVs are read
relative to cwd, so the adapter chdirs into `src/`; `pd.read_csv` is memoised (returns a copy,
semantics unchanged) because the script re-reads every table on every call.

## Input mapping

| field | mapping |
|---|---|
| age | script computes `(visit_day - dob).days` → integer days. Decimal ages rounded to nearest day (ROUND_HALF_UP). The script routes age > 1856 d to AnthroPlus → blank here. |
| measure | `lorh` = `l`/`h`; **blank measure is accepted by the prompt (`get_lorh` returns `''`) and means no adjustment**. `adjust_length`: +0.7 if age < 731 & `h`; −0.7 if age ≥ 731 & `l`. Adjusted length is used for LHFA, WFL/WFH and BMI. |
| WFL vs WFH | by age: < 731 d → WFL (45–110 cm), else WFH (65–120 cm), using the adjusted length. Linear interpolation between 0.1 cm rows. |
| oedema | `y` → **WFL/WFH and BMI suppressed, but weight-for-age is still computed**. |
| hc | supported. |
| muac/tsf/ssf | not supported in the Anthro path → blank. |

## Indicators

waz, haz, whz, baz, hcz. **Not supported:** acz, tsz, ssz.

## Quirks observed in the code

- **Output rounded to 2 dp** (string formatting); float arithmetic.
- Restricted LMS (±3 SD) for WFA, WFL/WFH, BMI; not LHFA or HC.
- WFL/WFH interpolation uses `math.floor(length*10)/10` and float equality to find the rows.
- At the very start `run_Anthro` computes BMI-for-age once with the *unadjusted* length (result discarded except for display) — for age > 1856 this raises and aborts the whole entry (not reachable from the script's own flow, which diverts > 1856 d to AnthroPlus).
- An exception anywhere in `run_Anthro` aborts the whole entry in the real tool; the adapter mirrors that (whole row blank).

## Crashes / exceptions

- sample.csv (200): none. whz/baz blank for the 6 oedema cases.
- survey.csv / cases.csv: see "Run log" below.

## Run log (2026-12-06/07, machine under heavy load ~20-35)

stderr of `run.sh` (exception counts per indicator; `wall`/`user` seconds from /usr/bin/time).

cases.csv (26,122 rows) → results/py-ig-anthro.csv:
```
ig-anthro: 26122 rows -> /home/frost/growth-audit/results/py-ig-anthro.csv
  row: ZeroDivisionError: 2
  row: age>1856 (script routes to AnthroPlus): 76
  row: missing age or sex: 392
ig-anthro wall=1304.08 user=370.51
```

survey.csv (22,756 rows) → results-survey/py-ig-anthro.csv:
```
ig-anthro: 22756 rows -> /home/frost/growth-audit/results-survey/py-ig-anthro.csv
  row: age>1856 (script routes to AnthroPlus): 420
ig-anthro wall=1720.18 user=328.23
```
