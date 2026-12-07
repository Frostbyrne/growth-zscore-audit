# cdcanthro 0.6.0 -- repro 3 (negligible): who_ref_data stores the WHO L, M, S values with
# single-precision rounding (e.g. M = 49.8842010498047 instead of 49.8842), so z-scores differ
# from exact WHO arithmetic by up to ~3e-6 (max seen: 3.1e-6 on cases.csv). No clinical effect.
# Upstream: data/who_ref_data.rda (https://github.com/cran/cdcanthro/blob/0.6.0/data/who_ref_data.rda)
# WHO: boys day 0 length-for-age L 1, M 49.8842, S 0.03795 (WHO expanded tables; anthro).
# Expected: who1.py sex=1 age_days=0 lenhei_cm=52 -> haz 1.1176345549362151 (exact)
stopifnot(packageVersion("cdcanthro") == "0.6.0")
library(cdcanthro)
r <- who_ref_data[who_ref_data$denom == "forage" & who_ref_data$sexn == 1 & who_ref_data$agedays == 0, ]
print(sprintf("%.15g", c(L = r$len_l, M = r$len_m, S = r$len_s)))
d <- data.frame(sex = 1, agedays = 0, lenhei = 52)
cat(sprintf("who_lhaz = %.12f ; exact WHO = %.12f\n",
            as.data.frame(who_z(d, agedays = agedays, lenhei = lenhei))$who_lhaz, 1.1176345549362151))
