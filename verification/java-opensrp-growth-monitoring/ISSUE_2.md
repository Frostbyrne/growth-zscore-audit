**Target**: https://github.com/OpenSRP/opensrp-client-growth-monitoring/issues/new

**Title**: Weight-for-height uses the height table for infants; weight-for-length table missing (under 65 cm gives 0.0)

**Version**: master `7f97c0a`; same in v2.0.6/v2.0.7-SNAPSHOT.

**What happens**

The library ships one table, `assets/weight_for_height.csv`, with WHO weight-for-**height** values (65.0–120.0 cm, all rows
`lorh = H`), and `WeightForHeightZScore.getZScore(gender, weight, height)` takes no age
([WeightForHeightZScore.java L9-L19](https://github.com/OpenSRP/opensrp-client-growth-monitoring/blob/7f97c0a431bd6bfea5fd8149d620fa8ac8802425/opensrp-growth-monitoring/src/main/java/org/smartregister/growthmonitoring/domain/WeightForHeightZScore.java#L9-L19)). The WHO standards define:
* **weight-for-length** (45–110 cm) for children under 24 months (730 days), who are measured lying down;
* **weight-for-height** (65–120 cm) for children aged 24–60 months.

The WHO height table is the length table shifted by the 0.7 cm length–height difference. So scoring a lying length on it
reads the child as about 0.7 cm too short for their weight, which pushes the z-score down. Infants shorter than 65 cm find no
row, so they get 0.0 (see the companion issue on 0.0 defaults). The requirement given in
OpenSRP/opensrp-client-chw#1171 already specified WFL for 0–23 months and WFH for 24–60 months.

**Repro / expected vs actual** (WHO values from the WHO 2006 LMS tables, with linear interpolation)
| Child | Library | WHO | Consequence |
|---|---|---|---|
| boy 12 mo, length 75.0 cm, 7.5 kg | −3.17 | −2.98 (WFL) | moderate wasting reported as severe (SAM) |
| girl 3 mo, length 58.0 cm, 3.6 kg | 0.0 | −4.45 (WFL) | severe wasting reported as "0.0" |

**Impact**: in a real survey of 22,756 children, after fixing the lookup problem (companion issue), 491 children would
still be classified differently from WHO, all of them under 2 years. 549 of the WHO-scored children are under 65 cm.

**Suggested fix**: ship the WHO weight-for-length table (45–110 cm) too. Pass the child's age (or DOB and measurement date)
to `getZScore`. Use WFL when age < 731 days and WFH otherwise, and return `null` outside 45–110 / 65–120 cm. Ideally,
also accept the measurement position and apply WHO's ±0.7 cm conversion when the child was measured standing under 2
years, or lying at 2 years or older.
