**Target**: https://github.com/OpenSRP/opensrp-client-growth-monitoring/issues/new

**Title**: Weight-for-age / height-for-age use the nearest *monthly* WHO row: large errors in young infants

**Version**: master `7f97c0a`; same code since v1.1.x.

**What happens**

`WeightZScore.calculate` and `HeightZScore.calculate` work out the age in months as `Math.round(ms / 2629746000)`
(30.44-day months) and take that monthly LMS row
([WeightZScore.java L39, L62-L77](https://github.com/OpenSRP/opensrp-client-growth-monitoring/blob/7f97c0a431bd6bfea5fd8149d620fa8ac8802425/opensrp-growth-monitoring/src/main/java/org/smartregister/growthmonitoring/domain/WeightZScore.java#L39-L77), [HeightZScore.java L40](https://github.com/OpenSRP/opensrp-client-growth-monitoring/blob/7f97c0a431bd6bfea5fd8149d620fa8ac8802425/opensrp-growth-monitoring/src/main/java/org/smartregister/growthmonitoring/domain/HeightZScore.java#L40)).
This means a 16-day-old is scored against the 1-month (day 30) row, and a 46-day-old against the 2-month (day 61) row. In the
first months weight and length change fast, so a two-week shift moves the z-score by about 1 SD. WHO publishes the standards
by **day** (0–1856), and WHO Anthro, igrowup and the anthro R package look up the row for the child's age in whole days.

There is a second effect at month 24. The height CSVs list month 24 twice: the length row, then the height row. The table is
`UNIQUE(sex, month) ON CONFLICT REPLACE` ([HeightZScoreRepository.java L27-L43](https://github.com/OpenSRP/opensrp-client-growth-monitoring/blob/7f97c0a431bd6bfea5fd8149d620fa8ac8802425/opensrp-growth-monitoring/src/main/java/org/smartregister/growthmonitoring/repository/HeightZScoreRepository.java#L27-L43)),
so the height row wins. Children aged 715–730 days (still in the WHO length range) are therefore scored on the height row.

**Repro / expected vs actual** (girl, weight 3.0 kg; WHO = WHO 2006 daily WFA table, weight-for-age z)
| Age | Library | WHO |
|---|---|---|
| 15 d | −0.52 | −1.26 |
| 16 d | **−2.36** (underweight) | **−1.33** (normal) |
| 42 d (6-week vaccine visit) | **−2.36** (moderate) | **−3.06** (severe) |
| 46 d | −4.02 | −3.27 |

**Impact**: in our test set of 26,122 cases, this row selection alone causes 315 weight-for-age and 464 height-for-age
classification differences (normal / moderate / severe). The z-score is off by more than 0.5 for 330 and 493 cases, all in
early infancy, which is when immunization registers such as ZEIR weigh children most often.

**Suggested fix**: use WHO's daily tables (the expanded tables, day 0–1856, available from WHO). Take age in whole days
(round to the nearest day) and pick the length-based row below 731 days and the height-based row from 731 days. If the
monthly tables must stay, interpolate L, M and S between months instead of rounding to the nearest month.
