# zscorer 0.3.1 -- repro 2: when the measurement position is unknown (standing = 3, also the
# default when 'standing' is NULL), weight-for-length vs weight-for-height is chosen by the
# 87 cm rule even though the child's age is known. WHO uses the 87 cm rule only when age is
# unknown; with known age the table follows age (< 731 d WFL, >= 731 d WFH).
# This is documented in ?addWGSR ("height rules (for wfh or wfl) will be applied"), i.e. a
# design choice, but it changes WHZ for every child aged >= 24 mo shorter than 87 cm and every
# child < 24 mo of 87 cm or more. (WFL(x) == WFH(x - 0.7) in the WHO tables, so the effect is
# the same as a 0.7 cm measurement error.)
#
# Upstream source:
#   https://github.com/cran/zscorer/blob/0.3.1/R/addWGSR.R#L337-L342   standing == 3: wfl if < 87 cm else wfh
#   https://github.com/cran/zscorer/blob/0.3.1/R/addWGSR.R#L58-L64     documentation of 'standing'
# WHO: Anthro manual s3.3.2 table p.12 (age < 24 mo -> length table, >= 24 mo -> height table);
#      87 cm rule only for unknown age: Anthro manual s1.1 p.1 and s3.2.3 p.9; igrowup SAS l.370-375.
# Expected (reference):
#   who1.py sex=1 age_days=1100 weight_kg=8.9 lenhei_cm=80 -> whz -2.1462463761727394 (-2.15; MAM)
#   who1.py sex=1 age_days=1100 weight_kg=9 lenhei_cm=80  -> whz -2.0034333677101559 (-2.00 at 2 dp)
#   who1.py sex=1 age_days=600  weight_kg=12 lenhei_cm=88 -> whz -0.24404516405633047 (-0.24)
stopifnot(packageVersion("zscorer") == "0.3.1")
library(zscorer)
d <- data.frame(sex = c(1, 1, 1), age = c(1100, 1100, 600), weight = c(8.9, 9, 12), height = c(80, 80, 88))
invisible(capture.output(r <- addWGSR(data = d, sex = "sex", firstPart = "weight",
                                      secondPart = "height", index = "wfh")))
r$who <- c(-2.15, -2.00, -0.24)
print(r)
