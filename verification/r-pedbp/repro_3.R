# pedbp 2.1.0 -- no WHO "restricted application" of the LMS method beyond +-3 SD for the
# weight-based indicators (WHO 2006 Methods & Development report, ch.7 pp.302-303).
# The vignette documents the plain LMS formula, so this is a documented design choice; it
# changes z-scores for |z| > 3 by a lot but cannot move a child across -3/-2/+2/+3.
# Upstream: z = ((q/m)^l - 1)/(l s), returned as is:
#   https://github.com/cran/pedbp/blob/2.1.0/src/growth_standards.cpp#L222-L230
# WHO-correct values:
#   reference/.venv/bin/python verification/tools/who1.py sex=1 age_days=365 weight_kg=6          -> waz -4.1365932124996624
#   reference/.venv/bin/python verification/tools/who1.py sex=1 age_days=365 lenhei_cm=70 weight_kg=5.5 -> whz -5.1639628113997751
stopifnot(packageVersion("pedbp") == "2.1.0")
library(pedbp)
cmp <- function(label, got, expected) cat(sprintf("%-36s library: %9.4f  WHO: %9.4f  diff %+.4f\n", label, got, expected, got - expected))
cmp("WAZ boy 365 d, 6 kg",         z_weight_for_age(6, male = 1, age = 365 / 30.4375, source = "WHO"), -4.1365932124996624)
cmp("WLZ boy 70 cm, 5.5 kg",       z_weight_for_length(5.5, male = 1, length = 70, source = "WHO"),    -5.1639628113997751)
