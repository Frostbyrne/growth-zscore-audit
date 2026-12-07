# Adapter: growthstandards (ki-tools, formerly HBGDki), who_value2zscore()
source("/work/adapters/r-common/common.R")
suppressPackageStartupMessages(library(growthstandards))
a <- args_or_die(); d <- read_cases(a[1]); n <- nrow(d)
sex <- ifelse(d$sex == 1, "Male", "Female")

wz <- function(x, y, x_var, y_var, label) safely(suppressMessages(
  who_value2zscore(x = x, y = y, x_var = x_var, y_var = y_var, sex = sex)), n, label)

# Length/height-for-age: the library takes the measurement type through y_var
# ("lencm" measured lying, "htcm" measured standing, "lenhtcm" unknown) and
# applies the +/-0.7 cm switch itself -> raw lenhei passed.
yv <- ifelse(is.na(d$measure), "lenhtcm", ifelse(d$measure == "l", "lencm", "htcm"))
haz <- wz(d$age_days, d$lenhei_cm, "agedays", yv, "haz")

# WFL/WFH and BMI: no measure handling in the library for these -> WHO
# pre-adjustment of lenhei, table chosen by age (<731 d -> wtkg_lencm).
lh <- who_adjust_lenhei(d$lenhei_cm, d$age_days, d$measure)
xv <- ifelse(use_length_table(d$age_days, d$measure, lh) %in% FALSE, "htcm", "lencm")
whz <- wz(lh, d$weight_kg, xv, "wtkg", "whz")
bmi <- ifelse(lh > 0, d$weight_kg / (lh / 100)^2, NA_real_)  # no BMI from a length <= 0 (the library never sees it)

res <- data.frame(id = d$id,
  waz = wz(d$age_days, d$weight_kg, "agedays", "wtkg", "waz"),
  haz = haz, whz = whz,
  baz = wz(d$age_days, bmi, "agedays", "bmi", "baz"),
  hcz = wz(d$age_days, d$headc_cm, "agedays", "hcircm", "hcz"),
  acz = wz(d$age_days, d$muac_cm, "agedays", "muaccm", "acz"),
  tsz = wz(d$age_days, d$tsf_mm, "agedays", "tsftmm", "tsz"),
  ssz = wz(d$age_days, d$ssf_mm, "agedays", "ssftmm", "ssz"))
write_results(res, a[2])
