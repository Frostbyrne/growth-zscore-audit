# OUTREACH log

Report: https://frostbyrne.github.io/growth-zscore-audit/ · Repo: https://github.com/Frostbyrne/growth-zscore-audit

## Filed upstream issues (2026-12-07)

One consolidated issue per repository; related findings are folded into collapsible sections.

| Repository | Issue | Main finding | Drafts folded in | Status |
|---|---|---|---|---|
| erik1066/anthstat-statistics | https://github.com/erik1066/anthstat-statistics/issues/2 | WHO2006: half-day ages are rounded to even (730.5 → 730), but WHO rounds up (730.5 → 731), which changes HAZ/B | 1 | open |
| OpenSRP/opensrp-client-growth-monitoring | https://github.com/opensrp/opensrp-client-growth-monitoring/issues/93 | Weight-for-height z-score is 0.0 for most heights (Float height never matches the SQL lookup key) | 5 | open |
| medic/cht-core | https://github.com/medic/cht-core/issues/11591 | z-score: the `weight-for-height` chart from scripts/zscore-table-to-json.js is the WHO weight-for-length table | 2 | open |
| GlobalStrategies/jsgrowup | https://github.com/GlobalStrategies/jsgrowup/issues/3 | All z-scores (including weight-for-length) throw "Invalid age" for infants younger than 1 month | 2 | open |
| spoon-foundation/jsgrowup2 | https://github.com/spoon-foundation/jsgrowup2/issues/2 | `lengthOrHeightForAge()` default `recumbent = false` adds 0.7 cm to under-2 lengths, including in the demo | 2 | open |
| SunnySeedApp/who-growth-standards | https://github.com/SunnySeedApp/who-growth-standards/issues/1 | Fractional ages: interpolating between day 730 and 731 mixes the length and height medians (24.0 months gives  | 2 | open |
| flame-cai/anthro | https://github.com/flame-cai/anthro/issues/1 | Weight-for-length/height ignores the 0.7 cm length↔height conversion (LHFA and BMI apply it) | 6 | open |
| prajurock/cgmzscore | https://github.com/prajurock/cgmzscore/issues/1 | Children aged exactly 731 days are scored on the weight-for-length table (should be weight-for-height) | 2 | open |
| e-baumer/zscores | https://github.com/e-baumer/zscores/issues/1 | Weight-for-length/height: 0.5 cm nearest row, no range check, and no restricted LMS beyond ±3 SD | 1 | open |
| mattschoenbauer/Intergrowth_Anthro_AnthroPlus | https://github.com/mattschoenbauer/Intergrowth_Anthro_AnthroPlus/issues/1 | Oedema: weight-for-age is still produced (WFL/H and BMI are correctly suppressed) | 1 | open |
| asharifi1983/PediaZ | https://github.com/asharifi1983/PediaZ/issues/1 | Under-5 z-scores: monthly-table interpolation is off for young infants, 60-61 month ages clipped, and age 0 tr | 1 | open |
| ewheeler/pygrowup | https://github.com/ewheeler/pygrowup/issues/14 | wfl() switches to the weight-for-height table for children under 2 years longer than 86 cm | 4 | open |
| jbaldivieso/pygrowup2 | https://github.com/jbaldivieso/pygrowup2/issues/2 | `lhfa()` default `recumbent=False` adds +0.7 cm to every under-2 length passed without the flag (README exampl | 2 | open |
| rcpch/rcpchgrowth-python | https://github.com/rcpch/rcpchgrowth-python/issues/136 | WHO 2006 height-for-age, girls: the row at decimal_age 5.0021 (day 1827) contains the boys' LMS values | 1 | open |
| stefvanbuuren/AGD | https://github.com/stefvanbuuren/AGD/issues/1 | y2z() with who.hgt / who.bmi interpolates across the WHO length/height step at 2 years (age 2.0 → midpoint of  | 1 | open |
| ropensci/gigs | https://github.com/ropensci/gigs/issues/44 | WHO standards at fractional ages near 24 months: LMS interpolated across the length/height step, and WFL/WFH s | 1 | open |
| ki-tools/growthstandards | https://github.com/ki-tools/growthstandards/issues/9 | who_value2zscore(): length/height adjustment between 730 and 731 days uses inconsistent thresholds ("lenhtcm"  | 2 | open |
| adblackwell/localgrowth | https://github.com/adblackwell/localgrowth/issues/2 | growthRef()/getZ(): a single `sex` value returns NA (rule = 1) or wrong z-scores (rule = 2) for every observat | 2 | open |
| dewittpe/pedbp | https://github.com/dewittpe/pedbp/issues/27 | Growth-standard z/p functions return a value instead of NA when age or length/height is NA | 2 | open |
| nutriverse/zscorer | https://github.com/nutriverse/zscorer/issues/127 | Age of exactly x.5 days is rounded to the even day (24.0 months = 730.5 d → day 730), so length-based standard | 3 | open |

## Ready to file — needs a human account (not filed)

These venues need an account or have no GitHub issue tracker. Each draft has a target, title and a polite factual body with versions, a minimal repro, expected vs actual (with WHO citation), impact and a suggested fix.

