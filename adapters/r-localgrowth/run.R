# Adapter: localgrowth (adblackwell), growthRef(..., pop = "WHO")
source("/work/adapters/r-common/common.R")
suppressPackageStartupMessages(library(localgrowth))
a <- args_or_die(); d <- read_cases(a[1]); n <- nrow(d)
age_y <- d$age_days / 365.25           # documented unit: age in years

# Documented defaults kept: method = "fmm" (cubic spline interpolation of
# L/M/S), rule = 1 (NA outside table range). Sex passed as 1/2 (documented).
gr <- function(x, y, type) safely(as.numeric(
  growthRef(x = x, y = y, sex = d$sex, type = type, pop = "WHO")), n, type)

# No measure parameter -> WHO +/-0.7 cm pre-adjustment. WHO "WFH" is a single
# combined table (length/height junction at 80.5 cm per the docs), so there is
# no WFL/WFH choice to make.
lh  <- who_adjust_lenhei(d$lenhei_cm, d$age_days, d$measure)
bmi <- d$weight_kg / (lh / 100)^2
# The library never sees length: BMI is computed here, so a length <= 0 (cases tagged
# missing:lenhei=0 / -75) must not be turned into a BMI by the adapter itself.
bmi[!(lh > 0)] <- NA_real_

res <- data.frame(id = d$id,
  waz = gr(age_y, d$weight_kg, "Weight"),
  haz = gr(age_y, lh, "Height"),
  whz = gr(lh, d$weight_kg, "WFH"),
  baz = gr(age_y, bmi, "BMI"))
write_results(res, a[2])
