# localgrowth 0.1.2.9000 (GitHub 81ce799) -- growthRef()/getZ() with a single (scalar) `sex`
# value return a z-score for the FIRST observation only. The documentation says:
# "@param sex a single value or vector of sexes".
# .matchLMS() builds L <- ifelse(sex == "Male", L.M(x), L.F(x)); ifelse() returns a result of
# length(sex) = 1, so L, M and S have length 1. With the default rule = 1 the out-of-range
# assignments M[sex == "Male" & x < rangeM[1]] <- NA (logical index of length(x)) then pad M
# with NA, so every observation after the first gets NA. With rule = 2 nothing pads M and the
# first observation's L, M, S are recycled, i.e. every later child gets a WRONG z-score.
# (getLMS() replicates a scalar sex -- `if(length(sex)==1) sex<-rep(sex,length(x))` -- but
# getZ()/growthRef() do not.)
# Upstream: https://github.com/adblackwell/localgrowth/blob/81ce799bdc6da90d48e5ad8afd6ad0f3b19494d2/R/functions.R#L57-L68
#           doc: same file #L112 ; getLMS replicates: same file #L204
# Expected (WHO, exact table days):
#   reference/.venv/bin/python verification/tools/who1.py sex=1 age_days=365  weight_kg=9.6  -> waz -0.043748
#   reference/.venv/bin/python verification/tools/who1.py sex=1 age_days=1461 weight_kg=16.3 -> waz -0.023482
stopifnot(packageDescription("localgrowth")$RemoteSha == "81ce799bdc6da90d48e5ad8afd6ad0f3b19494d2")
suppressPackageStartupMessages(library(localgrowth))
age <- c(365, 1461) / 365.25          # two boys, 1 and 4 years old
wt  <- c(9.6, 16.3)                   # both close to the WHO median
cat("sex as a vector c(1,1):", growthRef(age, wt, sex = c(1, 1), type = "Weight", pop = "WHO"), "\n")
cat("sex as a scalar 1     :", growthRef(age, wt, sex = 1,       type = "Weight", pop = "WHO"), "\n")
cat("sex as a scalar 'm'   :", growthRef(age, wt, sex = "m",     type = "Weight", pop = "WHO"), "\n")
cat("scalar 1, rule = 2    :", growthRef(age, wt, sex = 1, type = "Weight", pop = "WHO", rule = 2), "\n")
cat("WHO                   : -0.043748 -0.023482\n")
