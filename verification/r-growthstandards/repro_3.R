# growthstandards 0.1.7 -- LOW-severity behaviours (documented or edge cases), one line each.
#  (a) non-integer ages: L, M, S linearly interpolated between daily rows (approx(), L283-L293),
#      also across the day-730 (length) / day-731 (height) step; WHO rounds to the nearest day.
#  (b) no upper age limit: who_coefs splices the WHO 2007 reference, so z-scores are returned
#      beyond 1856 days (WHO 2006 standards: NA above 60 completed months).
#  (c) a measurement of 0 gives a finite z-score instead of NA.
# Upstream: https://github.com/ki-tools/growthstandards/blob/d06a4898c286a3ab9111a5e3525c3b9d0e9ae8aa/R/standard_who.R#L276-L295
# WHO-correct values (verification/tools/who1.py):
#   sex=1 age_days=365.25 weight_kg=8 lenhei_cm=73 -> waz -1.7023096532934277 (day 365)
#   sex=1 age_days=730.5 lenhei_cm=85 (measured standing) -> haz -0.6969666111580293 (day 731)
#   age 1900 d -> NA ; weight 0 -> NA
stopifnot(packageVersion("growthstandards") == "0.1.7",
          packageDescription("growthstandards")$RemoteSha == "d06a4898c286a3ab9111a5e3525c3b9d0e9ae8aa")
library(growthstandards)
cat("(a) WAZ boy 365.25 d 8 kg:", who_wtkg2zscore(365.25, 8, sex = "Male"), " WHO: -1.7023096532934277\n")
cat("(a) HAZ boy 730.5 d 85 cm standing:", who_htcm2zscore(730.5, 85, sex = "Male"), " WHO: -0.6969666111580293\n")
cat("(b) WAZ boy 1900 d 18 kg:", who_wtkg2zscore(1900, 18, sex = "Male"), " WHO 2006: NA\n")
cat("(c) WAZ boy 400 d 0 kg:", who_wtkg2zscore(400, 0, sex = "Male"), " WHO: NA\n")
