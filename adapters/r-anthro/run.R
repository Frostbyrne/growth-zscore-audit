# Adapter: anthro (WHO official R package), anthro_zscores()
source("/work/adapters/r-common/common.R")
suppressPackageStartupMessages(library(anthro))
a <- args_or_die(); d <- read_cases(a[1])

# Documented call: raw inputs, age in days (is_age_in_month = FALSE), measure
# "l"/"h"/NA, oedema "n"/"y". The library does its own rounding / adjustment.
z <- anthro_zscores(
  sex = d$sex, age = d$age_days, is_age_in_month = FALSE,
  weight = d$weight_kg, lenhei = d$lenhei_cm, measure = d$measure,
  headc = d$headc_cm, armc = d$muac_cm, triskin = d$tsf_mm, subskin = d$ssf_mm,
  oedema = d$oedema)

write_results(data.frame(id = d$id, waz = z$zwei, haz = z$zlen, whz = z$zwfl,
                         baz = z$zbmi, hcz = z$zhc, acz = z$zac, tsz = z$zts,
                         ssz = z$zss), a[2])
