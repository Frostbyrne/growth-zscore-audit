# growthstandards 0.1.7 -- the WHO restricted application beyond +-3 SD is applied only to
# y_var "wtkg" and "bmi", not to MUAC ("muaccm"), triceps ("tsftmm") or subscapular ("ssftmm")
# skinfold-for-age, for which WHO prescribes it too (WHO MGRS 2007 Methods & Development
# (HC/AC/TSF/SSF) ch.7 pp.210-212; reproduced by WHO's published +-4 SD tables, see
# reference/VALIDATION.md section 2; anthro and igrowup apply it).
# Upstream: https://github.com/ki-tools/growthstandards/blob/d06a4898c286a3ab9111a5e3525c3b9d0e9ae8aa/R/standard_who.R#L295-L309
# WHO-correct values: reference/.venv/bin/python verification/tools/who1.py sex=1 age_days=365 muac_cm=11 tsf_mm=4 ssf_mm=3.5
#   acz -3.619000568562066   tsz -3.6440437305111975   ssz -3.8489879822988068
stopifnot(packageVersion("growthstandards") == "0.1.7",
          packageDescription("growthstandards")$RemoteSha == "d06a4898c286a3ab9111a5e3525c3b9d0e9ae8aa")
library(growthstandards)
cmp <- function(label, got, expected) cat(sprintf("%-32s library: %8.4f  WHO: %8.4f  diff %+.4f\n", label, got, expected, got - expected))
cmp("ACZ boy 365 d, MUAC 11.0 cm", who_muaccm2zscore(365, 11.0, sex = "Male"), -3.619000568562066)
cmp("TSZ boy 365 d, TSF 4.0 mm",   who_tsftmm2zscore(365, 4.0, sex = "Male"),  -3.6440437305111975)
cmp("SSZ boy 365 d, SSF 3.5 mm",   who_ssftmm2zscore(365, 3.5, sex = "Male"),  -3.8489879822988068)
cat("Weight uses the restriction (for contrast): WAZ boy 365 d 6 kg =", who_wtkg2zscore(365, 6, sex = "Male"), "(WHO -4.1365932124996624)\n")
