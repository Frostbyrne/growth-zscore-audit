**Target**: https://github.com/OpenSRP/opensrp-client-growth-monitoring/issues/new

**Title**: Growth dialogs reject heights above 100 cm, but height-for-age and WFH run to 60 months / 120 cm

**Version**: master `7f97c0a`.

**What happens**: `RecordGrowthDialogFragment` ([L296-L300](https://github.com/OpenSRP/opensrp-client-growth-monitoring/blob/7f97c0a431bd6bfea5fd8149d620fa8ac8802425/opensrp-growth-monitoring/src/main/java/org/smartregister/growthmonitoring/fragment/RecordGrowthDialogFragment.java#L296-L300)) and
`EditGrowthDialogFragment` ([L261](https://github.com/OpenSRP/opensrp-client-growth-monitoring/blob/7f97c0a431bd6bfea5fd8149d620fa8ac8802425/opensrp-growth-monitoring/src/main/java/org/smartregister/growthmonitoring/fragment/EditGrowthDialogFragment.java#L261)) refuse any height over 100 cm with
"Child height should not be less than 0cm and not above 100 cms." Meanwhile the library computes height-for-age up to
60 months, and its weight-for-height table goes up to 120 cm (`MAX_REPRESENTED_HEIGHT = 120f`). A median boy is about 103 cm
at 4 years and 110 cm at 5 (WHO).

**Impact**: for children of about 3.5–5 years no height can be saved, so they get no height-for-age or weight-for-height. In a
real survey of 22,756 under-5s, 2,613 (11.7 %) were taller than 100 cm.

**Suggested fix**: raise the upper bound to at least 120 cm, which is the WHO WFH table limit; WHO Anthro's data-entry limit
for length/height is 38–150 cm. Or make the bound configurable.
