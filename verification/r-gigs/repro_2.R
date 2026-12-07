# gigs 0.5.2.9000 -- LOW-severity behaviours (documented or edge cases).
#  (a) non-integer ages away from 730/731: LMS interpolated between days (documented in the
#      internal note of retrieve_coefficients(), R/coefficients.R L16-L22). |dz| <= 0.05 vs WHO
#      day rounding; a WHO-ambiguity (the WHO report is silent, WHO software rounds).
#  (b) a weight / length / HC / MUAC of exactly 0 returns a finite z-score instead of NA.
#  (c) no oedema argument in value2zscore()/gigs_waz()/gigs_wlz(); the caller must drop
#      weight-based z-scores for children with bilateral pitting oedema (WHO Anthro manual 3.2.2).
# Upstream: https://github.com/ropensci/gigs/blob/fb58fe6596d4b289d5362c5efe00f882984d3186/R/coefficients.R#L16-L55
# WHO-correct values (verification/tools/who1.py): sex=1 age_days=365.25 weight_kg=8 -> waz -1.7023096532934277 ; weight 0 -> NA
stopifnot(packageVersion("gigs") == "0.5.2.9000",
          packageDescription("gigs")$RemoteSha == "fb58fe6596d4b289d5362c5efe00f882984d3186")
library(gigs)
cat("(a) WAZ boy 365.25 d 8 kg:", value2zscore(8, 365.25, sex = "M", family = "who_gs", acronym = "wfa"), " WHO: -1.7023096532934277\n")
cat("(b) WAZ boy 400 d 0 kg:", value2zscore(0, 400, sex = "M", family = "who_gs", acronym = "wfa"), " WHO: NA\n")
cat("(b) LHAZ boy 400 d 0 cm:", value2zscore(0, 400, sex = "M", family = "who_gs", acronym = "lhfa"), " WHO: NA\n")
cat("(c) formals of gigs_wlz():", paste(names(formals(gigs_wlz)), collapse = ", "), "\n")
