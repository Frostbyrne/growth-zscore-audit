# AGD 0.45.0 -- y2z() replaces the LMS formula by log(y/M)/S whenever |L| <= 0.01
# (the L -> 0 limit), also inside adjust.tail(). The WHO weight-for-age table has 107 male days
# (1.65-1.94 y) with |L| <= 0.01, e.g. day 640: L = 0.0027, M = 11.554, S = 0.11263.
# The approximation error grows with z^2 (about L*S*z^2/2).
# Upstream: https://github.com/cran/AGD/blob/0.45.0/R/agd.r#L421 and #L518-L525
# Expected: reference/.venv/bin/python verification/tools/who1.py sex=1 age_days=640 weight_kg=7.0 -> waz -4.2611674554437412
#           (z_ind = ((7/11.554)^0.0027 - 1)/(0.0027*0.11263) before the restricted rule)
stopifnot(packageVersion("AGD") == "0.45.0")
library(AGD)
L <- 0.0027; M <- 11.554; S <- 0.11263; y <- 7.0
cat(sprintf("LMS z_ind exact : %.6f\n", ((y/M)^L - 1)/(L*S)))
cat(sprintf("log(y/M)/S      : %.6f\n", log(y/M)/S))
cat(sprintf("y2z(dec=6) plain: %s\n", y2z(y, x = 640/365.25, sex = "M", ref = who.wgt, dec = 6)))
cat(sprintf("y2z tail.adjust : %s   WHO %.6f\n",
            y2z(y, x = 640/365.25, sex = "M", ref = who.wgt, dec = 6, tail.adjust = TRUE), -4.2611674554437412))
