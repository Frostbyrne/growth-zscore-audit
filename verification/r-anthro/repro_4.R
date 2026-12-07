# r-anthro repro 4 (AMBIGUITIES A4): "measure <= 0 -> NA" is applied only to the age-based
# indicators; weight-for-length and BMI-for-age accept weight 0 / length <= 0.
# anthro 1.1.0  https://github.com/cran/anthro/blob/1.1.0/R/z-score-helper.R#L157-L158 (age-based only)
#               https://github.com/cran/anthro/blob/1.1.0/R/z-score-weight-for-lenhei.R#L133-L142 (no > 0 test)
#               https://github.com/cran/anthro/blob/1.1.0/R/z-score.R#L254 (cbmi from raw clenhei)
# WHO / reference: a measurement <= 0 is invalid -> NA (anthro's own comment at z-score-helper.R L157).
stopifnot(packageVersion("anthro") == "1.1.0")
suppressPackageStartupMessages(library(anthro))
z <- anthro_zscores(sex = c(1, 1, 1), age = c(400, 400, 400), weight = c(0, 10, 10),
                    lenhei = c(75, 0, -75), measure = "l")
print(data.frame(weight = c(0, 10, 10), lenhei = c(75, 0, -75), zwei = z$zwei, zlen = z$zlen,
                 zwfl = z$zwfl, zbmi = z$zbmi))
cat("expected (WHO/reference): zwei NA for weight 0; zwfl NA and zbmi NA in all three rows\n")
