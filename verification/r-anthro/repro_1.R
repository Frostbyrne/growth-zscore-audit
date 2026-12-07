# r-anthro repro 1 (AMBIGUITIES A1): no z-scores at age >= 60.0 months (1826.25 d),
# although the WHO tables run to day 1856 and WHO's own igrowup SAS macro scores these children.
# anthro 1.1.0 (CRAN; = GitHub WorldHealthOrganization/anthro@b776d8a)
#   https://github.com/cran/anthro/blob/1.1.0/R/z-score-helper.R#L171-L173      valid_age <- age_in_months < 60
#   https://github.com/cran/anthro/blob/1.1.0/R/z-score-weight-for-lenhei.R#L141-L142
#   https://github.com/cran/anthro/blob/1.1.0/R/z-score.R#L130                  documented: "age in months < 60"
#   https://github.com/cran/anthro/blob/1.1.0/NEWS.md#L81-L82                  changed from <= 60 in 0.9.3 (2020)
# Input = child id 44 of WHO's igrowup SAS sample survey (girl, 60.2 months = 1832.34 d, 19.0 kg,
# 109.0 cm standing, MUAC 16.5 cm, TSF 8.6 mm, SSF 8.2 mm). WHO's own macro output
# (survey_z_st.csv shipped with igrowup): WAZ 0.27, HAZ -0.11, WHZ 0.44, BAZ 0.46, ACZ -0.23, TSZ -0.10, SSZ 1.12.
# Reference: reference/.venv/bin/python verification/tools/who1.py sex=2 age_days=1832.3375 \
#   weight_kg=19.0 lenhei_cm=109.0 measure=h muac_cm=16.5 tsf_mm=8.6 ssf_mm=8.2  -> identical at 2 dp.
stopifnot(packageVersion("anthro") == "1.1.0")
suppressPackageStartupMessages(library(anthro))
z <- anthro_zscores(sex = 2, age = 60.2, is_age_in_month = TRUE, weight = 19.0, lenhei = 109.0,
                    measure = "h", armc = 16.5, triskin = 8.6, subskin = 8.2)
who <- c(zwei = 0.27, zlen = -0.11, zwfl = 0.44, zbmi = 0.46, zac = -0.23, zts = -0.10, zss = 1.12)
cat("60.2 months (igrowup sample id 44)\n")
print(rbind(anthro = unlist(z[names(who)]), WHO_igrowup_and_reference = who))
# exactly 60.0 months (= 1826.25 d), the most common recorded age at the boundary
z60 <- anthro_zscores(sex = 2, age = 60, is_age_in_month = TRUE, weight = 19.0, lenhei = 109.0, measure = "h", armc = 16.5)
cat("\nexactly 60.0 months: anthro zwei/zlen/zbmi/zac =",
    unlist(z60[c("zwei", "zlen", "zbmi", "zac")]), "| WHO 0.28 -0.09 0.46 -0.23\n")
z59 <- anthro_zscores(sex = 2, age = 1826, weight = 19.0, lenhei = 109.0, measure = "h", armc = 16.5)
cat("1826 days (59.99 mo):  anthro zwei/zlen/zbmi/zac =", unlist(z59[c("zwei", "zlen", "zbmi", "zac")]), "\n")
