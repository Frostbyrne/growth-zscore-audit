# pedbp 2.1.0 -- a missing (NA) age / length returns a finite z-score instead of NA.
# Upstream: cppPGSF1(), range check and binary search compare against NaN, so they all
# evaluate FALSE and the search ends on the FIRST table row (age 0 / length 45 cm):
#   https://github.com/cran/pedbp/blob/2.1.0/src/growth_standards.cpp#L153-L205
#   (same code in https://github.com/dewittpe/pedbp/blob/v2.1.0/src/growth_standards.cpp#L153-L205)
# WHO-correct output: NA (no age -> no age-based z; no length -> no WFL z).
#   reference/.venv/bin/python verification/tools/who1.py sex=1 weight_kg=10   -> waz NA
stopifnot(packageVersion("pedbp") == "2.1.0")
library(pedbp)
show <- function(label, got, expected) cat(sprintf("%-55s library: %-10s WHO: %-6s %s\n", label,
  format(round(got, 4)), expected, if (is.na(got) == is.na(expected) && (is.na(got) || abs(got - expected) < 1e-6)) "MATCH" else "MISMATCH"))
show("z_weight_for_age(10 kg, boy, age = NA)",            z_weight_for_age(10, male = 1, age = NA_real_, source = "WHO"), NA)
show("z_length_for_age(80 cm, boy, age = NA)",            z_length_for_age(80, male = 1, age = NA_real_, source = "WHO"), NA)
show("z_bmi_for_age(16, boy, age = NA)",                  z_bmi_for_age(16, male = 1, age = NA_real_, source = "WHO"), NA)
show("z_head_circumference_for_age(46 cm, boy, age = NA)",z_head_circumference_for_age(46, male = 1, age = NA_real_, source = "WHO"), NA)
show("z_weight_for_length(9 kg, boy, length = NA)",       z_weight_for_length(9, male = 1, length = NA_real_, source = "WHO"), NA)
# what the NA input actually gets: the age-0 / 45 cm row
cat("for comparison, age = 0     :", z_weight_for_age(10, male = 1, age = 0, source = "WHO"), "\n")
cat("for comparison, length = 45 :", z_weight_for_length(9, male = 1, length = 45, source = "WHO"), "\n")
# vectorised use (typical survey data frame with some missing ages): no warning, no NA
print(z_weight_for_age(c(10, 10), male = 1, age = c(12, NA), source = "WHO"))
