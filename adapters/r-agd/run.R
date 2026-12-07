# Adapter: AGD (Analysis of Growth Data), y2z() with the bundled WHO references
source("/work/adapters/r-common/common.R")
suppressPackageStartupMessages(library(AGD))
a <- args_or_die(); d <- read_cases(a[1]); n <- nrow(d)
sex   <- ifelse(d$sex == 1, "M", "F")
age_y <- d$age_days / 365.25           # who.* refs are indexed by age in years

# Documented defaults kept: dist = "LMS", dec = 3 (output rounded to 3 dp),
# tail.adjust = FALSE (WHO restricted application NOT applied by default).
yz <- function(y, x, ref, label) safely(as.numeric(
  y2z(y = y, x = x, sex = sex, ref = ref)), n, label)

# No measure parameter -> WHO +/-0.7 cm pre-adjustment; WFL/WFH table by age.
lh  <- who_adjust_lenhei(d$lenhei_cm, d$age_days, d$measure)
bmi <- d$weight_kg / (lh / 100)^2
# The library never sees length: BMI is computed here, so a length <= 0 (cases tagged
# missing:lenhei=0 / -75) must not be turned into a BMI by the adapter itself.
bmi[!(lh > 0)] <- NA_real_
len_tab <- use_length_table(d$age_days, d$measure, lh)
w_len <- yz(d$weight_kg, lh, AGD::who.wfl, "wfl")
w_hei <- yz(d$weight_kg, lh, AGD::who.wfh, "wfh")

res <- data.frame(id = d$id,
  waz = yz(d$weight_kg, age_y, AGD::who.wgt, "wfa"),
  haz = yz(lh, age_y, AGD::who.hgt, "hfa"),
  whz = ifelse(len_tab %in% TRUE, w_len, ifelse(len_tab %in% FALSE, w_hei, NA_real_)),
  baz = yz(bmi, age_y, AGD::who.bmi, "bfa"),
  hcz = yz(d$headc_cm, age_y, AGD::who.hdc, "hcfa"))
write_results(res, a[2])
