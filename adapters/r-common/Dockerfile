# Derived image for the R adapters of the growth-audit harness.
# Build: docker build -t growth-audit-r:latest adapters/r-common
# CRAN packages are pinned through a fixed Posit Package Manager snapshot (2026-12-01)
# and each version is asserted below; GitHub packages are pinned by commit SHA.
FROM rocker/r-ver:4.4.2

ENV P3M_SNAPSHOT=https://p3m.dev/cran/__linux__/noble/2026-12-01
RUN echo "options(repos = c(CRAN = '${P3M_SNAPSHOT}'))" >> /usr/local/lib/R/etc/Rprofile.site

RUN Rscript -e "install.packages(c('remotes','anthro','zscorer','childsds','cdcanthro','pedbp','AGD','anthroplus'), Ncpus = 4)"

# GitHub packages pinned by commit
RUN Rscript -e "remotes::install_github('ki-tools/growthstandards@d06a4898c286a3ab9111a5e3525c3b9d0e9ae8aa', upgrade = 'never', dependencies = TRUE)" \
 && Rscript -e "remotes::install_github('ropensci/gigs@fb58fe6596d4b289d5362c5efe00f882984d3186', upgrade = 'never', dependencies = NA)" \
 && Rscript -e "remotes::install_github('adblackwell/localgrowth@81ce799bdc6da90d48e5ad8afd6ad0f3b19494d2', upgrade = 'never', dependencies = NA)"

# Fail the build if any pinned version drifted
RUN Rscript -e "want <- c(anthro='1.1.0', zscorer='0.3.1', childsds='0.9.11', cdcanthro='0.6.0', pedbp='2.1.0', AGD='0.45.0'); \
  got <- sapply(names(want), function(p) as.character(packageVersion(p))); print(got); stopifnot(all(got == want)); \
  for (p in c('growthstandards','gigs','localgrowth')) { d <- packageDescription(p); cat(p, d\$Version, d\$RemoteSha, '\n'); stopifnot(nzchar(d\$RemoteSha)) }"
