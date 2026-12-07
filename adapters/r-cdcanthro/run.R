# Adapter: cdcanthro, who_z()  (the package's WHO Child Growth Standards function)
source("/work/adapters/r-common/common.R")
suppressPackageStartupMessages(library(cdcanthro))
a <- args_or_die(); d <- read_cases(a[1]); n <- nrow(d)

# who_z expects lenhei = recumbent length <=730 d, standing height >730 d and has
# no measure parameter -> WHO +/-0.7 cm pre-adjustment (none when measure blank).
# Age is passed as given; who_z itself rounds non-integer agedays (with a warning).
df <- data.frame(id = d$id, sex = d$sex, agedays = d$age_days, wt = d$weight_kg,
                 lenhei = who_adjust_lenhei(d$lenhei_cm, d$age_days, d$measure),
                 headc = d$headc_cm)
o <- withCallingHandlers(
  who_z(df, agedays = agedays, wt = wt, lenhei = lenhei, headc = headc),
  warning = function(w) { message("[who_z] warning: ", conditionMessage(w))
                          invokeRestart("muffleWarning") })
o <- as.data.frame(o)
stopifnot(identical(as.numeric(o$id), as.numeric(d$id)))  # row order preserved
g <- function(v) if (v %in% names(o)) o[[v]] else rep(NA_real_, n)
write_results(data.frame(id = d$id, waz = g("who_waz"), haz = g("who_lhaz"),
                         whz = g("who_wflz"), baz = g("who_bmiz"),
                         hcz = g("who_headcz")), a[2])
