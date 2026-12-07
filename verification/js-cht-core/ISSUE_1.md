Target: https://github.com/medic/cht-core/issues/new?template=bug_report.md (label "Type: Bug"; the converter script and the docs page live in cht-core / cht-docs)

Title: z-score: the `weight-for-height` chart from scripts/zscore-table-to-json.js is the WHO weight-for-length table, so children ≥ 2 years measured standing are mis-scored

**Describe the bug**

The docs for the `z-score` XPath function ([app forms → z-score](https://docs.communityhealthtoolkit.org/building/forms/app/#z-score))
recommend `scripts/zscore-table-to-json.js` to build the `zscore-charts` doc. That script builds the `weight-for-height`
chart only from WHO's **weight-for-length** files (`wfl_kg_boys_z_exp.txt` / `wfl_kg_girls_z_exp.txt`, keys 45.0–110.0 cm):
https://github.com/medic/cht-core/blob/4f275112a5bb045194646ecc6dc9b2748ba26d1e/scripts/zscore-table-to-json.js#L30-L48

The WHO 2006 standards use the weight-for-length table (45–110 cm, recumbent length) below 24 months (≤ 730 days). From
24 months they use the separate **weight-for-height** table (65–120 cm, standing height). Sources: WHO Child Growth
Standards, Methods and development (2006), p. xviii and §6.1 p. 229; WHO Anthro manual §3.2.3. WHO's WFH table is the
WFL table shifted by the 0.7 cm length–height difference: WFH(h) = WFL(h + 0.7) for every overlapping row. Scoring a
standing height on the WFL chart therefore treats a 2–5-year-old as 0.7 cm shorter than they are. Their WHZ comes out
too high, by about +0.15 z on average in the survey data below. Children taller than 110 cm get no result.

`z-score()` takes a single x argument, so the function itself cannot switch tables by age. The chart doc (and the
form) has to do it. The original 2016 doc attached to #2915 has the same property: its `weight-for-height` chart is WFL
extended to 120.7 cm, so it is a length scale at all ages.

**To Reproduce**

Build `zscore-charts` with the converter (or use only the WHO WFL rows), then in a form evaluate
`z-score('weight-for-height', 'male', 90.0, 10.1)` for a 36-month-old boy, standing height 90.0 cm, 10.1 kg.

Minimal Node repro against the unmodified service and XPath extension at 4f275112 (same in 5.3.3):
`verification/js-cht-core/repro_1_wfh_uses_length_table.js` in our audit repository (link to be added). It uses WHO
WFL rows 89.9–90.1 and 110.0, plus WHO WFH row 90.0 for comparison.

| child (boy, 36 mo, standing) | CHT with converter chart | WHO WHZ (WFH table) | consequence |
|---|---|---|---|
| 90.0 cm, 10.1 kg | −2.99 | **−3.16** | severe acute malnutrition (SAM) shown as moderate |
| 90.0 cm, 11.0 kg | −1.86 | −2.03 | wasted child shown as normal |
| 112.0 cm, 15.0 kg | '' (no result) | −2.92 | no result |
| 90.0 cm, 10.1 kg, WHO WFH row in the chart | −3.16 | −3.16 | correct; the interpolation itself is fine |

**Expected behavior**

Children ≥ 731 days measured standing should be scored against the WHO weight-for-height table (65–120 cm). Children
< 731 days should be scored against weight-for-length (45–110 cm).

**Impact**

On 22,756 children from a real anthropometric survey (heights recorded to 0.1 cm), converter-style charts compared with
WHO's method gave:
* 34 children with WHZ < −3 (SAM) under WHO scored ≥ −3,
* 186 children with WHZ < −2 scored ≥ −2 (GAM prevalence 7.85 % vs 8.38 %, about 1 in 10 wasted children missed),
* 160 children over 110 cm with no WHZ.
All of these are children ≥ 2 years.

**Suggested fix**

1. Make `zscore-table-to-json.js` also emit a WHO weight-for-height chart, e.g. `weight-for-height-standing`
   (`wfh_*_z_exp`, keys 65.0–120.0), and keep `weight-for-length` for 45–110.
2. In the docs, show the age-based selection in the form, e.g.
   `if(${age_days} < 731, z-score('weight-for-length', …), z-score('weight-for-height-standing', …))`.
   Also mention the WHO ±0.7 cm adjustment when a child under 2 is measured standing, or a child of 2 or more is
   measured lying.
3. In the docs, state the unit of the lookup key (the converter's WFA/HFA charts are keyed by **days** 0–1856; passing
   months to a day-keyed chart gives wrong results).
4. Optionally, document that results are clamped to [−4, +4]. WHO's plausibility flags (WHZ |z| > 5, HAZ |z| > 6,
   WAZ < −6 or > 5; WHO Anthro manual §3.4.2) can't be applied to `z-score()` output, so a data-entry error appears as an
   ordinary −4.

**Environment**
- App: webapp (Enketo app forms), `scripts/zscore-table-to-json.js`
- Version: all releases since 2.9.0 (2016); verified on master 4f275112a5bb045194646ecc6dc9b2748ba26d1e and 5.3.3

**Additional context**

Found during an independent differential audit of open-source WHO child-growth z-score implementations against a
reference implementation of the WHO 2006 method (validated against WHO's published SD tables, WHO igrowup and the WHO
`anthro` R package). We realise CHT leaves the tables to each deployer. We are filing because the shipped converter and
the docs are the reference most deployers will follow. Thank you for the toolkit.
