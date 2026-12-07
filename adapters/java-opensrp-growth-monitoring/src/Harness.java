// Harness for OpenSRP opensrp-client-growth-monitoring z-score logic.
// ZScore.java is vendored verbatim; the Android/SQLite-bound static methods
// WeightZScore.calculate, HeightZScore.calculate, WeightForHeightZScore.getZScore and
// getAgeInMonths are reproduced line-for-line below with the repository replaced by the bundled asset CSVs.
import org.opensrp.api.constants.Gender;
import org.smartregister.growthmonitoring.domain.ZScore;
import java.io.*;
import java.nio.file.*;
import java.util.*;

public class Harness {
    static Map<Gender, List<ZScore>> loadMonthly(String male, String female) throws IOException {
        Map<Gender, List<ZScore>> m = new HashMap<>();
        m.put(Gender.MALE, readMonthly(male, Gender.MALE));
        m.put(Gender.FEMALE, readMonthly(female, Gender.FEMALE));
        return m;
    }
    static List<ZScore> readMonthly(String f, Gender g) throws IOException {
        List<ZScore> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(Paths.get(f));
        for (String line : lines.subList(1, lines.size())) {
            if (line.trim().isEmpty()) continue;
            String[] v = line.trim().split("\t");
            ZScore z = new ZScore();
            z.setGender(g); z.setMonth(Integer.parseInt(v[0]));
            z.setL(Double.parseDouble(v[1])); z.setM(Double.parseDouble(v[2])); z.setS(Double.parseDouble(v[3]));
            // The z-score tables are UNIQUE(sex, month) ON CONFLICT REPLACE (HeightZScoreRepository.java L27-43,
            // WeightZScoreRepository): the height CSVs list month 24 twice (length row, then height row), so the
            // second (height-based) row replaces the first in the device database. Reproduce that: last row wins.
            out.removeIf(o -> o.getMonth() == z.getMonth());
            out.add(z);
        }
        return out;
    }
    // weight_for_height table: sex, height(REAL), l, m, s
    static List<double[]> wfh = new ArrayList<>();
    static List<String> wfhSex = new ArrayList<>();
    static void loadWfh(String f) throws IOException {
        List<String> lines = Files.readAllLines(Paths.get(f));
        for (String line : lines.subList(1, lines.size())) {
            if (line.trim().isEmpty()) continue;
            String[] v = line.trim().split("\t");
            wfhSex.add(v[0]);
            wfh.add(new double[]{Double.parseDouble(v[1]), Double.parseDouble(v[2]), Double.parseDouble(v[3]), Double.parseDouble(v[4])});
        }
    }

    // == WeightZScore.getAgeInMonths / HeightZScore.getAgeInMonths
    static double getAgeInMonths(Date dateOfBirth, Date weighingDate) {
        Calendar dobCalendar = Calendar.getInstance(); dobCalendar.setTime(dateOfBirth); standardise(dobCalendar);
        Calendar weighingCalendar = Calendar.getInstance(); weighingCalendar.setTime(weighingDate); standardise(weighingCalendar);
        double result = 0;
        if (dobCalendar.getTimeInMillis() <= weighingCalendar.getTimeInMillis()) {
            result = ((double) (weighingCalendar.getTimeInMillis() - dobCalendar.getTimeInMillis())) / 2629746000L;
        }
        return result;
    }
    static void standardise(Calendar c) {
        c.set(Calendar.HOUR_OF_DAY, 0); c.set(Calendar.MINUTE, 0); c.set(Calendar.SECOND, 0); c.set(Calendar.MILLISECOND, 0);
    }
    // == WeightZScore.calculate / HeightZScore.calculate
    static Double calculate(Map<Gender, List<ZScore>> tables, Gender gender, Date dob, Date date, double x) {
        try {
            if (dob != null && gender != null && date != null) {
                int ageInMonths = (int) Math.round(getAgeInMonths(dob, date));
                ZScore use = null;
                for (ZScore cur : tables.get(gender)) { if (cur.getMonth() == ageInMonths) { use = cur; break; } }
                if (use != null) return use.getZ(x);
            }
            return 0.0;
        } catch (Exception e) { return null; }
    }
    // == WeightForHeightZScore.getZScore (SQL: sex = ? AND height = ? with String.valueOf(height) against REAL column)
    static double wfhZ(String gender, double weight, double height) {
        double zScore = 0.0;
        double key = Double.parseDouble(String.valueOf(height));
        // WeightForHeightRepository.findZScoreVariables L59-65: height == 0.0 (NO_HEIGHT_DEFAULT) drops the height
        // condition, so the first row of that sex (65.0 cm, insertion order) is used.
        boolean anyHeight = height == 0.0;
        for (int i = 0; i < wfh.size(); i++) {
            if (wfhSex.get(i).equals(gender) && (anyHeight || wfh.get(i)[0] == key)) {
                ZScore z = new ZScore(); z.setL(wfh.get(i)[1]); z.setM(wfh.get(i)[2]); z.setS(wfh.get(i)[3]);
                zScore = z.getZ(weight);
                break;
            }
        }
        return zScore;
    }

