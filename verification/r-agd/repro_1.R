# AGD 0.45.0 -- y2z() with the bundled WHO references does NOT apply the WHO restricted
# application of the LMS method beyond +-3 SD unless the caller sets tail.adjust = TRUE
# (documented: "If TRUE then the WHO method for tail adjustment is applied. The default is FALSE."),
# and rounds every z-score to 3 decimals (dec = 3, documented).
# Upstream: https://github.com/cran/AGD/blob/0.45.0/R/agd.r#L396-L405 (defaults)
#           https://github.com/cran/AGD/blob/0.45.0/R/agd.r#L418-L423 (z, optional adjust.tail)
#           https://github.com/cran/AGD/blob/0.45.0/R/agd.r#L504     (round(z, dec))
# WHO rule: WHO MGRS (2006) Methods & Development ch.7 pp.302-303 (restricted application for
#   WFA, WFL/WFH, BMI-for-age).
# Expected: reference/.venv/bin/python verification/tools/who1.py sex=1 age_days=731 weight_kg=8.0 lenhei_cm=85.0 measure=h
#   -> whz -4.6843666717609482 ; waz -3.6091694680561217
stopifnot(packageVersion("AGD") == "0.45.0")
library(AGD)
cat("boy 731 d (2.0014 y), height 85.0 cm, weight 8.0 kg (severe wasting)\n")
cat(sprintf("  WFH default            : %s\n", y2z(y = 8.0, x = 85.0, sex = "M", ref = who.wfh)))
cat(sprintf("  WFH tail.adjust = TRUE : %s\n", y2z(y = 8.0, x = 85.0, sex = "M", ref = who.wfh, tail.adjust = TRUE)))
cat(sprintf("  WFH WHO                : %.6f\n", -4.6843666717609482))
cat(sprintf("  WFA default            : %s   WHO %.6f\n",
            y2z(y = 8.0, x = 731/365.25, sex = "M", ref = who.wgt), -3.6091694680561217))