| Venue | Target | Draft | Summary |
|---|---|---|---|
| DHIS2 Jira (project DHIS2) | https://dhis2.atlassian.net/jira/software/c/projects/DHIS2/issues | [verification/js-dhis2-capture-rules-engine/ISSUE_1.md](verification/js-dhis2-capture-rules-engine/ISSUE_1.md) | Capture web app on DHIS2 2.41 still runs the pre-fix JS z-score engine (client/server disagree). HIGH, NEW |
| DHIS2 Jira (project DHIS2) | https://dhis2.atlassian.net/jira/software/c/projects/DHIS2/issues | [verification/js-dhis2-capture-rules-engine/ISSUE_2.md](verification/js-dhis2-capture-rules-engine/ISSUE_2.md) | DHIS2 2.42.7/2.42.7.1 bundle Capture 107.8.1 without the DHIS2-22201 fix. HIGH, NEW |
| DHIS2 Jira (project DHIS2) | https://dhis2.atlassian.net/jira/software/c/projects/DHIS2/issues | [verification/js-dhis2-expression-parser/ISSUE_1.md](verification/js-dhis2-expression-parser/ISSUE_1.md) | d2:zScoreHFA/WFH: no way to apply WHO's 0.7 cm conversion; docs silent. MEDIUM, NEW |
| OpenMRS Jira (O3) | https://openmrs.atlassian.net/browse/O3 | [verification/js-openmrs-form-engine/ISSUE_1.md](verification/js-openmrs-form-engine/ISSUE_1.md) | calcWeightForHeightZscore returns floor(z) SD bands but is documented as a z-score. HIGH, NEW (search talk.openmrs.org first) |
| OpenMRS Jira (O3) | https://openmrs.atlassian.net/browse/O3 | [verification/js-openmrs-form-engine/ISSUE_2.md](verification/js-openmrs-form-engine/ISSUE_2.md) | Z-score helpers use today's date, not the encounter date. MEDIUM, NEW |
| childsds GitLab (BugReports) | https://git.sc.uni-leipzig.de/my221hepi/childsds/-/issues | [verification/r-childsds/ISSUE_1.md](verification/r-childsds/ISSUE_1.md) | who.ref interpolates across the 2-year length/height step. HIGH, NEW (host unreachable from here; GitHub mirror https://github.com/mvogel78/childsds) |
| childsds GitLab (BugReports) | https://git.sc.uni-leipzig.de/my221hepi/childsds/-/issues | [verification/r-childsds/ISSUE_2.md](verification/r-childsds/ISSUE_2.md) | No WHO restricted rule beyond ±3 SD; ±Inf beyond ~8.3 SD. MEDIUM, NEW |
| pygrowup-erknet maintainer (GitHub issues disabled) | https://pypi.org/project/pygrowup-erknet/ | [verification/py-pygrowup-erknet/ISSUE_1.md](verification/py-pygrowup-erknet/ISSUE_1.md) | Restricted rule not applied to weight-for-age. MEDIUM, NEW |
| pygrowup-erknet maintainer (GitHub issues disabled) | https://pypi.org/project/pygrowup-erknet/ | [verification/py-pygrowup-erknet/ISSUE_2.md](verification/py-pygrowup-erknet/ISSUE_2.md) | Half-day ages round down: 24.0 months uses the length row. HIGH, NEW |
| anthro-js npm maintainer (GitHub repo deleted) | https://www.npmjs.com/package/anthro-js | [verification/js-anthro-js/FINDINGS.md](verification/js-anthro-js/FINDINGS.md) | WFL/WFH from the unrounded age; age 0 treated as missing; z≈0 returns undefined. HIGH, NEW |

## Community venues — suggested (needs a human account)

- **DHIS2 Community of Practice** (https://community.dhis2.org, category *Implementation › Health*): a short post summarising the DHIS2 deployment matrix (`verification/DHIS2_DEPLOYMENT.md`). Implementers on 2.41.x / ≤2.42.6 / ≤2.43.2.1 / Android ≤3.4.2 are still on the legacy SD-line engine, and web Capture on 2.41 disagrees with the server.
- **OpenMRS Talk** (https://talk.openmrs.org): the O3 form-engine z-score helpers (floor bands; WFL table for all ages, fixed on main but unreleased).
- **CHT Forum** (https://forum.communityhealthtoolkit.org): link to cht-core#11591 for deployers who built charts with the converter script.
- **En-net** (https://www.en-net.org, the nutrition practitioners' forum) and the **SMART Methodology** community: a summary of the pygrowup2/jsgrowup2 stunting under-count, the zscorer 87 cm default, and the 24.0-month (730.5 d) pattern, for survey analysts.
- **WHO anthro maintainers** (https://github.com/WorldHealthOrganization/anthro): nothing to file (A1 is known as #37/#77; A3/A4 are LOW). Optionally comment on #77 with the igrowup-SAS evidence for day 1827–1856.

## Discoverability (done)

- Public repo with description, topics, README leading with the headline result, CITATION.cff, LICENSE, GitHub Pages report, tagged release v1.0.0.
