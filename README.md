# Growth Z-Score Audit

**Half of open-source child-malnutrition calculators misclassify real children.**

We differentially tested **30 open-source implementations** of the WHO Child Growth Standards z-scores against an independent reference. These z-scores decide who counts as wasted, stunted or severely malnourished, and so who is admitted to therapeutic feeding. The implementations include the engines inside **DHIS2**, **OpenMRS**, **OpenSRP** and the **Community Health Toolkit**, plus every R, Python, JavaScript and .NET library we could run.

📊 **Interactive report:** https://frostbyrne.github.io/growth-zscore-audit/

## Headline results

On **22,756 real children** from nutrition surveys (bundled with the `nipnTK` R package), we counted children whose clinical category matches *none* of the defensible readings of the WHO method: exact, rounded to 2 dp, WHO-`anthro`-compatible, and half-day ages rounded either way. A child also has to be more than 0.01 z from every such reading to count.

| Implementation | Deployed in | What happens on the survey (WHO: GAM 8.38%, stunting 37.66%) |
|---|---|---|
| **OpenSRP** growth-monitoring | Android child registers (e.g. Zambia ZEIR) | **GAM 2.38%**: weight-for-height silently returns 0.0 for most heights (a Float→String SQL key bug); 357 of 502 severely wasted children shown as 0.0 |
| **pygrowup2 / jsgrowup2** | SPOON Foundation tools | **Stunting 35.4% / 35.2%**: `recumbent=False` default adds 0.7 cm to every under-2 (494 children) |
| **Community Health Toolkit** `z-score()` | CHW deployments | 158 GAM / 29 SAM: the converter-built "weight-for-height" chart is WHO's weight-for-*length* table, used at every age |
| **OpenMRS O3** form engine | KenyaEMR, UgandaEMR+, Ethiopia EMR, PIH, MSF | 148 GAM / 26 SAM; returns floor(z) SD bands documented as z-scores (overweight 0.51% vs 1.47%) |
| **DHIS2** Capture web JS engine | Still used on every DHIS2 2.41 server, incl. 2.41.11 | 148 underweight / 111 GAM; the server runs the fixed engine, so client and server disagree |
| **DHIS2** rule engine (current, LMS) | DHIS2 ≥ Oct 2026 | 51 GAM / 11 SAM: WFL vs WFH chosen by 87 cm height rather than age; monthly age rows |
| **zscorer** (R) | Nutrition-survey analysts | 51 GAM / 11 SAM: the default "unknown position" uses the 87 cm rule even when age is known |
| pygrowup, jsgrowup, ebaumer zscores, localgrowth, growthstandards, pedbp | various | 6–71 children per indicator |

Only **WHO's `anthro`**, **`cdcanthro`** and **`ig-anthro`** agree with WHO everywhere, apart from points where WHO's own tools disagree with each other. Eleven more are wrong only on synthetic edge cases.

**A bug pattern shared across unrelated code:** children recorded at exactly **24.0 months** (730.5 days, 3.2% of the survey) are mishandled by about 15 implementations from independent codebases, through four different mechanisms: interpolating across WHO's length→height table switch, banker's rounding, unrounded comparisons, and off-by-one boundaries.

**77 verified findings, 55 not previously reported.** Every finding has a minimal standalone repro calling the library directly, a pinned version, a link to the upstream source line, a fairness check against the library's own documentation, and a prior-report search. See [`verification/<impl>/FINDINGS.md`](verification/).

## How it works

```
reference/   independent WHO 2006 implementation (mpmath, 50 digits) + RULES.md (every rule cited)
             validated: all 250,704 cells of WHO's −4..+4 SD tables; WHO igrowup SAS example output
             (3,318 z-scores, exact); WHO anthro R package to 1e-11 in --anthro-compat mode
             AMBIGUITIES.md: where WHO's own sources disagree (never counted against libraries)
cases/       26,122 synthetic cases (grid, ±3 SD region, cutoff-straddling, 730/731-day switch,
             range edges, oedema, missing data) + survey.csv (22,756 real children)
adapters/    one pinned adapter per implementation; calls each library the way its docs tell users to
results/     z-scores from every implementation      analysis/   comparison + prevalence
verification/ per-implementation findings, repros, issue drafts, DHIS2 deployment matrix
docs/        the GitHub Pages report
```

### Reproduce

```bash
python3 -m venv reference/.venv && reference/.venv/bin/pip install mpmath
reference/.venv/bin/python reference/who2006.py cases/cases.csv reference/out/cases_who.csv
bash adapters/r-anthro/run.sh cases/cases.csv results/r-anthro.csv   # R adapters build a pinned Docker image
bash adapters/py-pygrowup2/run.sh cases/survey.csv results-survey/py-pygrowup2.csv
analysis/run_all.sh                                                   # comparisons + site
```

## Limitations

- We test the z-score math, not whole deployments. A deployment may pre-round inputs, choose tables in its own UI, or never surface an affected indicator. Deployment context is described per implementation; configurations were not audited.
- Survey impact comes from one collection of SMART-style surveys. The magnitude elsewhere depends on how many children sit near cutoffs and how age, height and position are recorded.
- Some deviations are documented design choices, such as integer-month tables or clamping. They are listed as findings because users often don't know about them, and each is labelled as documented.
- `pygrowthstandards` is included from its survey run only; its full case run is very slow.

## Citation & license

See [CITATION.cff](CITATION.cff). Code is MIT; cases, results and analysis outputs are CC-BY-4.0. WHO growth standard tables are © World Health Organization. Survey data comes from `nipnTK` (GPL-3). **This is not medical advice:** for clinical use, follow your national protocol and WHO's official tools.

Corrections are welcome. If we've mis-called your library, please open an issue and we'll fix the adapter and the report.
