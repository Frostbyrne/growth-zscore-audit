# childsds 0.9.11 -- sds() with who.ref linearly interpolates the WHO LMS parameters in age
# ACROSS the length->height step between day 730 (length-based) and day 731 (height-based).
# A child aged exactly 2.0 years (= 730.5 days = 24.0 months, a very common recorded age)
# therefore gets the average of the length and the height LMS, i.e. a reference 0.34 cm
# above the WHO height-for-age median used for a 24-month-old.
#
# Upstream source (approx() of every parameter at the exact age):
#   https://github.com/cran/childsds/blob/0.9.11/R/sdsvals.r#L59-L68
# WHO rule: non-integer age is rounded to a whole day (730.5 -> 731, height-based):
#   WHO Anthro for PC manual (2011) sec. 3.2.1 p.8 ("when age is imported as exactly 24 months,
#   the software will derive 731 days and not 730.5"); WHO 2006 Methods & Development report p.xviii
#   ("24 months corresponds to 731 days").
# Expected values: reference/.venv/bin/python verification/tools/who1.py sex=1 age_days=730.5 lenhei_cm=81.2
#   -> haz -1.9402061184577107 (WHO software, 2 dp: -1.94)
stopifnot(packageVersion("childsds") == "0.9.11")
library(childsds); data(who.ref, package = "childsds")
h <- function(height, age_years) sds(value = height, age = age_years, sex = "male",
                                     male = "male", female = "female",
                                     item = "height", ref = who.ref, type = "SDS")
cat("boy, height 81.2 cm (standing, the position WHO expects at 24 months)\n")
cat(sprintf("  age 2.0 y (730.5 d)        : childsds %.4f   WHO %.4f  (day 731)\n", h(81.2, 2), -1.9402061184577107))
cat(sprintf("  age 731/365.25 y (731 d)   : childsds %.4f   WHO %.4f\n", h(81.2, 731/365.25), -1.9402061184577107))
cat(sprintf("  age 730/365.25 y (730 d)   : childsds %.4f   (length-based day 730)\n", h(81.2, 730/365.25)))
p <- who.ref@refs$height@params$male; print(p[730:733, ])
z <- h(81.2, 2)
cat("classification at age 2.0 y: childsds", ifelse(z < -2, "STUNTED (< -2)", "not stunted"),
    "| WHO: not stunted (-1.94)\n")
