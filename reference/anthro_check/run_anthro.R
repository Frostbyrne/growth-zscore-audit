# Run the WHO anthro R package (pinned 1.1.0 from CRAN) on a SPEC cases CSV.
# Writes <outprefix>_rounded.csv (public API, z rounded to 2 dp by anthro itself) and
# <outprefix>_unrounded.csv (same code with the two `round(zscore, digits = 2L)` calls removed
# via assignInNamespace, so the arithmetic can be compared to ~1e-12).
# Usage (from repo root):
#   docker run --rm --user $(id -u):$(id -g) -v $PWD:/work rocker/r-ver:4.4.2 Rscript /work/reference/anthro_check/run_anthro.R cases/sample.csv results/anthro-check
args <- commandArgs(TRUE)
lib <- "/work/reference/sources/Rlib"
dir.create(lib, showWarnings = FALSE, recursive = TRUE)
.libPaths(c(lib, .libPaths()))
if (!requireNamespace("survey", quietly = TRUE)) install.packages("survey", lib = lib)
if (!requireNamespace("anthro", quietly = TRUE) || as.character(packageVersion("anthro")) != "1.1.0") {
  tgz <- file.path(tempdir(), "anthro_1.1.0.tar.gz")
  ok <- try(download.file("https://cran.r-project.org/src/contrib/anthro_1.1.0.tar.gz", tgz, quiet = TRUE), silent = TRUE)
  if (inherits(ok, "try-error")) download.file("https://cran.r-project.org/src/contrib/Archive/anthro/anthro_1.1.0.tar.gz", tgz, quiet = TRUE)
  install.packages(tgz, repos = NULL, type = "source", lib = lib)
}
library(anthro)
stopifnot(as.character(packageVersion("anthro")) == "1.1.0")
setwd("/work")
d <- read.csv(args[1], colClasses = "character", na.strings = "")
num <- function(x) suppressWarnings(as.numeric(x))
chr <- function(x) { x <- tolower(trimws(x)); x[is.na(x) | x == ""] <- NA_character_; x }
run <- function() {
  anthro_zscores(
    sex = num(d$sex), age = num(d$age_days), is_age_in_month = FALSE,
    weight = num(d$weight_kg), lenhei = num(d$lenhei_cm), measure = chr(d$measure),
    headc = num(d$headc_cm), armc = num(d$muac_cm), triskin = num(d$tsf_mm), subskin = num(d$ssf_mm),
    oedema = ifelse(is.na(chr(d$oedema)), "n", chr(d$oedema)))
}
emit <- function(z, path) {
  f <- function(v) ifelse(is.na(v), "", sprintf("%.17g", v))
  out <- data.frame(id = d$id, waz = f(z$zwei), haz = f(z$zlen), whz = f(z$zwfl), baz = f(z$zbmi),
                    hcz = f(z$zhc), acz = f(z$zac), tsz = f(z$zts), ssz = f(z$zss))
  write.csv(out, path, row.names = FALSE, quote = FALSE)
}
dir.create(dirname(args[2]), showWarnings = FALSE, recursive = TRUE)
emit(run(), paste0(args[2], "_rounded.csv"))
ns <- asNamespace("anthro")
unround <- function(name) {
  f <- get(name, envir = ns)
  src <- deparse(f)
  n0 <- length(grep("round(zscore, digits = 2L)", src, fixed = TRUE))
  src <- gsub("round(zscore, digits = 2L)", "zscore", src, fixed = TRUE)
  g <- eval(parse(text = src), envir = ns)
  environment(g) <- ns
  assignInNamespace(name, g, ns = "anthro")
  n0
}
n <- unround("apply_zscore_and_growthstandards") + unround("anthro_zscore_weight_for_lenhei")
stopifnot(n == 2)
emit(run(), paste0(args[2], "_unrounded.csv"))
cat("anthro", as.character(packageVersion("anthro")), "survey", as.character(packageVersion("survey")),
    "R", R.version.string, "rows", nrow(d), "\n")