    public static void main(String[] a) throws Exception {
        TimeZone.setDefault(TimeZone.getTimeZone("UTC"));
        String assets = a[2];
        Map<Gender, List<ZScore>> wfa = loadMonthly(assets + "/weight_z_scores_male.csv", assets + "/weight_z_scores_female.csv");
        Map<Gender, List<ZScore>> hfa = loadMonthly(assets + "/height_z_scores_male.csv", assets + "/height_z_scores_female.csv");
        loadWfh(assets + "/weight_for_height.csv");
        List<String> lines = Files.readAllLines(Paths.get(a[0]));
        String[] hdr = lines.get(0).split(",", -1);
        Map<String, Integer> ix = new HashMap<>();
        for (int i = 0; i < hdr.length; i++) ix.put(hdr[i].trim(), i);
        // fixed reference date of birth; measurement date = DOB + age_days (fraction of a day lost by standardise to midnight)
        long dobMs = 1577836800000L; // 2020-01-01T00:00Z
        StringBuilder sb = new StringBuilder("id,waz,haz,whz,baz,hcz,acz,tsz,ssz\n");
        for (String line : lines.subList(1, lines.size())) {
            if (line.isEmpty()) continue;
            String[] v = line.split(",", -1);
            String id = v[ix.get("id")], sx = v[ix.get("sex")].trim();
            String ad = v[ix.get("age_days")].trim(), w = v[ix.get("weight_kg")].trim(), h = v[ix.get("lenhei_cm")].trim();
            Gender g = sx.equals("1") ? Gender.MALE : sx.equals("2") ? Gender.FEMALE : null;
            // Weight.kg and Height.cm are java.lang.Float in the library (Weight.java L16, Height.java L16); every
            // library caller (WeightRepository L116, HeightRepository L117, WeightForHeightMonitoringFragment L144)
            // passes those Floats, widened to double. -Dopensrp.doubleApi=true passes the CSV value as a double instead
            // (what a third-party caller of the public static double API would get).
            boolean dbl = Boolean.getBoolean("opensrp.doubleApi");
            String waz = "", haz = "", whz = "";
            try {
                if (g != null && !ad.isEmpty()) {
                    Date dob = new Date(dobMs);
                    Date date = new Date(dobMs + Math.round(Double.parseDouble(ad) * 86400000d));
                    if (!w.isEmpty()) { Double r = calculate(wfa, g, dob, date, dbl ? Double.parseDouble(w) : (double) Float.parseFloat(w)); waz = r == null ? "" : String.valueOf(r); }
                    if (!h.isEmpty()) { Double r = calculate(hfa, g, dob, date, dbl ? Double.parseDouble(h) : (double) Float.parseFloat(h)); haz = r == null ? "" : String.valueOf(r); }
                }
                if (g != null && !w.isEmpty() && !h.isEmpty()) {
                    whz = String.valueOf(wfhZ(g == Gender.MALE ? "1" : "2", dbl ? Double.parseDouble(w) : (double) Float.parseFloat(w), dbl ? Double.parseDouble(h) : (double) Float.parseFloat(h)));
                }
            } catch (Exception e) { }
            sb.append(id).append(',').append(waz).append(',').append(haz).append(',').append(whz).append(",,,,,\n");
        }
        Files.write(Paths.get(a[1]), sb.toString().getBytes());
    }
}
