**Title:** WHO2006: half-day ages are rounded to even (730.5 → 730), but WHO rounds up (730.5 → 731), which changes HAZ/BMI at 24 months

**File at:** https://github.com/erik1066/anthstat-statistics/issues

---

Hello, and thank you for AnthStat.Statistics. We're running a differential audit of open-source WHO Child Growth Standards
implementations against a reference validated on WHO's published SD tables, WHO's igrowup SAS macro and the WHO `anthro` R
package. AnthStat matches WHO to ~1e-14 everywhere except for one rounding detail.

**Version:** AnthStat.Statistics 3.1.1 (NuGet), tag v3.1.1 (38f9ed0); .NET 10.

**Repro**
```csharp
var who = new AnthStat.Statistics.WHO2006(); double z = 0;
who.TryCalculateZScore(Indicator.HeightForAge, 79.5, 730.5, Sex.Female, ref z); // z = -2.1396 (day 730 used)
who.TryCalculateZScore(Indicator.HeightForAge, 79.5, 731,   Sex.Female, ref z); // z = -1.9306
who.TryCalculateZScore(Indicator.WeightForAge, 18.0, 1856.4, Sex.Male, ref z);  // returns false
```

**Expected:** for 730.5 days, −1.9306. `WHO2006.CalculateZScore` uses `Math.Round(measurement2, 0)` (src/WHO2006.cs
L199–202), and .NET's default is `MidpointRounding.ToEven`, so 730.5 → 730 and 1704.5 → 1704. WHO's tools round halves up:
- WHO Anthro manual v3.2.2, §3.2.1 p.8: "when age is imported as exactly 24 months, the software will derive 731 days and not 730.5".
- igrowup SAS uses `round()`, which rounds half away from zero.
- The anthro R package uses `round_up`.

**Why it matters:**
- 730.5 d is exactly 24 months × 30.4375, the conversion used whenever ages are recorded in months. Day 730 is the last *length*-based row of length/height-for-age and BMI-for-age; day 731 is the first *height*-based one, and the medians differ by ~0.7 cm.
- In a real 22,756-child survey with ages in months, every child recorded at 24 months got a lower HAZ (up to 0.22 z), and **40 children were classified stunted who are not stunted by WHO's method** (stunting 37.83% vs 37.66%).
- Separately, `IsValidMeasurement` tests the unrounded age, so ages between 1856 and 1856.5 days return `false` although they round to the last table day.

**Suggested fix:**
- Use `Math.Round(measurement2, 0, MidpointRounding.AwayFromZero)`, or `Math.Floor(x + 0.5)`.
- Apply the age range check after rounding.
- Optionally note the convention in the README's "Unit of measure for age" section.
