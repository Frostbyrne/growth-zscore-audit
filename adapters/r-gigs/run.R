# Adapter: gigs (rOpenSci), value2zscore(family = "who_gs", acronym = ...)
source("/work/adapters/r-common/common.R")
suppressPackageStartupMessages(library(gigs))
a <- args_or_die(); d <- read_cases(a[1]); n <- nrow(d)
sex <- ifelse(d$sex == 1, "M", "F")

v2z <- function(y, x, acronym) safely(withCallingHandlers(
  value2zscore(y = y, x = x, sex = sex, family = "who_gs", acronym = acronym),
  warning = function(w) { message("[", acronym, "] ", conditionMessage(w))
                          invokeRestart("muffleWarning") }), n, acronym)

# No measure parameter -> WHO +/-0.7 cm pre-adjustment; WFL (<731 d) vs WFH
# (>=731 d) chosen by age, the same rule gigs itself uses in gigs_wlz().
lh  <- who_adjust_lenhei(d$lenhei_cm, d$age_days, d$measure)
bmi <- ifelse(lh > 0, d$weight_kg / (lh / 100)^2, NA_real_)  # no BMI from a length <= 0 (the library never sees it)
len_tab <- use_length_table(d$age_days, d$measure, lh)
w_len <- v2z(d$weight_kg, lh, "wfl")
w_hei <- v2z(d$weight_kg, lh, "wfh")

res <- data.frame(id = d$id,
  waz = v2z(d$weight_kg, d$age_days, "wfa"),
  haz = v2z(lh, d$age_days, "lhfa"),
  whz = ifelse(len_tab %in% TRUE, w_len, ifelse(len_tab %in% FALSE, w_hei, NA_real_)),
  baz = v2z(bmi, d$age_days, "bfa"),
  hcz = v2z(d$headc_cm, d$age_days, "hcfa"),
  acz = v2z(d$muac_cm, d$age_days, "acfa"),
  tsz = v2z(d$tsf_mm, d$age_days, "tsfa"),
  ssz = v2z(d$ssf_mm, d$age_days, "ssfa"))
write_results(res, a[2])
