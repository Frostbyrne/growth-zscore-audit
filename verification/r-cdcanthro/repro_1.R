# cdcanthro 0.6.0 -- repro 1 (documented behaviour; WHO ambiguity B1): non-integer agedays are
# rounded with R round() (exact .5 -> even), so 730.5 d (= exactly 24.0 months x 30.4375) becomes
# day 730 (length-based standards). WHO software derives day 731 (height-based). The function
# warns ("Non-integer agedays found; rounded to whole days.") and ?who_z asks for age in
# *completed* days, with a months recipe ((months + 0.5) * 30.4375, rounded) that never yields .5.
#
# Upstream source (cdcanthro 0.6.0, CRAN mirror tag 0.6.0 = commit 4b3f1fb):
#   https://github.com/cran/cdcanthro/blob/0.6.0/R/who_z.R#L144-L147   warning + av <- round(av)
#   https://github.com/cran/cdcanthro/blob/0.6.0/R/who_z.R#L201-L205   WFL only for agedays <= 730
#   https://github.com/cran/cdcanthro/blob/0.6.0/man/who_z.Rd#L32-L35  agedays documentation
# WHO: Anthro manual (2011) s3.2.1 p.8 (730.5 d -> 731 d); 731 d is height-based (TR1 p.xviii).
# Expected (reference): reference/.venv/bin/python verification/tools/who1.py sex=1 age_days=730.5 weight_kg=13.9 lenhei_cm=88.7
#   haz 0.51355606700218682, whz 1.2200870370386416 (WFH), baz 1.2207042728050598
# Input = survey.csv id 6 (position not recorded, so no +-0.7 cm conversion applies).
stopifnot(packageVersion("cdcanthro") == "0.6.0")
library(cdcanthro)
d <- data.frame(sex = 1, agedays = c(730.5, 731), wt = 13.9, lenhei = 88.7)
o <- withCallingHandlers(who_z(d, agedays = agedays, wt = wt, lenhei = lenhei),
       warning = function(w) { cat("warning:", conditionMessage(w), "\n"); invokeRestart("muffleWarning") })
print(as.data.frame(o)[, c("agedays", "who_lhaz", "who_wflz", "who_bmiz")])
cat("WHO for 730.5 d (= day 731): haz 0.514, whz 1.220 (weight-for-height), baz 1.221\n")
