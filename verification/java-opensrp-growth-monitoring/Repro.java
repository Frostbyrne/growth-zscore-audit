// Minimal standalone repro for opensrp-client-growth-monitoring @ 7f97c0a431bd6bfea5fd8149d620fa8ac8802425
// (master HEAD; same z-score code in tags v2.0.6-SNAPSHOT .. v3.0.0-SNAPSHOT).
//
// * ZScore.getZ() is the library's own class, compiled VERBATIM from upstream
//   (domain/ZScore.java, sha256 e0c92666...; see repro.sh).
// * The static lookup methods below are line-for-line copies of the upstream code, minus Android
//   (Timber logging, the SQLite repositories). They are labelled with the upstream file + line numbers.
//   The SQLite part (REAL column compared with String.valueOf(double)) is reproduced on a real SQLite
//   engine by repro_sqlite.py; here it is modelled as Double.parseDouble(String.valueOf(h)) == key,
//   which is exactly SQLite's REAL-affinity comparison.
// * LMS rows are read from the library's own bundled assets (src/main/assets/*.csv).
import org.opensrp.api.constants.Gender;
import org.smartregister.growthmonitoring.domain.ZScore;
import java.nio.file.*;
import java.util.*;

public class Repro {
    static String A;  // assets dir
    // ---- table loading as ZScoreRefreshIntentService + GrowthMonitoringUtils.getDumpCsvQuery do it:
    //      INSERT into a table with UNIQUE(sex, month) ON CONFLICT REPLACE -> a later duplicate month replaces
    //      an earlier one (height CSVs list month 24 twice: length row then height row).
    static List<ZScore> monthly(String f) throws Exception {
        LinkedHashMap<Integer, ZScore> m = new LinkedHashMap<>();
        List<String> l = Files.readAllLines(Paths.get(A, f));
        for (String s : l.subList(1, l.size())) {
            if (s.trim().isEmpty()) continue;
            String[] v = s.split("\t");
            ZScore z = new ZScore(); z.setMonth(Integer.parseInt(v[0].trim()));
            z.setL(Double.parseDouble(v[1])); z.setM(Double.parseDouble(v[2])); z.setS(Double.parseDouble(v[3]));
            m.remove(z.getMonth()); m.put(z.getMonth(), z);
        }
        return new ArrayList<>(m.values());
    }
    // ---- WeightZScore.getAgeInMonths  (domain/WeightZScore.java L62-77), dates already at midnight UTC
    static double getAgeInMonths(long dobMs, long dateMs) {
        double result = 0;
        if (dobMs <= dateMs) result = ((double) (dateMs - dobMs)) / 2629746000L;
        return result;
    }
    // ---- WeightZScore.calculate / HeightZScore.calculate  (WeightZScore.java L36-60, HeightZScore.java L37-62)
    static Double calculate(List<ZScore> table, long dobMs, long dateMs, double x) {
        int ageInMonths = (int) Math.round(getAgeInMonths(dobMs, dateMs));
        ZScore use = null;
        for (ZScore cur : table) { if (cur.getMonth() == ageInMonths) { use = cur; break; } }
        if (use != null) return use.getZ(x);
        return 0.0;                                                     // L55 / L57: "not found" -> 0.0
    }
    // ---- WeightForHeightZScore.getZScore (domain/WeightForHeightZScore.java L12-19) +
    //      WeightForHeightRepository.findZScoreVariables (repository/WeightForHeightRepository.java L51-82):
    //      "sex = ? AND height = ?" with selectionArgs String.valueOf(height) against a REAL column.
    static double wfh(String gender, double weight, double height) throws Exception {
        double zScore = 0.0;
        List<String> l = Files.readAllLines(Paths.get(A, "weight_for_height.csv"));
        for (String s : l.subList(1, l.size())) {
            String[] v = s.split("\t");
            boolean match = v[0].equals(gender) &&
                (height == 0.0 || Double.parseDouble(v[1]) == Double.parseDouble(String.valueOf(height)));
            if (match) {
                ZScore z = new ZScore(); z.setL(Double.parseDouble(v[2])); z.setM(Double.parseDouble(v[3])); z.setS(Double.parseDouble(v[4]));
                zScore = z.getZ(weight); break;
            }
        }
        return zScore;                                                   // L13: default 0.0 when no row
    }
    static final long DOB = 1577836800000L, DAY = 86400000L;            // 2020-01-01T00:00Z
    static String f(double z) { return String.format(Locale.ROOT, "%.4f (displayed %s)", z, String.valueOf((double) Math.round(z * 10) / 10)); }

    public static void main(String[] args) throws Exception {
        A = args[0];
        List<ZScore> wfaB = monthly("weight_z_scores_male.csv"), wfaG = monthly("weight_z_scores_female.csv");
        List<ZScore> hfaB = monthly("height_z_scores_male.csv");
        // Weight.kg / Height.cm are java.lang.Float (domain/Weight.java L16, Height.java L16); callers pass them as-is.
        Float h;  Float w;

        System.out.println("RC1 WFH exact-key lookup on a Float height -> 0.0");
        h = 78.3f; w = 7.9f;  // boy 18 mo (548 d), length 78.3 cm, 7.9 kg
        System.out.println("  String.valueOf((double)78.3f) = " + String.valueOf((double) h) + "  (table key is 78.3)");
        System.out.println("  library call path (Float):      WFH z = " + f(wfh("1", w, h)));
        System.out.println("  same with a double 78.3:         WFH z = " + f(wfh("1", w, 78.3)));

        System.out.println("RC2 WFH table only (65-120 cm) for every age; no WFL table");
        h = 75.0f; w = 7.5f;  // boy 12 mo (365 d), length 75.0 cm (exact in float, so the lookup succeeds)
        System.out.println("  boy 365 d, 75.0 cm lying, 7.5 kg: WFH z = " + f(wfh("1", w, h)));
        h = 58.0f; w = 3.6f;  // girl 3 mo (91 d), length 58.0 cm
        System.out.println("  girl 91 d, 58.0 cm, 3.6 kg:      WFH z = " + f(wfh("2", w, h)));

        System.out.println("RC3 nearest monthly LMS row (age in months rounded), no daily rows");
        w = 3.0f;
        for (int d : new int[]{15, 16, 42, 45, 46})
            System.out.println("  girl " + d + " d, 3.0 kg: WFA z = " + f(calculate(wfaG, DOB, DOB + d * DAY, w)));

        System.out.println("RC4 'not found' returns 0.0 (age > 60.5 months)");
        System.out.println("  boy 1850 d, 13.0 kg:  WFA z = " + f(calculate(wfaB, DOB, DOB + 1850 * DAY, 13.0f)));
        System.out.println("  boy 1850 d, 100.0 cm: HFA z = " + f(calculate(hfaB, DOB, DOB + 1850 * DAY, 100.0f)));

        System.out.println("RC5 no restricted application beyond -3 SD (plain LMS)");
        System.out.println("  boy 913 d, 8.0 kg:    WFA z = " + f(calculate(wfaB, DOB, DOB + 913 * DAY, 8.0f)));

        System.out.println("RC6 no measurement-position input / no 0.7 cm standardisation");
        System.out.println("  boy 1460 d, 99.3 cm measured lying: HFA z = " + f(calculate(hfaB, DOB, DOB + 1460 * DAY, 99.3f)));
    }
}
