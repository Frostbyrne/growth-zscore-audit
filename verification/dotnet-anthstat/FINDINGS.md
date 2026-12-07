# dotnet-anthstat — verification findings

**Library:** NuGet `AnthStat.Statistics` 3.1.1 (Apache-2.0, C#), by Erik Knudsen.
**Source:** https://github.com/erik1066/anthstat-statistics. Tag `v3.1.1` = `38f9ed066e29b499c08ecf5ed0843a373d80b786`;
`src/` at HEAD differs only in the csproj (SourceLink).
**Repo status:** not archived; last commit 2020-10-01; 2 stars; issue tracker open, with 1 closed PR and no issues ever.
**Reach:** NuGet **24,070 total downloads** (3.1.1: 15,693). No monthly breakdown is available from NuGet.

## Fairness check and adapter correction
The README usage is `new WHO2006().TryCalculateZScore(indicator, measurement1, measurement2 /*age in days*/, sex, ref z)`,
with BMI computed by the caller. The README documents three things:
- "Supplying a non-integer day value (such a 4.5) will cause the value to be rounded to the nearest whole number to avoid interpolation".
- The library "does **not** change the measurement inputs it is provided", so there is no ±0.7 cm adjustment. This is a known discrepancy against WHO Anthro.
- The caller chooses LengthForAge/HeightForAge and WeightForLength/WeightForHeight.

The adapter does this. **Corrected (2026-12-07):** the caller-side WFL/WFH choice was measure-first, and otherwise used the
unrounded `age_days < 731`. That sent 730.5 d (24.0 months) to WeightForLength, against WHO and against the library's own
day convention. It now uses age when known (rounded half up, < 731 → length), measure when age is unknown, and the 87 cm rule
when both are unknown. Rebuilt and re-ran cases and survey.
- **Dropped artefacts:** the survey GAM (21 flips) and SAM (4 flips) disagreement and the overweight (3) disagreement came
  entirely from the adapter. Survey WHZ now matches WHO in all 22,123 children (max |Δ| 4e-14).
- **Note:** `run.sh` only builds if `bin/` is missing. After editing `Program.cs`, run `dotnet build -c Release` first.

## Root causes (attribution: after D1 and D2 every remaining difference is an unsupported feature; survey WHZ exact)

| # | Root cause | Where (v3.1.1) | cases.csv | survey.csv (22,756) | Severity |
|---|---|---|---|---|---|
| D1 | **Half-day ages rounded half-to-even** (`Math.Round(measurement2, 0)` uses .NET's default MidpointRounding.ToEven), so 730.5 → 730 and 1704.5 → 1704. WHO rounds halves up (Anthro manual §3.2.1 p.8: 730.5 d "will derive 731 days"; SAS `round()`; anthro `round_up`). At 730.5 d (exactly 24.0 months) this selects the last *length*-based row of length/height-for-age and BMI-for-age instead of the first *height*-based row. Related: the range check tests the **unrounded** age, so 1856 < age < 1856.5 gets no z although WHO rounds it to day 1856 | [WHO2006.cs L199–202](https://github.com/erik1066/anthstat-statistics/blob/38f9ed066e29b499c08ecf5ed0843a373d80b786/src/WHO2006.cs#L199-L202); range check [L51–86](https://github.com/erik1066/anthstat-statistics/blob/38f9ed066e29b499c08ecf5ed0843a373d80b786/src/WHO2006.cs#L51-L86), called before rounding at [L112](https://github.com/erik1066/anthstat-statistics/blob/38f9ed066e29b499c08ecf5ed0843a373d80b786/src/WHO2006.cs#L112) | rows with an exact x.5-day age: WAZ 135, HAZ 141, BAZ 141, HCZ 135, ACZ/TSZ/SSZ 109 values off (HAZ max 0.30, BAZ max 0.29, WAZ max 0.072, HCZ max 0.063); 22 NA per indicator (1856 < age < 1856.5) | **1,046 children off** (all children recorded at 24 and 56 months). HAZ max 0.22, BAZ max 0.26. **40 stunting flips** (stunting 37.83% vs WHO 37.66%), 77 HAZ category flips incl. −3, 58 BAZ category flips | **HIGH** |
| D2 | **No length↔height (±0.7 cm) standardisation.** This is **documented** in the README ("Discrepancies versus WHO Anthro … AnthStat.Statistics does not change the measurement inputs") | design | about 1,050 HAZ (max 0.375), 1,050 BAZ (max 0.88) and 900 WHZ (max 1.06) values on position-mismatch rows; 24 WHZ NA at range edges that are only inside after ±0.7 | 0 (no position recorded) | LOW (documented design; clinically material for under-2s measured standing) |
| D3 | No oedema input (weight-based z returned for oedema children); WFL/WFH take only length, so they are also computed when age > 1856 d | design | 120 + 56 extra values | 35–38 oedema children get WAZ/BAZ/WHZ (underweight 23.15% vs 23.08% is denominators only, 0 flips) | LOW |
| — | Restricted ±3 SD rule also applied to length/height-for-age and head circumference-for-age (`forceAdjustZ: true` everywhere) | StatisticsHelper.cs L33–77 | numerically a no-op (L = 1) | 0 | not a finding |

## Repro
`dotnet run --project verification/dotnet-anthstat/repro_1` (references `AnthStat.Statistics` `[3.1.1]`):

| input | library | WHO reference |
|---|---|---|
| girl, 79.5 cm, HeightForAge, age 730.5 d (24.0 mo) | **−2.1396 (stunted)**, i.e. day 730 | −1.9306 (normal), day 731 |
| girl, BMI 9.9 kg / 79.5 cm, age 730.5 d | +0.1940 | −0.0182 |
| boy 18.0 kg, WeightForAge, age 1856.4 d | `false` (no z) | −0.2009 |

## Clinical consequence
D1 affects every child whose age comes from whole months converted to days (`months × 30.4375`), at 24 and 56 months. At
24 months, height-for-age is computed against the *length* median, which is 0.7 cm higher. In the real survey this
falsely classifies 40 of the 722 two-year-olds as stunted, about 1 in 18 at that age.

## Prior reports / status
The tracker has never had an issue, so D1 is **NEW** (draft in `ISSUE_1.md`). The repo has been dormant since 2020 but is not archived. D2 is documented.
