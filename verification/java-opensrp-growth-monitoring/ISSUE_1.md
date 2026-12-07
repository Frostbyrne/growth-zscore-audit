**Target**: https://github.com/OpenSRP/opensrp-client-growth-monitoring/issues/new

**Title**: Weight-for-height z-score is 0.0 for most heights (Float height never matches the SQL lookup key)

**Version**: master `7f97c0a` (3.0.0-SNAPSHOT); same code in v2.0.6-SNAPSHOT (ZEIR) and v2.0.7-SNAPSHOT.

**What happens**

`WeightForHeightMonitoringFragment` passes `weightHeight.getHeight().getCm()` to `WeightForHeightZScore.getZScore()`
([L144](https://github.com/OpenSRP/opensrp-client-growth-monitoring/blob/7f97c0a431bd6bfea5fd8149d620fa8ac8802425/opensrp-growth-monitoring/src/main/java/org/smartregister/growthmonitoring/fragment/WeightForHeightMonitoringFragment.java#L144)). `Height.cm` is a `java.lang.Float`
([Height.java L16](https://github.com/OpenSRP/opensrp-client-growth-monitoring/blob/7f97c0a431bd6bfea5fd8149d620fa8ac8802425/opensrp-growth-monitoring/src/main/java/org/smartregister/growthmonitoring/domain/Height.java#L16)). `WeightForHeightRepository.findZScoreVariables` then queries
`sex = ? AND height = ?` with `String.valueOf(height)` ([L59-L61](https://github.com/OpenSRP/opensrp-client-growth-monitoring/blob/7f97c0a431bd6bfea5fd8149d620fa8ac8802425/opensrp-growth-monitoring/src/main/java/org/smartregister/growthmonitoring/repository/WeightForHeightRepository.java#L59-L61)).
Widened to double, 78.3f is 78.30000305175781, so the string is `"78.30000305175781"`. SQLite compares that with the REAL value
78.3 in the table and finds no row. Only heights that are exact in binary floating point (x.0 and x.5 cm) match: 111 of
the 551 heights in the table. For every other height `getZScore` returns its default **0.0**
([WeightForHeightZScore.java L13](https://github.com/OpenSRP/opensrp-client-growth-monitoring/blob/7f97c0a431bd6bfea5fd8149d620fa8ac8802425/opensrp-growth-monitoring/src/main/java/org/smartregister/growthmonitoring/domain/WeightForHeightZScore.java#L13)), and the table shows it as "0.0" in the normal colour.

**Minimal repro** (no Android needed): the library's DDL and query on SQLite:
```python
import sqlite3, struct
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE t (sex VARCHAR, height REAL, l REAL, m REAL, s REAL)")
db.execute("INSERT INTO t VALUES ('1','78.3','-0.3521','10.2649','0.08316')")   # row from assets/weight_for_height.csv
h = struct.unpack('f', struct.pack('f', 78.3))[0]      # Height.getCm() widened to double
print(repr(h))                                          # 78.30000305175781  (= Java String.valueOf)
print(db.execute("SELECT count(*) FROM t WHERE sex = ? AND height = ?", ('1', repr(h))).fetchone())  # (0,)
```
We also have a standalone repro that compiles the library's own `ZScore.java` and runs this lookup for every height from 65.0 to 120.0 cm (111 of 551 match); we can share it.

**Expected vs actual** (boy, 18 months, length 78.3 cm, weight 7.9 kg)
* actual: WFH z-score **0.0**
* expected: **−3.13**: WHO Child Growth Standards 2006, weight-for-*length* (the child is under 2 years), L = −0.3521,
  M = 10.1377, S = 0.08318 at 78.3 cm, with the restricted formula below −3 SD (see the companion issue about the missing WFL
  table). Even on the library's own WFH row (M = 10.2649) the value would be −3.30. This child has severe acute
  malnutrition (WHZ < −3) and is shown as normal.

**Impact**

We ran a real survey dataset (22,756 children, heights recorded to 0.1 cm) through the library's code path. Only 5,432 of
22,123 children got a weight-for-height value other than 0.0, and **357 of the 502 children with severe wasting (WHO WHZ < −3)
were shown 0.0**. Prevalence computed from the library's values: GAM 2.4 % vs 8.4 % (WHO), SAM 0.8 % vs 2.1 %. This affects
apps that set `monitor.weight.for.height=true`, such as ZEIR, UNICEF Tunisia and UNICEF Angola.

A related problem: returning 0.0 when no row is found makes "not computable" look the same as "median child". The same
happens in `WeightZScore.calculate` / `HeightZScore.calculate` for ages over 60.5 months
([L55](https://github.com/OpenSRP/opensrp-client-growth-monitoring/blob/7f97c0a431bd6bfea5fd8149d620fa8ac8802425/opensrp-growth-monitoring/src/main/java/org/smartregister/growthmonitoring/domain/WeightZScore.java#L55)). That 0.0 is stored and synced as the `Z_Score_Weight_Age` obs.
Issue #14 agreed in 2018 that the z-score should be left blank for children over 5, but only the UI was changed.

**Suggested fix**
1. Don't use exact equality on a floating-point key. Round to 0.1 cm (`Math.round(height * 10) / 10.0`, done in double
   arithmetic on `Float.toString(cm)`, or use `BigDecimal`) and interpolate L, M and S linearly between the two neighbouring 0.1 cm rows,
   as WHO's igrowup macros and the anthro package do. Alternatively, store heights as integer millimetres.
2. Return `null` (and show nothing) when no row exists, instead of 0.0, in all three `calculate`/`getZScore` methods.
