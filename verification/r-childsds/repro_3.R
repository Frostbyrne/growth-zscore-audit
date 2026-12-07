# childsds 0.9.11 -- documentation: who.ref items "wfl" and "wfl2" are both titled
# "Weight for length (65-120 cm)", but "wfl" is the WHO weight-for-HEIGHT table (65-120 cm)
# and "wfl2" is the weight-for-LENGTH table (45-110 cm). A user choosing by the printed title
# cannot tell which table applies to a child under 2 years.
# Upstream: data/who.ref.rda (RefGroup titles), https://github.com/cran/childsds/tree/0.9.11/data
stopifnot(packageVersion("childsds") == "0.9.11")
library(childsds); data(who.ref, package = "childsds")
for (it in c("wfl", "wfl2")) {
  cat(it, ": printed as\n"); print(who.ref@refs[[it]])
  cat("   x range of the male table:", range(who.ref@refs[[it]]@params$male$age), "\n\n")
}
