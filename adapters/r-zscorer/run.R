# Adapter: zscorer (nutriverse), addWGSR()
source("/work/adapters/r-common/common.R")
suppressPackageStartupMessages(library(zscorer))
a <- args_or_die(); d <- read_cases(a[1]); n <- nrow(d)

# zscorer's documented "standing" coding: 1 = standing, 2 = supine, 3 = unknown.
df <- data.frame(id = d$id, sex = d$sex, age = d$age_days, weight = d$weight_kg,
                 lenhei = d$lenhei_cm, headc = d$headc_cm, muac = d$muac_cm,
                 tsf = d$tsf_mm, ssf = d$ssf_mm,
                 standing = ifelse(is.na(d$measure), 3, ifelse(d$measure == "h", 1, 2)))

# addWGSR loops rows; one bad row (e.g. NaN z) raises an error for the whole
# call, so fall back to per-row calls to isolate crashing rows.
run_index <- function(index, first, second, third = NA, rows = rep(TRUE, n)) {
  z <- rep(NA_real_, n)
  if (!any(rows)) return(z)
  out <- tryCatch({ r <- NULL; capture <- utils::capture.output(
      r <- addWGSR(data = df[rows, ], sex = "sex", firstPart = first,
                   secondPart = second, thirdPart = third, index = index,
                   standing = "standing", output = "z")); r$z },  # default digits = 2
    error = function(e) {
      message(sprintf("[%s] addWGSR error on full data (%s); retrying row by row",
                      index, conditionMessage(e)))
      sapply(which(rows), function(i) tryCatch({
        capture <- utils::capture.output(
          r <- addWGSR(data = df[i, ], sex = "sex", firstPart = first,
                       secondPart = second, thirdPart = third, index = index,
                       standing = "standing", output = "z")); r$z },
        error = function(e2) {
          message(sprintf("[%s] id=%s ERROR: %s", index, df$id[i], conditionMessage(e2)))
          NA_real_ }))
    })
  z[rows] <- out
  z
}

len_tab <- use_length_table(d$age_days, d$measure, d$lenhei_cm)
whz <- rep(NA_real_, n)
whz[which(len_tab)]  <- run_index("wfl", "weight", "lenhei", rows = len_tab %in% TRUE)[which(len_tab)]
whz[which(!len_tab)] <- run_index("wfh", "weight", "lenhei", rows = len_tab %in% FALSE)[which(!len_tab)]

res <- data.frame(
  id  = d$id,
  waz = run_index("wfa", "weight", "age"),
  haz = run_index("hfa", "lenhei", "age"),
  whz = whz,
  baz = run_index("bfa", "weight", "lenhei", third = "age"),
  hcz = run_index("hca", "headc", "age"),
  acz = run_index("mfa", "muac", "age"),
  tsz = run_index("tsa", "tsf", "age"),
  ssz = run_index("ssa", "ssf", "age"))
write_results(res, a[2])
