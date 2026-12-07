# zscorer 0.3.1 -- repro 3 (bug): standing height just under 65 cm is moved to the
# weight-for-HEIGHT table after the +0.7 cm length conversion, i.e. the conversion is applied
# twice. getWGSR() uses consecutive if() blocks: the first adds 0.7 cm and sets index "wfl";
# the next one re-tests the *modified* value (>= 65) and switches index to "wfh".
#
# Upstream source:
#   https://github.com/cran/zscorer/blob/0.3.1/R/addWGSR.R#L323-L329
#     if(standing == 1 & (index == "wfl" | index == "wfh") & secondPart < 65)  { index = "wfl"; secondPart <- secondPart + 0.7 }
#     if(standing == 1 & (index == "wfl" | index == "wfh") & secondPart >= 65) { index = "wfh" }
#   (unchanged on GitHub main c9ae0c9 and branch v0.3.1.9000 5b62571, R/addWGSR.R#L189-L194)
# WHO: height 64.4 cm measured standing at < 24 mo -> length 65.1 cm, weight-for-LENGTH table
#   (Anthro manual s3.2.3 pp.8-9 and table p.12). The WHO tables satisfy WFH(x) == WFL(x + 0.7),
#   so WFH at 65.1 cm equals WFL at 65.8 cm: a 1.4 cm shift instead of 0.7 cm.
# Expected (reference): who1.py sex=2 age_days=447 weight_kg=6.00 lenhei_cm=64.4 measure=h
#   whz -1.9138036053062123 (-1.91; not wasted). Input = cases.csv id 15086.
stopifnot(packageVersion("zscorer") == "0.3.1")
library(zscorer)
z_stand <- getWGSR(sex = 2, firstPart = 6.00, secondPart = 64.4, index = "wfl", standing = 1)
z_lying <- getWGSR(sex = 2, firstPart = 6.00, secondPart = 65.1, index = "wfl", standing = 2)
cat(sprintf("64.4 cm standing (standing = 1): zscorer %.4f\n", z_stand))
cat(sprintf("65.1 cm lying    (standing = 2): zscorer %.4f   <- what 64.4 standing should give\n", z_lying))
cat(sprintf("WHO reference:                           %.4f (-1.91)\n", -1.9138036053062123))
