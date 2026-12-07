# zscorer 0.3.1 -- repro 4 (bug): the internal MUAC-for-age table has two rows for days 1825 and
# 1855 (per sex): the WHO 2007 row and a row from the Berkley et al. 5-19 y extension added in
# 0.3.1. approx(..., ties = "ordered") then uses the extension's L/M/S for children whose
# rounded age is 1825 or 1855 days, so their MUAC-for-age z-scores are off by ~0.05 at -2 SD
# and ~0.1 at -3 SD.
#
# Upstream source:
#   https://github.com/cran/zscorer/blob/0.3.1/R/addWGSR.R#L360-L364  approx(lkpIndexSex$given, ..., ties = "ordered")
#   https://github.com/cran/zscorer/blob/0.3.1/NEWS.md#L11            "updated MUAC for age ... up to 19 years ... Berkley"
#   data: R/sysdata.rda (wgsrData), index == "mfa"
# WHO MUAC-for-age table, boys day 1825: L -0.3978, M 16.5178, S 0.08623 (WHO expanded table / anthro).
# Expected (reference): who1.py sex=1 age_days=1825 muac_cm=12.91 -> acz -3.002526131734422 (-3.00)
#                       who1.py sex=1 age_days=1825 muac_cm=11.7  -> acz -4.1360868097900951 (-4.14)
stopifnot(packageVersion("zscorer") == "0.3.1")
library(zscorer)
w <- zscorer:::wgsrData
print(w[w$index == "mfa" & w$given %in% c(1824, 1825, 1826, 1855), ])
for (m in c(12.91, 11.7))
  cat(sprintf("boy 1825 d, MUAC %5.2f cm: zscorer %6.3f  (1824 d: %6.3f, 1826 d: %6.3f)\n", m,
      getWGSR(1, m, 1825, index = "mfa"), getWGSR(1, m, 1824, index = "mfa"),
      getWGSR(1, m, 1826, index = "mfa")))
cat("WHO reference at 1825 d: -3.003 (12.91 cm), -4.136 (11.7 cm)\n")
