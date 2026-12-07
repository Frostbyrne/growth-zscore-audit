# pedbp 2.1.0 -- step-function lookup: the LMS row "at or below" x is used, no interpolation and
# no rounding to the nearest day / 0.1 cm. At exactly 24.0 months (= 730.5 days, how a survey age
# recorded in months converts) this picks day 730 = the LENGTH reference, while WHO rounds
# 730.5 d to day 731 = HEIGHT reference (WHO Anthro manual 3.2.1 p.8; igrowup SAS; anthro).
# Upstream: binary search returns the lower bracketing row, LMS taken from it unmodified:
#   https://github.com/cran/pedbp/blob/2.1.0/src/growth_standards.cpp#L153-L205
# WHO-correct values from the validated reference:
#   reference/.venv/bin/python verification/tools/who1.py sex=1 age_days=730.5 lenhei_cm=81.3 weight_kg=9.5
#     haz -1.9074892893182454 (not stunted)   baz -1.4405759744172164
#   reference/.venv/bin/python verification/tools/who1.py sex=1 age_days=300 weight_kg=8 lenhei_cm=70.05
#     whz -0.64803528841345548
stopifnot(packageVersion("pedbp") == "2.1.0")
library(pedbp)
cmp <- function(label, got, expected) cat(sprintf("%-48s library: %9.4f  WHO: %9.4f  diff %+.4f\n", label, got, expected, got - expected))
age_m <- 24                     # 24.0 months = 730.5 days
cmp("HAZ boy 24.0 mo, 81.3 cm (unknown position)", z_length_for_age(81.3, male = 1, age = age_m, source = "WHO"), -1.9074892893182454)
cmp("BAZ boy 24.0 mo, 9.5 kg / 81.3 cm",          z_bmi_for_age(9.5 / 0.813^2, male = 1, age = age_m, source = "WHO"), -1.4405759744172164)
cmp("WLZ boy, 8 kg, 70.05 cm",                     z_weight_for_length(8, male = 1, length = 70.05, source = "WHO"), -0.64803528841345548)
cat("70.05 cm gives the same z as 70.00 cm:", z_weight_for_length(8, 1, 70.00, source = "WHO"), "\n")
cat("HAZ at 24.0 mo < -2 (stunted)?  library:", z_length_for_age(81.3, 1, age_m, source = "WHO") < -2, " WHO: FALSE\n")
