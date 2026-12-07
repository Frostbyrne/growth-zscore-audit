# localgrowth 0.1.2.9000 -- plain LMS z-score (ZfromLMS, documented formula), without the
# WHO restricted application beyond +-3 SD for weight-for-age, weight-for-length/height and BMI.
# Upstream: https://github.com/adblackwell/localgrowth/blob/81ce799bdc6da90d48e5ad8afd6ad0f3b19494d2/R/functions.R#L12-L15
# WHO rule: WHO MGRS (2006) Methods & Development ch.7 pp.302-303.
# Expected: who1.py sex=1 age_days=731 weight_kg=8.0 lenhei_cm=85.0 measure=h -> whz -4.6843666717609482 ; waz -3.6091694680561217
stopifnot(packageDescription("localgrowth")$RemoteSha == "81ce799bdc6da90d48e5ad8afd6ad0f3b19494d2")
suppressPackageStartupMessages(library(localgrowth))
cat(sprintf("WFH boy 2 y 85.0 cm 8.0 kg: localgrowth %.4f  WHO %.4f\n",
            growthRef(85.0, 8.0, sex = c(1), type = "WFH", pop = "WHO"), -4.6843666717609482))
cat(sprintf("WFA boy 731 d 8.0 kg      : localgrowth %.4f  WHO %.4f\n",
            growthRef(731/365.25, 8.0, sex = c(1), type = "Weight", pop = "WHO"), -3.6091694680561217))
