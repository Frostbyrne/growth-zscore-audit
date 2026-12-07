# js-cht-core — Community Health Toolkit (CHT) `z-score()` form function

- **Code**: `webapp/src/ts/services/z-score.service.ts` (ZScoreService) and the XPath binding in
  `webapp/src/js/enketo/medic-xpath-extensions.js` (`z-score(chart, sex, x, y)`), https://github.com/medic/cht-core,
  **commit `4f275112a5bb045194646ecc6dc9b2748ba26d1e`** (master, 2026-12). License AGPL-3.0. TypeScript/JS.
- **Deployment**: CHT is used by Medic and partners / ministries of health for community health workers (tens of
  thousands of CHWs across Africa and Asia, e.g. Kenya, Uganda, Mali, Nepal). The `z-score` function is available to
  every CHT deployment but **only works if the deployer uploads a `zscore-charts` configuration doc** with the tables.
- **Vendored** (sha256 in vendor.sha256): `z-score.service.ts` (unmodified) and `scripts/zscore-table-to-json.js`
  (CHT's own converter from WHO tables to the config doc).

## How we call it
- `load_service.js` mechanically strips TypeScript-only syntax (imports, @Injectable, access modifiers, `:any`) from the
  vendored service and instantiates it with a stub DB holding our charts doc; then `getScoreUtil()` returns the same
  `(tableId, sex, x, y)` function the XPath `z-score()` calls. `test_e2e.js` checks that this reproduces cht-core's
  own e2e expectations (`submit-z-score-form.wdio-spec.js`) before each run.
- **Tables**: the charts doc is built by `build_charts.js` following `zscore-table-to-json.js` exactly: charts
  `weight-for-age` (key = age in days), `height-for-age` (key = day), `weight-for-height` (key = 45 + i/10 cm, **built
  from the WHO weight-for-*length* table**), points = the nine SD lines SD4neg…SD4 from WHO's expanded z-score tables
  (current WHO .xlsx downloads; the script expects the older .txt version of the same tables). The day-0 rows match the
  e2e fixture exactly.
- Inputs: sex 1→'male', 2→'female' (chart data keys); x = whole days (WFA/HFA) or lenhei_cm (WFH); y = weight / lenhei.
  **Age correction (verification, 2026-12-07):** we previously passed fractional `age_days` straight in as the key. CHT
  forms pass an integer day count (the documented example form binds age as `type="integer"`, medic/cht-core#2915;
  ages come from `cht:difference-in-days`), and the service resolves a fractional key to the nearest row with ties
  going to the *lower* row, so survey ages like 730.5 d (= 24.0 months) were scored on day 730 (length table) instead
  of WHO's day 731 (height table). That was an artefact of our input representation, not of CHT. The adapter now
  passes `floor(age_days + 0.5)` (WHO's rounding, AM §3.2.1). Effect: survey HAZ class changes 88 → 2, stunting
  disagreements 45 → 0; WHZ unchanged (no age input).
  measure and oedema are not inputs (no ±0.7 adjustment; blank measure irrelevant).

## Indicators
waz, haz, whz. **Unsupported**: baz, hcz, acz, tsz, ssz (no charts defined by CHT's converter; a deployer could add
any chart id, but the shipped script builds only these three).

## Quirks
- **Not LMS**: nearest table row (`findClosestDataSet`: nearest key, no interpolation in age/length — decimal keys use the
  nearest row, ties to the lower row), then **linear interpolation between the published SD lines** (3-decimal SD values).
- **Clamped to [−4, +4]**: below SD4neg → −4, above SD4 → +4. Between ±3 and ±4 the linear SD3–SD4 segment equals WHO's
  restricted application for weight indicators (WHO's SD4 lines are built that way), but HFA beyond ±3 is also linear.
- **WFH uses only the weight-for-length table (45–110 cm) for every child**: heights > 110 cm → no result; children
  ≥ 87 cm / ≥ 2 years are scored on WFL, not WFH (WHO uses WFH for standing height ≥ 2 y), with no 0.7 cm shift.
- **A z-score of exactly 0 is returned as empty** by the XPath wrapper (`if (!result) return ''`); we mirror this
  (blank). Out-of-range keys → undefined → blank.
- Full double precision.
- Verification: see verification/js-cht-core/FINDINGS.md (root causes, repros against pinned upstream, deployment,
  prior reports).
