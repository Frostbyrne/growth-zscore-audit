**Target**: https://github.com/OpenSRP/opensrp-client-growth-monitoring/issues/new

**Title**: Weight-for-age / weight-for-height below −3 or above +3 SD don't use WHO's restricted LMS rule

**Version**: master `7f97c0a`.

**What happens**: `ZScore.getZ` ([ZScore.java L126-L132](https://github.com/OpenSRP/opensrp-client-growth-monitoring/blob/7f97c0a431bd6bfea5fd8149d620fa8ac8802425/opensrp-growth-monitoring/src/main/java/org/smartregister/growthmonitoring/domain/ZScore.java#L126-L132)) uses the plain LMS formula for
every value. For weight-based indicators, the WHO Child Growth Standards (Methods and development, 2006, ch. 7 pp. 302–303)
compute z beyond ±3 SD differently: z = −3 + (y − SD3neg)/(SD2neg − SD3neg) below −3, and the mirror formula above +3. WHO's
published SD4/SD4neg table columns are built this way, and so are WHO Anthro, igrowup and the anthro package.

**Expected vs actual**: boy, 30 months, 8.0 kg: library WAZ −4.36, WHO −4.18.

**Impact**: no change to the severe/moderate/normal category, because the two formulas agree at exactly ±3. But the displayed
z-score of severely malnourished or obese children is off: by more than 0.05 for 935 of 22,756 children in a real survey.
This also changes which records hit WHO's implausibility flags (WAZ < −6 or > +5).

**Suggested fix**: when |z| > 3 for weight-for-age, weight-for-length and weight-for-height, compute SD2 and SD3 from L, M and
S (SDk = M(1 + L·S·k)^(1/L)) and apply the formula above. Height-for-age is unaffected (L = 1).
