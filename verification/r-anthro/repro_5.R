# r-anthro repro 5 (AMBIGUITIES A5): one out-of-vocabulary value aborts the whole call;
# no z-scores are returned for any child in the batch.
# anthro 1.1.0  https://github.com/cran/anthro/blob/1.1.0/R/z-score.R#L173-L200 (assertions)
#               https://github.com/cran/anthro/blob/1.1.0/R/assertions.R#L88-L100
#               https://github.com/cran/anthro/blob/1.1.0/R/utils.R#L32-L33 (round_up: negative age -> stop)
stopifnot(packageVersion("anthro") == "1.1.0")
suppressPackageStartupMessages(library(anthro))
try1 <- function(label, ...) {
  r <- tryCatch(anthro_zscores(...)$zwei, error = function(e) paste("ERROR:", conditionMessage(e)))
  cat(sprintf("%-28s -> %s\n", label, paste(r, collapse = " ")))
}
try1("3 valid children", sex = c(1, 2, 1), age = c(300, 400, 500), weight = c(8, 9, 10))
try1("one sex = 3", sex = c(1, 3, 1), age = c(300, 400, 500), weight = c(8, 9, 10))
try1("one oedema = 'x'", sex = c(1, 2, 1), age = c(300, 400, 500), weight = c(8, 9, 10), oedema = c("n", "x", "n"))
try1("one measure = 's'", sex = c(1, 2, 1), age = c(300, 400, 500), weight = c(8, 9, 10), measure = c("l", "s", "l"))
try1("one negative age", sex = c(1, 2, 1), age = c(300, -1, 500), weight = c(8, 9, 10))
