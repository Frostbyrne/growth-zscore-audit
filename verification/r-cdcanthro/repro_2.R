# cdcanthro 0.6.0 -- repro 2 (documented coverage limits, not bugs):
#  (a) weight-for-height (>= 731 d, 65-120 cm) is not computed: who_wflz is NA after 730 d;
#  (b) every metric is NA for 1827..1856 d (WHO tables and WHO software go to 1856 d =
#      60 completed months; igrowup SAS computes them);
#  (c) there is no oedema argument, so weight-based z-scores are returned for children with
#      bilateral pitting oedema (WHO software sets WAZ/WHZ/BAZ to NA).
# Upstream: https://github.com/cran/cdcanthro/blob/0.6.0/man/who_z.Rd#L71-L74 (documents a, b)
#           https://github.com/cran/cdcanthro/blob/0.6.0/R/who_z.R#L203-L205 and #L216-L217
# Expected (reference):
#   who1.py sex=1 age_days=1000 weight_kg=11 lenhei_cm=88   -> whz -1.5266905222893756
#   who1.py sex=1 age_days=1840 weight_kg=18 lenhei_cm=110  -> waz -0.16683123836706364, haz -0.045238761410187487, whz -0.32265518497705774
stopifnot(packageVersion("cdcanthro") == "0.6.0")
library(cdcanthro)
d <- data.frame(sex = 1, agedays = c(1000, 1840), wt = c(11, 18), lenhei = c(88, 110))
print(as.data.frame(who_z(d, agedays = agedays, wt = wt, lenhei = lenhei))[,
      c("agedays", "who_waz", "who_lhaz", "who_wflz")])
cat("WHO: 1000 d whz -1.53;  1840 d waz -0.17, haz -0.05, whz -0.32\n")
cat("'oedema' argument in who_z():", "oedema" %in% names(formals(who_z)), "\n")
