# AGD 0.45.0 -- y2z() interpolates L, M, S linearly in age (approx()) across the WHO
# length->height step between day 730 (x = 1.9986) and day 731 (x = 2.0014) in who.hgt and who.bmi.
# A child aged exactly 2.0 years (= 730.5 d = 24.0 months) gets the average of the length and
# the height reference. WHO rounds the age to day 731 (height-based).
# Upstream: https://github.com/cran/AGD/blob/0.45.0/R/agd.r#L418-L421 ; who.hgt rows 730-733.
# WHO rule: WHO Anthro for PC manual (2011) 3.2.1 p.8 (24.0 months -> 731 days); WHO MGRS (2006) p.xviii.
# Expected: reference/.venv/bin/python verification/tools/who1.py sex=1 age_days=730.5 lenhei_cm=81.2 -> haz -1.9402061184577107
stopifnot(packageVersion("AGD") == "0.45.0")
library(AGD)
m <- who.hgt[who.hgt$sex == "M", ]; print(m[730:733, c("x", "L", "M", "S")])
z <- y2z(y = 81.2, x = 2, sex = "M", ref = who.hgt)
cat(sprintf("boy, 81.2 cm, age 2.0 y: AGD %s   WHO %.4f (day 731)\n", z, -1.9402061184577107))
cat("classification: AGD", ifelse(z < -2, "STUNTED", "not stunted"), "| WHO: not stunted\n")
