// Adapter: AnthStat.Statistics 3.1.1 (NuGet) — WHO2006.TryCalculateZScore as in README
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using AnthStat.Statistics;

class Program
{
    static string Z(WHO2006 who, Indicator ind, double m1, double m2, Sex sex)
    {
        double z = 0.0;
        try { if (who.TryCalculateZScore(indicator: ind, measurement1: m1, measurement2: m2, sex: sex, z: ref z) && !double.IsNaN(z) && !double.IsInfinity(z)) return z.ToString("R", CultureInfo.InvariantCulture); }
        catch (Exception) { }
        return "";
    }
    static double? N(string s) => string.IsNullOrWhiteSpace(s) ? (double?)null : double.Parse(s, CultureInfo.InvariantCulture);

    static void Main(string[] args)
    {
        var who = new WHO2006();
        var lines = File.ReadAllLines(args[0]);
        var hdr = lines[0].Split(',');
        var ix = new Dictionary<string, int>();
        for (int i = 0; i < hdr.Length; i++) ix[hdr[i].Trim()] = i;
        var sb = new StringBuilder("id,waz,haz,whz,baz,hcz,acz,tsz,ssz\n");
        for (int li = 1; li < lines.Length; li++)
        {
            if (lines[li].Length == 0) continue;
            var v = lines[li].Split(',');
            string G(string c) => v[ix[c]].Trim();
            string sx = G("sex"), measure = G("measure");
            Sex? sex = sx == "1" ? Sex.Male : sx == "2" ? Sex.Female : (Sex?)null;
            double? d = N(G("age_days")), w = N(G("weight_kg")), h = N(G("lenhei_cm")), hc = N(G("headc_cm")),
                    mu = N(G("muac_cm")), ts = N(G("tsf_mm")), ss = N(G("ssf_mm"));
            string waz = "", haz = "", whz = "", baz = "", hcz = "", acz = "", tsz = "", ssz = "";
            if (sex.HasValue)
            {
                var s = sex.Value;
                // Library does not adjust or choose length vs height; caller picks the indicator.
                // Caller-side choice (WHO rule): age known -> by age rounded half-up to a whole day (< 731 -> length);
                // age unknown -> measure; both unknown -> 87 cm. [verification 2026-12-07: was measure-first and
                // unrounded age (730.5 d -> WFL), an adapter artefact.]
                bool isLength = d.HasValue ? Math.Floor(d.Value + 0.5) < 731
                                           : (measure == "l" || (measure == "" && h.HasValue && h.Value < 87));
                if (d.HasValue)
                {
                    if (w.HasValue) waz = Z(who, Indicator.WeightForAge, w.Value, d.Value, s);
                    if (h.HasValue) haz = Z(who, isLength ? Indicator.LengthForAge : Indicator.HeightForAge, h.Value, d.Value, s);
                    if (w.HasValue && h.HasValue) baz = Z(who, Indicator.BodyMassIndexForAge, w.Value / Math.Pow(h.Value / 100.0, 2), d.Value, s);
                    if (hc.HasValue) hcz = Z(who, Indicator.HeadCircumferenceForAge, hc.Value, d.Value, s);
                    if (mu.HasValue) acz = Z(who, Indicator.ArmCircumferenceForAge, mu.Value, d.Value, s);
                    if (ts.HasValue) tsz = Z(who, Indicator.TricepsSkinfoldForAge, ts.Value, d.Value, s);
                    if (ss.HasValue) ssz = Z(who, Indicator.SubscapularSkinfoldForAge, ss.Value, d.Value, s);
                }
                if (w.HasValue && h.HasValue) whz = Z(who, isLength ? Indicator.WeightForLength : Indicator.WeightForHeight, w.Value, h.Value, s);
            }
            sb.Append(string.Join(",", new[] { G("id"), waz, haz, whz, baz, hcz, acz, tsz, ssz })).Append('\n');
        }
        File.WriteAllText(args[1], sb.ToString());
    }
}
