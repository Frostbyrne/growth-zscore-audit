# growthstandards 0.1.7 (ki-tools, commit d06a4898) -- length/height handling for ages between
# 730 and 731 days uses the unrounded age with three inconsistent thresholds:
#   y_var "lenhtcm" (position unknown):  x <  731 -> treated as LENGTH ("lencm")      (L245-L249)
#   "htcm"  gets +0.7 cm only if          x <= 730                                     (L251-L254)
#   "lencm" gets -0.7 cm if               x >  730                                     (L256-L259)
# so a child of exactly 24.0 months (730.5 d) with unknown position is first called "length"
# and then has 0.7 cm subtracted as a length measured after 730 d. WHO rounds age to the
# nearest day, halves up (Anthro manual 3.2.1 p.8: 730.5 d -> 731) and makes no adjustment
# when the position is unknown (igrowup SAS; anthro).
# Upstream: https://github.com/ki-tools/growthstandards/blob/d06a4898c286a3ab9111a5e3525c3b9d0e9ae8aa/R/standard_who.R#L243-L264
# WHO-correct values (reference/.venv/bin/python verification/tools/who1.py ...):
#   sex=1 age_days=730.5 lenhei_cm=81.3              -> haz -1.9074892893182454 (not stunted)
#   sex=1 age_days=730.4 lenhei_cm=81.3 measure=h    -> haz -1.8993495823396136 (day 730: +0.7 cm)
#   sex=1 age_days=730.4 lenhei_cm=81.3 measure=l    -> haz -2.1285103096376469 (day 730: no adjustment)
# (Part of each difference is the separate interpolation of LMS between day 730 = length and
#  day 731 = height, see repro_3.R; the extra -0.7 cm accounts for ~0.23 z of it.)
stopifnot(packageVersion("growthstandards") == "0.1.7",
          packageDescription("growthstandards")$RemoteSha == "d06a4898c286a3ab9111a5e3525c3b9d0e9ae8aa")
library(growthstandards)
cmp <- function(label, got, expected) cat(sprintf("%-46s library: %8.4f  WHO: %8.4f  diff %+.4f\n", label, got, expected, got - expected))
cmp("boy 730.5 d, 81.3 cm, position unknown",  who_lenhtcm2zscore(730.5, 81.3, sex = "Male"), -1.9074892893182454)
cmp("  same, as 'htcm' (no adjustment expected)", who_htcm2zscore(730.5, 81.3, sex = "Male"), -1.9074892893182454)
cmp("boy 730.4 d, 81.3 cm standing ('htcm')",   who_htcm2zscore(730.4, 81.3, sex = "Male"), -1.8993495823396136)
cmp("boy 730.4 d, 81.3 cm lying ('lencm')",     who_lencm2zscore(730.4, 81.3, sex = "Male"), -2.1285103096376469)
cat("stunted (HAZ < -2) at 24.0 months, position unknown?  library:",
    who_lenhtcm2zscore(730.5, 81.3, sex = "Male") < -2, "  WHO: FALSE\n")
