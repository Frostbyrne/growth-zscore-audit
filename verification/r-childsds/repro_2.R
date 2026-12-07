# childsds 0.9.11 -- who.ref is stored as gamlss BCCG parameters and sds() returns
# qnorm(pBCCG(y)). That is the plain LMS z-score (plus a negligible BCCG truncation term);
# the WHO "restricted application of the LMS method" beyond +-3 SD, which WHO prescribes for
# weight-for-age, weight-for-length/height, BMI-for-age, MUAC-, triceps- and subscapular-for-age,
# is not applied. Beyond |z| ~ 8.3 pBCCG returns exactly 0 or 1 and sds() returns -Inf/Inf.
#
# Upstream source: https://github.com/cran/childsds/blob/0.9.11/R/sdsvals.r#L68-L74
# WHO rule: WHO MGRS (2006) Methods & Development ch.7 pp.302-303; WHO MGRS (2007) ch.7 pp.210-212.
# Expected values (reference/.venv/bin/python verification/tools/who1.py ...):
#   sex=1 age_days=731 weight_kg=8.0 lenhei_cm=85.0 measure=h -> whz -4.6843666717609482, waz -3.6091694680561217
#   sex=2 age_days=1766 ssf_mm=45.5                               -> ssz 6.9525250767593056 (restricted), plain LMS 4.02
#   sex=1 age_days=1826 weight_kg=77.4                            -> waz 16.394261707554149 (finite; far beyond the WHO flag limit +5, so only a data-quality case)
stopifnot(packageVersion("childsds") == "0.9.11")
library(childsds); data(who.ref, package = "childsds")
s <- function(v, x, sex, item) sds(value = v, age = x, sex = sex, male = 1, female = 2,
                                   item = item, ref = who.ref, type = "SDS")
cat(sprintf("WFH boy 2 y, 85.0 cm, 8.0 kg : childsds %.4f  WHO %.4f\n", s(8.0, 85.0, 1, "wfl"), -4.6843666717609482))
cat(sprintf("WFA boy 731 d, 8.0 kg        : childsds %.4f  WHO %.4f\n", s(8.0, 731/365.25, 1, "weight"), -3.6091694680561217))
cat(sprintf("SSFA girl 1766 d, 45.5 mm    : childsds %.4f  WHO %.4f\n", s(45.5, 1766/365.25, 2, "sfsubscap"), 6.9525250767593056))
cat(sprintf("WFA boy 1826 d, 77.4 kg      : childsds %s  WHO 16.39\n", format(s(77.4, 1826/365.25, 1, "weight"))))
