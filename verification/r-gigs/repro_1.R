# gigs 0.5.2.9000 (rOpenSci, commit fb58fe65) -- fractional ages between 730 and 731 days.
#  (1) value2zscore()/gigs_lhaz(): L, M, S are linearly interpolated in age with approx()
#      (R/coefficients.R L50-L53), including between day 730 (LENGTH reference) and day 731
#      (HEIGHT reference), so at 730.5 d the median is halfway between the length and the
#      height median -- a value that belongs to neither measurement position.
#  (2) gigs_wlz()/classify_wasting(): weight-for-length if age_days < 731, else weight-for-height,
#      on the unrounded age (R/gigs_zscoring.R L245-L246), so 730.5 d -> WFL.
# WHO rounds age to the nearest whole day, halves up, before any lookup: "when age is imported as
# exactly 24 months [730.5 d], the software will derive 731 days" (WHO Anthro manual 3.2.1 p.8;
# igrowup SAS round(); anthro round_up) -> height reference and WFH. Ages of 730.5 d arise from
# every age recorded as 24.0 months (722 of 22,756 children in our survey file).
# Upstream: https://github.com/ropensci/gigs/blob/fb58fe6596d4b289d5362c5efe00f882984d3186/R/coefficients.R#L42-L55
#           https://github.com/ropensci/gigs/blob/fb58fe6596d4b289d5362c5efe00f882984d3186/R/gigs_zscoring.R#L245-L246
# WHO-correct values (reference/.venv/bin/python verification/tools/who1.py ...):
#   sex=1 age_days=730.5 lenhei_cm=81.3              -> haz -1.9074892893182454
#   sex=1 age_days=730.5 weight_kg=9.9 lenhei_cm=85  -> whz -2.0770811044109157 (WFH table)
stopifnot(packageVersion("gigs") == "0.5.2.9000",
          packageDescription("gigs")$RemoteSha == "fb58fe6596d4b289d5362c5efe00f882984d3186")
library(gigs)
cmp <- function(label, got, expected) cat(sprintf("%-50s library: %8.4f  WHO: %8.4f  diff %+.4f\n", label, got, expected, got - expected))
cmp("value2zscore lhfa, boy 730.5 d, 81.3 cm", value2zscore(81.3, 730.5, sex = "M", family = "who_gs", acronym = "lhfa"), -1.9074892893182454)
cat("   for reference: day 730 (length) =", value2zscore(81.3, 730, sex = "M", family = "who_gs", acronym = "lhfa"),
    " day 731 (height) =", value2zscore(81.3, 731, sex = "M", family = "who_gs", acronym = "lhfa"), "\n")
cat("stunted (HAZ < -2) at 24.0 months?  value2zscore:",
    value2zscore(81.3, 730.5, sex = "M", family = "who_gs", acronym = "lhfa") < -2, "  WHO: FALSE\n")
cmp("gigs_wlz, boy 730.5 d, 9.9 kg, 85 cm (term birth)",
    gigs_wlz(weight_kg = 9.9, lenht_cm = 85, age_days = 730.5, gest_days = 280, sex = "M"), -2.0770811044109157)
cat("   for reference: WFH at 85 cm =", value2zscore(9.9, 85, sex = "M", family = "who_gs", acronym = "wfh"),
    " WFL at 85 cm =", value2zscore(9.9, 85, sex = "M", family = "who_gs", acronym = "wfl"), "\n")
cat("moderately wasted (WHZ < -2) at 24.0 months?  gigs_wlz:",
    gigs_wlz(9.9, 85, 730.5, 280, "M") < -2, "  WHO: TRUE\n")
