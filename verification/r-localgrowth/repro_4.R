# localgrowth 0.1.2.9000 -- default method = "fmm" fits a cubic spline through the daily WHO
# L, M, S values, including across the length->height step between day 730 and day 731
# (WHO.Height / WHO.BMI are one combined table with a "junction at 2 years"). For non-integer
# ages the spline is evaluated between two days; next to the step it over/undershoots.
# At exactly 2.0 years (730.5 d = 24.0 months) WHO uses day 731 (height-based).
# Upstream: https://github.com/adblackwell/localgrowth/blob/81ce799bdc6da90d48e5ad8afd6ad0f3b19494d2/R/functions.R#L48-L59
# WHO rule: WHO Anthro for PC manual (2011) 3.2.1 p.8; WHO MGRS (2006) p.xviii.
# Expected: who1.py sex=1 age_days=730.5 lenhei_cm=81.2 -> haz -1.9402061184577107
stopifnot(packageDescription("localgrowth")$RemoteSha == "81ce799bdc6da90d48e5ad8afd6ad0f3b19494d2")
suppressPackageStartupMessages(library(localgrowth))
z <- growthRef(2, 81.2, sex = c(1), type = "Height", pop = "WHO")
cat(sprintf("boy 81.2 cm, age 2.0 y: localgrowth %.4f   WHO %.4f\n", z, -1.9402061184577107))
cat("classification: localgrowth", ifelse(z < -2, "STUNTED", "not stunted"), "| WHO: not stunted\n")
for (d in c(729.5, 730.25, 730.5, 730.75, 731.5))
  cat(sprintf("  M at %.2f d = %.4f\n", d, getLMS(d/365.25, 1, localgrowth:::WHO.Height)$Mu))
