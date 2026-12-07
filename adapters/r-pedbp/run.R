# Adapter: pedbp, z_*() growth-standard functions with source = "WHO"
source("/work/adapters/r-common/common.R")
suppressPackageStartupMessages(library(pedbp))
a <- args_or_die(); d <- read_cases(a[1]); n <- nrow(d)
male <- ifelse(d$sex == 1, 1L, 0L)
age_m <- d$age_days / 30.4375          # documented unit: age in months

z <- function(f, q, x, label) safely(withCallingHandlers(
  f(q = q, male = male, x, source = "WHO"),
  warning = function(w) { message("[", label, "] ", conditionMessage(w))
                          invokeRestart("muffleWarning") }), n, label)

# No measure parameter -> WHO +/-0.7 cm pre-adjustment. WHO "length_for_age"
# covers 0-61 months (length <24 mo, height after) and is what an under-5 user
# would call; "height_for_age" (WHO source) only starts at 61 months.
lh  <- who_adjust_lenhei(d$lenhei_cm, d$age_days, d$measure)
bmi <- ifelse(lh > 0, d$weight_kg / (lh / 100)^2, NA_real_)  # no BMI from a length <= 0 (the library never sees it)
len_tab <- use_length_table(d$age_days, d$measure, lh)
w_len <- z(z_weight_for_length, d$weight_kg, lh, "wfl")
w_hei <- z(z_weight_for_height, d$weight_kg, lh, "wfh")

res <- data.frame(id = d$id,
  waz = z(z_weight_for_age, d$weight_kg, age_m, "wfa"),
  haz = z(z_length_for_age, lh, age_m, "lfa"),
  whz = ifelse(len_tab %in% TRUE, w_len, ifelse(len_tab %in% FALSE, w_hei, NA_real_)),
  baz = z(z_bmi_for_age, bmi, age_m, "bfa"),
  hcz = z(z_head_circumference_for_age, d$headc_cm, age_m, "hcfa"))
write_results(res, a[2])
