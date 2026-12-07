// AnthStat.Statistics 3.1.1 — WHO2006 rounds a fractional age in days with .NET's default Math.Round
// (MidpointRounding.ToEven, "banker's rounding"): 730.5 -> 730, 1704.5 -> 1704. WHO rounds halves UP
// (Anthro manual v3.2.2 §3.2.1 p.8: exactly 24 months = 730.5 d "will derive 731 days"; igrowup SAS round();
// anthro R round_up). At 730.5 d this selects the last LENGTH-based row instead of the first HEIGHT-based row.
// src/WHO2006.cs L199-202 (tag v3.1.1 = 38f9ed0). Also: IsValidMeasurement (L78) tests the UNROUNDED age, so
// 1856 < age < 1856.5 is rejected although WHO rounds it to the last table day 1856.
// Run: dotnet run --project verification/dotnet-anthstat/repro_1
using System;
using AnthStat.Statistics;
var who = new WHO2006();
void Show(string label, Indicator ind, double m1, double age, Sex sex)
{
    double z = 0; bool ok = who.TryCalculateZScore(indicator: ind, measurement1: m1, measurement2: age, sex: sex, z: ref z);
    Console.WriteLine($"{label,-46} age={age,-7} -> {(ok ? Math.Round(z, 4).ToString() : "false (no z)")}");
}
Show("girl 79.5 cm, HeightForAge", Indicator.HeightForAge, 79.5, 730.5, Sex.Female);
Show("girl 79.5 cm, HeightForAge", Indicator.HeightForAge, 79.5, 731, Sex.Female);
Console.WriteLine("  WHO reference at 730.5 d (-> day 731): -1.9306 (normal); library uses day 730 -> 'stunted'");
Show("girl 9.9 kg / 79.5 cm, BodyMassIndexForAge", Indicator.BodyMassIndexForAge, 9.9 / Math.Pow(0.795, 2), 730.5, Sex.Female);
Console.WriteLine("  WHO reference: -0.0182");
Show("boy 18.0 kg, WeightForAge", Indicator.WeightForAge, 18.0, 1856.4, Sex.Male);
Console.WriteLine("  WHO reference (day 1856): -0.2009");
