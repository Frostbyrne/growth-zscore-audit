# js-anthro-js — verification findings

**Library:** `anthro-js` 0.0.7 (npm, published 2021-07-13; the only maintainer is `adanderson`). It is a JS port of the
z-score part of the WHO `anthro` R package.
**Source:** the npm tarball contains both `src/*.ts` and the compiled `lib/*.js`, and the behaviour described below is the same in both.
The GitHub repo in package.json (`github.com/andersonad/anthro-js`) **returns 404**: it has been deleted or made private, so
there is **no issue tracker**. Links below point to the published tarball, e.g.
`https://unpkg.com/browse/anthro-js@0.0.7/src/z-score-weight-for-lenhei.ts` (line numbers refer to the 0.0.7 `src/`).
**Reach:** npm 225 downloads in the last month and 1,662 in the last year (api.npmjs.org, 2026-12-06). No releases since 2021.

## Fairness check
The README's only usage is `require('anthro-js').default({sex, age, is_age_in_month, weight, lenhei, measure, headc, armc,
triskin, subskin, oedema})`, applied element-wise. Our adapter does exactly that:
- age is passed in days with `is_age_in_month:false`;
- when `measure` is blank it is omitted, which is the documented way to have the library impute it;
- console output is silenced.

The 730.5-day finding (JA1) reproduces identically with `age: 24, is_age_in_month: true` (repro_1). **No adapter changes.**

Comparisons are made against `--anthro-compat`, because the library mirrors anthro R. Tolerance is 5.1e-4, since the library
rounds z to 3 dp.

## Root causes

| # | Root cause | Where (0.0.7 src) | cases.csv | survey.csv (22,756) | Severity |
|---|---|---|---|---|---|
| JA1 | **WFL/WFH table chosen from the unrounded age** (`age_in_days < 731`), while the ±0.7 cm adjustment and every age row use `Math.round(age)`. An age of exactly 24.0 months (730.5 d) is scored on the weight-for-*length* table; WHO, igrowup and anthro R round to day 731 and use the weight-for-*height* table. | `z-score-weight-for-lenhei.ts` L57–70; contrast `z-score-helper.ts` L91 | 89 WHZ rows (tags `switch:730.5*`, `age_half:0.5*`, `survey_age:months=24`), all different, max Δ 0.20; 4 GAM and 1 SAM flips | **719 WHZ values** (every child recorded at 24 months), max Δ 0.26; **21 GAM and 4 SAM flips**. Survey GAM 8.28% vs WHO 8.38%, SAM 2.12% vs 2.14% | **HIGH** |
| JA2 | **Age unknown: `measure` discarded.** The age-missing branch calls WFL/H with `lenhei_unit: undefined`, so the table always comes from the 87 cm rule. WHO (AM §1.1/§3.2.3, SAS, anthro R): measure l → WFL, h → WFH; the 87 cm rule applies only when measure is also unknown. | `z-score.ts` L215–245 (L239) | `noage:*` with measure given: 64 different (max 0.29, 11 category flips) and 40 values where WHO gives NA (e.g. "h" at 50 cm, below the WFH range) | 0 (survey always has age) | **HIGH** (narrow: age unknown, measure recorded, length 65–110 cm) |
| JA3 | **Age 0 treated as missing** (`if (!age && csex)`, `age ? … : undefined`). On the day of birth there are no WAZ/HAZ/BAZ/HCZ, and WHZ is computed without the ±0.7 cm adjustment. | `z-score.ts` L215, L251–252, L265 | 28 rows × 5 age-based indicators NA | 0 (no day-0 children) | **MEDIUM** (missing results for birth measurements) |
| JA4 | **A z-score that rounds to 0.000 is returned as missing.** `flag_zscore` tests `!zscore`, and 0 is falsy. Any child within ±0.0005 SD of the median gets no z-score. | `z-score-helper.ts` L76 | 16 values (WAZ 4, HAZ 3, HCZ 3, ACZ 1, TSZ 2, SSZ 3) | WAZ 6, HAZ 1, BAZ 8, ACZ 1 children NA | **MEDIUM** (missing results, ≈0.03% per indicator, and biased toward median children) |
| JA5 | **Upper table end-points give NA.** At exactly 110.0 cm (WFL) or 120.0 cm (WFH), or a value that lands there after ±0.7 in floating point, the upper bracket row 110.1/120.1 does not exist, m/l/s are undefined and z is NaN. WHO ranges are inclusive. | `z-score-weight-for-lenhei.ts` L53–54, L93–104 | 71 WHZ NA (`wl_edge` 36, grid 17, `noage:120` 16, near 2) | 0 | LOW (single end-point value) |
| JA6 | BMI rounded to 3 dp before the z-score (`round(weight/…)`), plus 3-dp z output | `z-score.ts` L263; `z-score-helper.ts` L70 | BAZ Δ ≤ 0.001 vs exact | BAZ Δ ≤ 0.001 | LOW |
| JA7 | Inherited from anthro R, documented there (AMBIGUITIES A1, A2, A3, B11): z only when age < 60.0 months (unrounded); "h" under 9 months ignored; `floor(lenhei*10+1)` bracket; WFL/H only for weight 0.9–58 kg and length 38–150 cm (anthro ≤ 1.0.1 behaviour) | `z-score-helper.ts`, `z-score.ts` L256–259, `z-score-weight-for-lenhei.ts` L43–54 | ≈ 456 A1 rows, 175 A2 rows, etc. (these vanish against `--anthro-compat`) | 170–173 children at 60.0 months NA | LOW (inherited / documented design) |

After JA1–JA7 are accounted for, there are no residual differences from `--anthro-compat` above the 3-dp rounding tolerance.

## Repros (run from repo root; `npm i anthro-js@0.0.7`, or the scripts fall back to the adapter's pinned copy)

| repro | shows | library | WHO reference |
|---|---|---|---|
| `node verification/js-anthro-js/repro_1.mjs` | JA1: girl 730.5 d (= 24 mo), 7.8 kg, 75.6 cm, measure omitted | zwfl −1.971 (normal); boy 9.5 kg/83.3 cm −1.95 | −2.1375 (**MAM**); −2.1380 (**MAM**) |
| `node verification/js-anthro-js/repro_4.mjs` | JA2: boy, age unknown, 8.9 kg, 80 cm **standing** | −1.985 (normal, WFL used) | −2.1462 (**MAM**, WFH) |
| `node verification/js-anthro-js/repro_3.mjs` | JA3: boy day 0, 3.3 kg, 50 cm, HC 34.5 | zwei/zlen/zbmi/zhc undefined | −0.0954 / 0.0612 / −0.1631 / 0.0301 |
| `node verification/js-anthro-js/repro_2.mjs` | JA4: boy 913.125 d, 13.3 kg | zwei undefined | +0.0004 |
| `node verification/js-anthro-js/repro_5.mjs` | JA5: boy 1655 d, 17.28 kg, 120.0 cm h | zwfl undefined | −2.859 (MAM) |

## Clinical consequence
- **JA1:** every child whose age is recorded as 24 months (or 24 × 30.4375 d) has WHZ scored against the wrong table. In the
  real survey this moves 21 children across the MAM line and 4 across the SAM line, which is about 1 in 35 of the children at that age.
- **JA2:** in age-unknown screening where the position is recorded, WHZ uses the wrong table and can reclassify MAM/normal.
- **JA3/JA4:** silent missing values (newborns; children at the median) that drop out of denominators.

## Prior reports / status
- **Upstream tracker:** none exists, because the repo is deleted. All of JA1–JA6 are **NEW**. JA1–JA5 are port errors: anthro R does not have them.
- **JA7:** KNOWN and documented upstream in anthro R.
- **No ISSUE drafts:** they were not written because there is nowhere to file them. The only contact route is the npm maintainer's email. If the project wants
  to notify anyway, the JA1 + JA2 + JA3 + JA4 descriptions above are ready to paste.
