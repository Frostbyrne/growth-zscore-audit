# zscorer 0.3.1 -- repro 5 (LOW, input validation): a zero measurement yields a finite, absurd
# z-score (only BMI-for-age rejects 0, see NEWS 0.3.1), and one negative weight makes addWGSR()
# stop for the WHOLE data frame ("missing value where TRUE/FALSE needed"), because
# (negative/M)^L is NaN and `if (z > 3)` fails.
# Upstream: https://github.com/cran/zscorer/blob/0.3.1/R/addWGSR.R#L266-L289 (checks),
#           https://github.com/cran/zscorer/blob/0.3.1/R/addWGSR.R#L365-L373 (if (z > 3) on NaN)
# WHO: a measurement <= 0 is invalid -> NA (anthro: "a measure <= 0 should result in zscores being NA").
stopifnot(packageVersion("zscorer") == "0.3.1")
library(zscorer)
cat("head circumference 0 cm, boy 400 d:", getWGSR(1, 0, 400, index = "hca"), " (WHO: NA)\n")
cat("weight 0 kg, length 75 cm lying:   ", getWGSR(1, 0, 75, index = "wfl", standing = 2), " (WHO: NA)\n")
d <- data.frame(sex = c(1, 1), age = c(400, 500), weight = c(10, -1))
r <- tryCatch({ invisible(capture.output(x <- addWGSR(d, "sex", "weight", "age", index = "wfa"))); x },
              error = function(e) paste("addWGSR error:", conditionMessage(e)))
print(r)
