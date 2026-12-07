# js-jsgrowup — verification findings

**Library:** jsgrowup 0.8.0 (npm, 2017-09-01; = GitHub GlobalStrategies/jsgrowup @ [6934bdb](https://github.com/GlobalStrategies/jsgrowup/tree/6934bdb17bf2ba03b75206320856786b6269c388), index.js identical), BSD-3-Clause. JS translation of pygrowup 0.8.x.
**Repo activity:** only commits are from 2017-09-01; not archived; 7 stars, 5 forks; 1 open issue (2018), 1 open PR (2023, CDC table path) with no response.
**Reach:** npm 76 downloads/month, 726/year (Dec 2025–Nov 2026).

## Fairness check
The README points to `demo.js`: `new Calculator(false, false, data)`, `zscoreForMeasurement(indicator, measurement, ageInMonths /*decimal, 22.45 in demo*/, sex, height)`. Our adapter does the same, with decimal months = days/30.4375. The library has no default WFL/WFH choice, so we map measure l→wfl, h→wfh, and when the position is blank we choose by age. **Adapter artefact fixed:** the blank-position age rule now uses `age_months < 24` (WHO rounded day < 731; previously 730.5 d went to WFL). Re-run gives survey GAM flips 99 → 81. For unknown age the adapter passes age 1 to WFL/WFH (the library needs a non-zero age even where it does not use it). BMI is passed by the caller from the raw length. Restricted LMS and height adjustment are off in demo.js, and the constructor comment calls this deliberate (copied from pygrowup): **documented choice**.

## Root causes
Inherited causes are described in `../_shared/pygrowup-family.md`. Model (`pgu_model.py js-jsgrowup`) reproduces the library exactly on all cases/survey rows, except 4 invalid-input rows (negative/zero length, see LOW).

| # | root cause | type | cases.csv (alone) | survey (alone) | severity | status | repro |
|---|---|---|---|---|---|---|---|
| J1 | **every indicator throws "Invalid age" when parseInt(ageInMonths)===0**: no WFA/LHFA/HCFA/BMI and not even WFL (which does not use age) for infants < 30.44 days. [index.js#L241](https://github.com/GlobalStrategies/jsgrowup/blob/6934bdb17bf2ba03b75206320856786b6269c388/index.js#L241) | bug | WAZ 425 / HAZ 429 / WHZ 351 / BAZ 423 / HCZ 412 NA | none (no survey child < 1 month) | **MEDIUM** (missing results for every neonate) | NEW | repro_1.mjs, ISSUE_1.md |
| PG1 | age lookup at floor(month) of the monthly tables (floor(week) ≤ 13 wk) [#L65-L79](https://github.com/GlobalStrategies/jsgrowup/blob/6934bdb17bf2ba03b75206320856786b6269c388/index.js#L65-L79) | inherited design | HAZ 633 / WAZ 472 / BAZ 410 / HCZ 317 flips | ≈0 | **HIGH** | KNOWN-ish: [#1](https://github.com/GlobalStrategies/jsgrowup/issues/1) asks whether igrowup discrepancies come from "rounding the age before hand" (no answer) | repro_2.mjs |
| PG2 | wfl > 86 cm → WFH table; wfh < 65 → WFL [#L91-L104](https://github.com/GlobalStrategies/jsgrowup/blob/6934bdb17bf2ba03b75206320856786b6269c388/index.js#L91-L104) | inherited bug | WHZ 209 flips | 10 flips | **HIGH** | NEW | repro_2.mjs, ISSUE_2.md |
| PG3 | WFL/WFH at nearest 0.5 cm, no interpolation [#L55-L63](https://github.com/GlobalStrategies/jsgrowup/blob/6934bdb17bf2ba03b75206320856786b6269c388/index.js#L55-L63) | inherited design | WHZ 556 flips | **166 flips**, GAM(WHZ) 8.14 % vs 8.20 % | **HIGH** | NEW | repro_2.mjs, ISSUE_2.md |
| PG4a | no position argument / ±0.7 cm standardisation | inherited, documented | HAZ 48 / BAZ 81 flips | none | HIGH (documented) | documented | repro_2.mjs |
| PG4b | `adjustHeightData=true` adds 0.7 to the **weight** for wfh; wfl subtracts 0.7 from the weight [#L262-L267](https://github.com/GlobalStrategies/jsgrowup/blob/6934bdb17bf2ba03b75206320856786b6269c388/index.js#L262-L267) | inherited bug (opt-in) | n/a at defaults | n/a | **HIGH** for opt-in users | NEW | repro_2.mjs, ISSUE_2.md |
| PG5 | restricted LMS off by default; when on, not for BMI, and triggered on the 2-dp-rounded z [#L298-L315](https://github.com/GlobalStrategies/jsgrowup/blob/6934bdb17bf2ba03b75206320856786b6269c388/index.js#L298-L315) | default documented; BMI = bug | WAZ 8,196 / WHZ 9,649 / BAZ 10,879 \|Δ\|>0.05, 0 cut-off flips | SAM 1.88 % vs 1.95 % and underweight 22.93 % vs 23.08 % via WHO flag exclusions | MEDIUM | default documented; BMI part NEW | repro_2.mjs, ISSUE_2.md |
| J2 | BAZ for age > 60.0 months routed to the CDC 2–20 y table, which is not loaded by default → error | edge (A1: anthro also NA ≥ 60 mo) | 435 NA | none | LOW | — | — |
| J3 | measurement with integer part 0 rejected (`parseInt(measurement)===0`: weight < 1 kg); negative lengths accepted (z ≈ −60) | input validation | 1 NA / 2 rows | none | LOW | — | — |
| PG6/7 | 2-dp rounding (half-up); oedema ignored | inherited | rounding flips only / 120 extra | — | LOW | — | — |
| — | adapter's measure-based WFL/WFH choice (alone: 62 WHZ flips, 211 NA vs WHO's age rule) | adapter mapping, kept as the natural reading for a library without a position argument | — | none | not a library finding | — | — |

All causes (cases.csv, vs exact WHO): WAZ 487, HAZ 641, WHZ 746, BAZ 482, HCZ 303 flips. Survey: identical z to pygrowup → stunting 37.54 %, GAM 8.22 %, SAM 2.07 %, underweight 22.87 % (reference 37.66 / 8.38 / 2.14 / 23.08).

## Clinical consequences
- 10-day-old boy, 2.6 kg, 48 cm: WHO WAZ −2.16 (underweight), WHZ −1.43. jsgrowup returns an error for every indicator.
- The pygrowup examples reproduce identically (repro_2.mjs): 11.8-month stunted boy reported as not stunted; 23-month girl at 87 cm reported as MAM; 70.2 cm MAM child missed; `adjustHeightData` adds 0.7 kg.

## Repro
```
node verification/js-jsgrowup/repro_1.mjs ; node verification/js-jsgrowup/repro_2.mjs
reference/.venv/bin/python verification/_shared/pgu_model.py js-jsgrowup [--survey] [--validate]
```
