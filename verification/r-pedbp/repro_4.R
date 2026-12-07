# pedbp 2.1.0 -- LOW-severity behaviours.
#  (a) ages 1856 < age < 1856.5 d (WHO rounds to day 1856, still valid): length_for_age and
#      head_circumference_for_age return NaN + warning "above upper limit" (strict x > max test,
#      src/growth_standards.cpp L157-L163).
#  (b) a weight of 0 gives a finite z-score instead of NA.
#  (c) default source is "CDC" (documented; option pedbp_pgs_source) -- forgetting source = "WHO"
#      silently gives CDC 2000 values.
# Upstream: https://github.com/cran/pedbp/blob/2.1.0/src/growth_standards.cpp#L157-L163
# WHO-correct values (verification/tools/who1.py sex=1 age_days=1856.4 lenhei_cm=110 headc_cm=50):
#   haz -0.10641170700920363, hcz -0.51788656191369656 ; weight 0 -> NA
stopifnot(packageVersion("pedbp") == "2.1.0")
library(pedbp)
m <- 1856.4 / 30.4375
cat("(a) HAZ boy 1856.4 d 110 cm:", suppressWarnings(z_length_for_age(110, 1, m, source = "WHO")), " WHO: -0.1064\n")
cat("(a) HCZ boy 1856.4 d 50 cm: ", suppressWarnings(z_head_circumference_for_age(50, 1, m, source = "WHO")), " WHO: -0.5179\n")
cat("(b) WAZ boy 400 d 0 kg:     ", z_weight_for_age(0, 1, 400 / 30.4375, source = "WHO"), " WHO: NA\n")
cat("(c) WAZ boy 12 mo 9 kg, default source:", z_weight_for_age(9, 1, 12), " with source='WHO':", z_weight_for_age(9, 1, 12, source = "WHO"), "\n")
