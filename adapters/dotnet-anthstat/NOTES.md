# dotnet-anthstat — AnthStat.Statistics (.NET)

- **Library**: NuGet `AnthStat.Statistics` **3.1.1** (exact-pinned `[3.1.1]`, packages.lock.json), git tag v3.1.1 =
  `38f9ed066e29b499c08ecf5ed0843a373d80b786`; https://github.com/erik1066/anthstat-statistics (last commit 2020).
  License Apache-2.0. C#. Built/run on .NET 10 SDK.
- **Deployment**: written by Erik Knudsen (CDC, Epi Info team); README positions it relative to CDC Epi Info 7
  (which uses monthly WHO LMS). ~24k NuGet downloads. No direct evidence of production use found.

## How we call it (README)
`new WHO2006().TryCalculateZScore(indicator, measurement1, measurement2 /*age in days, or length/height cm*/, sex, ref z)`;
false return → blank.
- sex 1→Sex.Male, 2→Sex.Female; age = age_days (library rounds non-integer days to the nearest day, documented).
- Library "does not change the measurement inputs" (no ±0.7 cm adjustment, documented) and has separate
  LengthForAge/HeightForAge and WeightForLength/WeightForHeight indicators; the caller chooses:
  **age known → by age rounded half-up to a whole day (< 731 → LengthForAge / WeightForLength, else Height…)**;
  age unknown → measure l/h; both unknown → lenhei < 87 cm → length (WHO rule). (Changed 2026-12-07 in verification: the
  previous measure-first / unrounded-age choice sent 730.5 d to WeightForLength — an adapter artefact that caused
  21 GAM / 4 SAM survey flips.) Rebuild (`dotnet build -c Release`) after editing Program.cs — run.sh only builds if bin/ is missing. (LengthForAge and HeightForAge use the same combined
  WHO table, so for HAZ the choice has no effect.)
- BMI = weight / (lenhei/100)² from raw lenhei (caller computes BMI, as in README).
- oedema not supported (ignored).

## Indicators
waz, haz, whz, baz, hcz, acz, tsz, ssz (all eight).

## Quirks
- **Restricted application (SD23 rule) applied to every WHO 2006 indicator, including length/height-for-age and
  head circumference-for-age** (`CalculateZScore(..., forceAdjustZ: true)` for all) — WHO applies it only to weight-based
  indicators (and BMI/ACFA/TSFA/SSFA). Because L = 1 for HFA and HCFA in the WHO tables, the SD lines are equidistant
  and the rule is numerically a no-op there (harmless in practice).
- Full double precision (README example rounds only for display).
- Daily tables, nearest day (Math.Round, banker's rounding at .5: day 400.5 → 400); WFL/WFH interpolate linearly at 0.1 cm.
- Table keys are `(int)(value*100) + sexCode`, i.e. truncated floating-point products; the bundled data uses the same
  truncated keys (e.g. 64.1 cm male → 6410), so lookups are consistent — no misses observed.
- Out-of-range: WFL 45–110, WFH 65–120, age 0–1856 (ACFA/TSFA/SSFA from 91 d) → false → blank.
