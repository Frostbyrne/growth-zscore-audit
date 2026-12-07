# Adapter: childsds, sds(..., ref = who.ref)
source("/work/adapters/r-common/common.R")
suppressPackageStartupMessages(library(childsds))
a <- args_or_die(); d <- read_cases(a[1]); n <- nrow(d)
data(who.ref, package = "childsds")

age_y  <- d$age_days / 365.25                 # who.ref is tabulated at day/365.25 years
lh     <- who_adjust_lenhei(d$lenhei_cm, d$age_days, d$measure)  # no measure param
bmi    <- d$weight_kg / (lh / 100)^2
# The library never sees length: BMI is computed here, so a length <= 0 (cases tagged
# missing:lenhei=0 / -75) must not be turned into a BMI by the adapter itself.
bmi[!(lh > 0)] <- NA_real_

s <- function(value, x, item) safely(
  sds(value = value, age = x, sex = d$sex, item = item, ref = who.ref,
      type = "SDS", male = 1, female = 2), n, item)

# who.ref items: "wfl2" = weight-for-length 45-110 cm, "wfl" = weight-for-height 65-120 cm
len_tab <- use_length_table(d$age_days, d$measure, lh)
w_len <- s(d$weight_kg, lh, "wfl2")
w_hei <- s(d$weight_kg, lh, "wfl")
whz <- ifelse(len_tab %in% TRUE, w_len, ifelse(len_tab %in% FALSE, w_hei, NA_real_))

res <- data.frame(id = d$id,
  waz = s(d$weight_kg, age_y, "weight"),
  haz = s(lh, age_y, "height"),
  whz = whz,
  baz = s(bmi, age_y, "bmi"),
  hcz = s(d$headc_cm, age_y, "hc"),
  acz = s(d$muac_cm, age_y, "armc"),
  tsz = s(d$tsf_mm, age_y, "sftriceps"),
  ssz = s(d$ssf_mm, age_y, "sfsubscap"))
write_results(res, a[2])
