# r-anthro repro 2 (AMBIGUITIES A2): a standing height under 9 months is treated as "implausible":
# the measure is set to NA, so the WHO +0.7 cm height->length conversion is NOT applied.
# anthro 1.1.0  https://github.com/cran/anthro/blob/1.1.0/R/z-score.R#L242-L250 (rule)
#               https://github.com/cran/anthro/blob/1.1.0/R/z-score.R#L90-L97  (documented: c9mo_flag, cmeasure)
# WHO: any child < 731 d measured standing gets +0.7 cm (Anthro manual 2011 §3.2.3 pp.8-9, table p.12;
# igrowup SAS; TR1 §3.1 p.13). No WHO document excludes children < 9 months.
# Input: girl, 202.2353 d (6.6 mo), 4.90 kg, 59.2 cm standing (cases.csv id 4232).
# Reference: who1.py sex=2 age_days=202.2353 weight_kg=4.90 lenhei_cm=59.2 measure=h
#   -> clenhei 59.9; HAZ -2.9745 (-2.97), WHZ -2.0040 (-2.00), BAZ -2.4198 (-2.42)
stopifnot(packageVersion("anthro") == "1.1.0")
suppressPackageStartupMessages(library(anthro))
z <- anthro_zscores(sex = 2, age = 202.2353, weight = 4.90, lenhei = 59.2, measure = "h")
print(data.frame(clenhei = z$clenhei, cmeasure = z$cmeasure, c9mo_flag = z$c9mo_flag,
                 zlen = z$zlen, zwfl = z$zwfl, zbmi = z$zbmi))
cat("WHO:      clenhei 59.9            zlen -2.97  zwfl -2.00  zbmi -2.42\n")
z2 <- anthro_zscores(sex = 2, age = 202.2353, weight = 4.90, lenhei = 59.9, measure = "l")
cat("same child entered as 59.9 cm lying: zlen", z2$zlen, " zwfl", z2$zwfl, " zbmi", z2$zbmi, "\n")
