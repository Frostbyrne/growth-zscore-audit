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
| dewittpe/pedbp | https://github.com/dewittpe/pedbp/issues/27 | Growth-standard z/p functions return a value instead of NA when age or length/height is NA | 2 | fixed upstream (2.1.1 to CRAN in Jan 2027) |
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

## Responses and outcomes (maintenance pass 2026-12-07)
- ropensci/gigs#44: maintainer fixed it (e8ad9e2, fedbf0a) and asked for a rerun. Reran at c3d891fe6f: lhfa and gigs_wlz are fixed at 730.5 d, HAZ >0.05 dropped 166→0 and survey stunting flips 35→13 (the residual 13 are the legitimate interpolation). Still open: bfa interpolates across 730/731 (167 cases >0.05, 11 survey flips). Replied https://github.com/ropensci/gigs/issues/44#issuecomment-7488215552. Scratch results in .rerun-gigs/results/.
- rcpch/rcpchgrowth-python#136: maintainer thanked us, labelled priority:high; FIXED via merged PR #137 and closed as completed. A docs PR is open at rcpch/digital-growth-charts-documentation#222. No reply needed.
- rcpch/rcpchgrowth-python#136 (2026-12-07 ~16:40): independently verified the merged fix at 95f3178 (girls day-1827 row now L 1.0 / M 109.4362 / S 0.04347; z at 100 cm = -1.9836 = WHO; the 860 cases at 1800-1856 d now match) and posted a confirmation noting it ships after 4.6.5: https://github.com/rcpch/rcpchgrowth-python/issues/136#issuecomment-7488578040. gigs#44: our own independent rerun (BMI-for-age still open, NEWS says 730.5 is WFL but the code uses WFH) matched the existing reply, so no second comment.
- rcpch/rcpchgrowth-python#136 **CLOSED LOOP (2026-12-07)**: pacharanero released 4.6.6 on PyPI and thanked us. Reran the full audit on 4.6.6. Cases: only 8 HAZ cells changed (girls aged 1826.5–1827 d); 6 now match WHO exactly and 2 are recumbent rows that still differ because there is no position input. HAZ >0.05 went from 1057 to 1052. Survey: unchanged. The site now shows 'FIXED in v4.6.6'. Confirmation posted: https://github.com/rcpch/rcpchgrowth-python/issues/136#issuecomment-7490119235

## Zenodo DOI (2026-12-07): still failing, needs the Zenodo-logged-in account
- v1.0.1 (15:42) and v1.0.2 (16:09) were both accepted by Zenodo's webhook (`release/published` → HTTP 202), but no record appeared after more than 20 minutes (checked by `zenodo.org/api/records?q="growth-zscore-audit"`, 0 hits).
- Ruled out:
  - CITATION.cff: authors complete, cffconvert says it is schema-valid.
  - Metadata: v1.0.2 adds an explicit `.zenodo.json` (license id `mit`, creators, description) that Zenodo prefers.
  - Archive size: 40 MB tarball.
- The GHO and DHS repos mint fine with the same hook setup.
- **Next step needs the Zenodo login:** open https://zenodo.org/account/settings/github/repository/Frostbyrne/growth-zscore-audit, read the failed release's error, and fix or re-run it. I did not cut more releases blind.

| 2026-12-09 | ki-tools/growthstandards#9 FIXED by maintainer hafen (branch fix-who-age-rounding): agedays now rounded before lookup; one 731-day length/height cutoff; no interpolation across the 730/731 boundary. Reproduced every number in our issue. | fixed upstream; verify on merge |
| 2026-12-17 | prajurock/cgmzscore#1: maintainer asked for a PR. Opened https://github.com/prajurock/cgmzscore/pull/2: `< 24` / `>= 24` months switch (24 months = 730.5 d → day 731 → WFH, per WHO MGRS 2006 §6.1 and Anthro manual §3.2.3), plus a regression test at 23.98/24/25 months (fails on master, passes with the fix). PR notes that the PyPI 3.x days-based `src/main.py` (needs `< 731`/`>= 731`) is not in the repo | PR open |
| 2026-12-17 | medic/cht-core#11591: phanindrasai27 is taking the z-score==0 sub-finding (one-line fix + test); the weight-for-height table issue is still open | no reply needed |
| 2026-12-26 | dewittpe/pedbp#27 | Patched upstream; fix ships in pedbp 2.1.1 (CRAN submission planned for January) | fixed upstream, release pending |
| 2026-12-26 | medic/cht-core#11591 | viper2990 offered to take the weight-for-height table part (phanindrasai27 has the z-score==0 part). Not maintainers; no reply | in progress (third parties) |
