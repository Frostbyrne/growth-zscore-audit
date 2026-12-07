# zscorer 0.3.1 -- repro 1: non-integer age is rounded half-to-even, so 24.0 months
# (= 730.5 days, produced by zscorer's own documented months->days recipe
# agemons * (365.25 / 12)) is treated as day 730 (length-based standards), whereas the WHO
# Anthro manual derives day 731 (height-based standards).
#
# Upstream source (zscorer 0.3.1, CRAN mirror):
#   https://github.com/cran/zscorer/blob/0.3.1/R/addWGSR.R#L294-L300   round(secondPart, digits = 0) / round(thirdPart, 0)
#   https://github.com/cran/zscorer/blob/0.3.1/R/addWGSR.R#L301-L321   lfa/hfa chosen by rounded age < 731
#   https://github.com/cran/zscorer/blob/0.3.1/R/addWGSR.R#L99-L101    documented recipe: age <- agemons * (365.25 / 12)
# R's round() rounds an exact .5 to the even neighbour: round(730.5) == 730.
#
# WHO: Anthro for PC manual (2011) s3.2.1 p.8: age "exactly 24 months [730.5 d] ... the software
# will derive 731 days and not 730.5"; 731 d is height-based (TR1 p.xviii, s6.1 p.229).
# Expected (reference): reference/.venv/bin/python verification/tools/who1.py sex=1 age_days=730.5 weight_kg=13.9 lenhei_cm=88.7
#   haz 0.51355606700218682 (0.51), baz 1.2207042728050598 (1.22)
# Input = survey.csv id 6 (boy, 24 months, 13.9 kg, 88.7 cm, measurement position not recorded).
stopifnot(packageVersion("zscorer") == "0.3.1")
library(zscorer)
d <- data.frame(sex = 1, age = 24 * (365.25 / 12), weight = 13.9, height = 88.7)
cat("age in days passed:", d$age, "  round(age):", round(d$age), "\n")
out <- function(...) { invisible(capture.output(r <- addWGSR(...))); r }
haz <- out(data = d, sex = "sex", firstPart = "height", secondPart = "age", index = "hfa")$hfaz
baz <- out(data = d, sex = "sex", firstPart = "weight", secondPart = "height",
           thirdPart = "age", index = "bfa")$bfaz
cat(sprintf("HAZ: zscorer %5.2f   WHO %5.2f\n", haz, 0.51))
cat(sprintf("BAZ: zscorer %5.2f   WHO %5.2f\n", baz, 1.22))
# same child passed as 731 days gives the WHO value:
d$age <- 731
cat(sprintf("HAZ with age = 731: %5.2f\n",
            out(data = d, sex = "sex", firstPart = "height", secondPart = "age", index = "hfa")$hfaz))
