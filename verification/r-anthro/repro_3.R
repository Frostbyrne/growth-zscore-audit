# r-anthro repro 3 (AMBIGUITIES A3): weight-for-height interpolation bracket computed with
# trunc(lenhei*10 + 1) in IEEE double. For 103.1 cm measured lying at >= 731 d, clenhei = 103.1 - 0.7
# = 102.39999999999999, so low = 102.3 but upp = 102.5 (not 102.4): the LMS of ~102.5 cm is used.
# anthro 1.1.0  https://github.com/cran/anthro/blob/1.1.0/R/z-score-weight-for-lenhei.R#L45-L47
# (exhaustive scan of 1- and 2-decimal inputs 44-121 cm with 0/+0.7/-0.7: only 103.1 cm lying >= 731 d
#  and 51.9 cm lying >= 731 d (outside WFH range) trigger it)
# Reference: who1.py sex=1 age_days=1000 weight_kg=14.0 lenhei_cm=103.1 measure=l -> WHZ -1.6770 (-1.68)
stopifnot(packageVersion("anthro") == "1.1.0")
suppressPackageStartupMessages(library(anthro))
x <- 103.1 - 0.7
cat(sprintf("clenhei = %.17g ; trunc(x*10)/10 = %.1f ; trunc(x*10+1)/10 = %.1f\n",
            x, trunc(x * 10) / 10, trunc(x * 10 + 1) / 10))
a <- anthro_zscores(sex = 1, age = 1000, weight = 14.0, lenhei = 103.1, measure = "l")$zwfl
b <- anthro_zscores(sex = 1, age = 1000, weight = 14.0, lenhei = 102.4, measure = "h")$zwfl
cat("103.1 cm lying  (=102.4 cm height):", a, "\n102.4 cm standing (same child)     :", b,
    "\nWHO reference                      : -1.68 (-1.6770)\n")
