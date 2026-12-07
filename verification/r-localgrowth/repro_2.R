# localgrowth 0.1.2.9000 -- type = "WFH" uses ONE combined table: WHO weight-for-length below
# 80.5 cm and weight-for-height from 80.5 cm, regardless of age. This is documented
# ("For CDC and WHO references, height and length are combined together, with a junction ...
# 80.5 cm for weight for height."), but it is not the WHO rule: WHO selects the length table for
# age < 731 days (45-110 cm) and the height table for age >= 731 days (65-120 cm).
# A 3-year-old shorter than 80.5 cm (i.e. a stunted child, where WHZ matters most) is scored on
# the length table; a child under 2 longer than 80.5 cm is scored on the height table.
# Upstream: https://github.com/adblackwell/localgrowth/blob/81ce799bdc6da90d48e5ad8afd6ad0f3b19494d2/R/functions.R#L89
#           (sysdata.rda WHO.WFH rows: 80.4 cm = WFL row, 80.5 cm = WFH row)
# WHO rule: WHO Anthro for PC manual (2011) table p.12; WHO MGRS (2006) p.xviii.
# Expected:
#   reference/.venv/bin/python verification/tools/who1.py sex=1 age_days=1096 weight_kg=8.6 lenhei_cm=78.0 measure=h -> whz -2.1275442945378834 (WFH table)
#   reference/.venv/bin/python verification/tools/who1.py sex=1 age_days=548  weight_kg=9.9 lenhei_cm=85.0 measure=l -> whz -1.8811644082528708 (WFL table)
stopifnot(packageDescription("localgrowth")$RemoteSha == "81ce799bdc6da90d48e5ad8afd6ad0f3b19494d2")
suppressPackageStartupMessages(library(localgrowth))
z1 <- growthRef(78.0, 8.6, sex = c(1), type = "WFH", pop = "WHO")
z2 <- growthRef(85.0, 9.9, sex = c(1), type = "WFH", pop = "WHO")
cl <- function(z) ifelse(z < -3, "SAM", ifelse(z < -2, "MAM", "not wasted"))
cat(sprintf("boy 3.0 y, 78.0 cm standing, 8.6 kg : localgrowth %.4f (%s)  WHO %.4f (MAM)\n", z1, cl(z1), -2.1275442945378834))
cat(sprintf("boy 1.5 y, 85.0 cm lying,    9.9 kg : localgrowth %.4f (%s)  WHO %.4f (not wasted)\n", z2, cl(z2), -1.8811644082528708))
