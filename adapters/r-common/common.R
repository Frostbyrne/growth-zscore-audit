# Shared I/O helpers for the R adapters (sourced from /work/adapters/r-common/common.R).
# Only reads the SPEC cases schema and writes the SPEC results schema; all
# library-specific logic lives in each adapter's run.R.

OUT_COLS <- c("id", "waz", "haz", "whz", "baz", "hcz", "acz", "tsz", "ssz")

read_cases <- function(path) {
  d <- utils::read.csv(path, colClasses = "character", na.strings = c("", "NA"),
                       strip.white = TRUE)
  num <- c("id", "sex", "age_days", "weight_kg", "lenhei_cm", "headc_cm",
           "muac_cm", "tsf_mm", "ssf_mm")
  for (v in num) d[[v]] <- suppressWarnings(as.numeric(d[[v]]))
  d$measure <- tolower(d$measure)
  d$measure[!(d$measure %in% c("l", "h"))] <- NA_character_
  d$oedema <- tolower(d$oedema)
  d$oedema[is.na(d$oedema)] <- "n"
  # Rows with missing/invalid sex make several libraries abort the WHOLE batch.
  # Score them as NA (every WHO indicator is sex-specific) and drop them here;
  # write_results() re-inserts them as blank rows.
  bad <- !(d$sex %in% c(1, 2))
  assign(".DROPPED_IDS", d$id[bad], envir = globalenv())
  d[!bad, , drop = FALSE]
}

# Full-precision formatting: 15 significant digits, blank for NA/NaN/Inf.
fmt15 <- function(x) {
  x <- suppressWarnings(as.numeric(x))
  out <- sprintf("%.15g", x)
  out[!is.finite(x)] <- ""
  out
}

write_results <- function(res, path) {
  for (v in OUT_COLS) if (is.null(res[[v]])) res[[v]] <- NA_real_
  res <- as.data.frame(res)[OUT_COLS]
  if (exists(".DROPPED_IDS", envir = globalenv()) && length(.DROPPED_IDS)) {
    pad <- as.data.frame(setNames(rep(list(NA_real_), length(OUT_COLS)), OUT_COLS))[rep(1, length(.DROPPED_IDS)), ]
    pad$id <- .DROPPED_IDS
    res <- rbind(res, pad)
    res <- res[order(res$id), ]
  }
  out <- data.frame(id = sprintf("%d", as.integer(res$id)), stringsAsFactors = FALSE)
  for (v in OUT_COLS[-1]) out[[v]] <- fmt15(res[[v]])
  dir.create(dirname(path), showWarnings = FALSE, recursive = TRUE)
  utils::write.csv(out, path, row.names = FALSE, quote = FALSE, na = "")
  message(sprintf("wrote %d rows to %s", nrow(out), path))
}

# WHO length/height convention for libraries that have NO measure parameter:
# <731 days (rounded) the standard is recumbent length, >=731 days standing height.
# A standing height before 731 d gets +0.7 cm, a recumbent length from 731 d
# gets -0.7 cm. Blank measure or blank age -> value passed through unchanged.
# The 731-day test uses the age rounded to a whole day, halves up (WHO Anthro manual 3.2.1:
# 730.5 d "will derive 731 days"; reference/RULES.md R2/R5). Testing the raw decimal age
# (an earlier version of this file did) sends 730.5 d -- exactly 24.0 months, 722 survey
# rows -- to the length side, which is the adapter's error, not the library's.
who_day <- function(age_days) floor(age_days + 0.5)

who_adjust_lenhei <- function(lenhei, age_days, measure) {
  age_days <- who_day(age_days)
  adj <- lenhei
  i <- !is.na(age_days) & !is.na(measure) & age_days < 731 & measure == "h"
  adj[i] <- adj[i] + 0.7
  i <- !is.na(age_days) & !is.na(measure) & age_days >= 731 & measure == "l"
  adj[i] <- adj[i] - 0.7
  adj
}

# Table choice for weight-for-length vs weight-for-height when the library
# makes the caller pick: by age (<731 d -> length table); if age is missing,
# by measure; if both missing, by lenhei < 87 cm (the WHO Anthro convention).
use_length_table <- function(age_days, measure, lenhei) {
  age_days <- who_day(age_days)
  ifelse(!is.na(age_days), age_days < 731,
         ifelse(!is.na(measure), measure == "l", lenhei < 87))
}

# Run expr; on error print it and return NA vector of length n.
safely <- function(expr, n, label) {
  tryCatch(expr, error = function(e) {
    message(sprintf("[%s] ERROR: %s", label, conditionMessage(e)))
    rep(NA_real_, n)
  })
}

args_or_die <- function() {
  a <- commandArgs(trailingOnly = TRUE)
  if (length(a) != 2) stop("usage: run.R <cases.csv> <out.csv>")
  a
}
