# java-opensrp-growth-monitoring — verification findings

**Library**: OpenSRP `opensrp-client-growth-monitoring` (Android library, Maven `org.smartregister:opensrp-client-growth-monitoring`),
https://github.com/OpenSRP/opensrp-client-growth-monitoring, master HEAD **`7f97c0a431bd6bfea5fd8149d620fa8ac8802425`**
(2022-12-13, VERSION_NAME 3.0.0-SNAPSHOT). The z-score code (`domain/`, `repository/`, `assets/`) is byte-identical in tags
`v2.0.6-SNAPSHOT` (used by ZEIR) and `v2.0.7-SNAPSHOT` (UNICEF Tunisia), and the BlueCodeSystems fork `v3.0.0` (used by
`BlueCodeSystems/opensrp-client-ecap-chw`, pushed 2026-11) only changes `RecordGrowthDialogFragment` (a `final` modifier).
`v1.1.22/23-SNAPSHOT` (GIZ Malawi, CHW core) has the same WFA/HFA code and the same WFH lookup, but there a missing WFH row
throws (→ `null`) instead of returning 0.0, and the library has no WFH display.

`B` = `https://github.com/OpenSRP/opensrp-client-growth-monitoring/blob/7f97c0a431bd6bfea5fd8149d620fa8ac8802425/opensrp-growth-monitoring/src/main`,
`J` = `B/java/org/smartregister/growthmonitoring`.

## Root causes

Counts: `cases` = cases/cases.csv (26,122 synthetic rows), `survey` = cases/survey.csv (22,756 real children; heights to
0.1 cm, measure blank, ages on the month grid). "Flips" = clinical category differs from WHO (reference, exact; bins of
analysis/compare.py). "Resolves" = flips that disappear when only that cause is removed from a float model of the library
(`quantify.py`; the model reproduces the Java adapter output to <= 2.3e-13 on every row of both files).

| # | Root cause | Ind. | Severity | Quantification | Status |
|---|---|---|---|---|---|
| RC1 | **WFH lookup = exact SQL match of `String.valueOf(height)` against a REAL column, with `height` a `java.lang.Float`** -> `"78.30000305175781"` != `78.3`; only heights exact in binary float (x.0, x.5 cm) find a row (111 of the 551 table heights). All others -> 0.0 (RC4). | WHZ | **HIGH** | survey: real WHZ for only **5,432 of 22,123** WHO-scored children; **357 of 502 WHO-SAM children get "0.0"**; resolves 2,505 of 2,980 flips. cases: real value for 4,103 of 23,401; resolves 12,087 of 14,693 flips. Survey prevalence through the library: **GAM 2.38 % vs WHO 8.38 %, SAM 0.77 % vs 2.14 %**. | NEW |
| RC2 | **Only the WHO weight-for-*height* table (65–120 cm) is shipped/used, for every age**; no weight-for-length table, no age input. Infants < 65 cm -> 0.0 (RC4); children < 2 y measured lying are scored on the height table (≈ 0.7 cm "too short") -> z biased low (over-diagnosis). | WHZ | **HIGH** | With RC1+RC4 fixed, 491 survey flips remain, **all in children < 731 d**; fixing table choice removes all (cases 700 -> 114). 549 survey / 2,734 cases WHO-scored children are < 65 cm (always 0.0). | NEW (requirement in [opensrp-client-chw#1171](https://github.com/OpenSRP/opensrp-client-chw/issues/1171) specified WFL < 24 mo, WFH 24–60 mo) |
| RC3 | **WFA/HFA use monthly LMS rows, nearest month** (`Math.round(ms / 2629746000)`), no daily rows: day 16 uses the 1-month row, day 46 the 2-month row. Month 24 uses the *height* row (the duplicated month-24 CSV row replaces the length row via `ON CONFLICT REPLACE`) also for 715–730-day-olds whom WHO scores on length. | WAZ, HAZ | **HIGH** | cases: resolves **315 of 379 WAZ** and **464 of 578 HAZ** flips; abs dz > 0.5 in 330 WAZ / 493 HAZ rows (early infancy). survey (month-grid ages, so small): 17 HAZ flips, all resolved. | NEW |
| RC4 | **"Not found" returns 0.0** (= median) instead of null: WFA/HFA when age rounds to > 60 months (>= 1842 d); WFH whenever RC1/RC2 find no row. WFH table shows "0.0" in the normal colour. For WFA/HFA the dialog tables blank rows after DOB + 60 calendar months, but the 0.0 is stored by `WeightRepository.add`/`HeightRepository.add` and synced as the `Z_Score_Weight_Age` obs. | all | **HIGH** via WHZ; LOW for WFA/HFA alone | survey: 1,410 WHO-wasted (WHZ < -2) children get 0.0. cases: WFA 218 / HFA 219 rows aged 1842–1856 d get 0.0 where WHO has a value (63 / 59 flips); 1,691 WHZ and 77 WAZ "0.0" where WHO is NA. | KNOWN (partial): [#14](https://github.com/OpenSRP/opensrp-client-growth-monitoring/issues/14) (2018) agreed the z-score "can be left blank" for > 5 y; only the UI changed, `calculate()` still returns 0.0 |
| RC5 | **No restricted application beyond ±3 SD** (plain LMS, `ZScore.getZ`) for WFA and WFH. | WAZ, WHZ | MEDIUM | No category change (monotone, identical at ±3). abs dz > 0.05: survey 935 WAZ / 102 WHZ rows; cases 8,179 / 1,661. | NEW |
| RC6 | **Height entry capped at 100 cm** in both growth dialogs (`height > 100f` -> "Child height should not be … above 100 cms") though HFA runs to 60 months and the WFH table to 120 cm. | HAZ, WHZ | MEDIUM | **2,613 of 22,335 (11.7 %)** WHO-scored survey children are > 100 cm and could not be recorded (median 4-year-old boy ≈ 103 cm). Not modelled in results/ (the harness scores every height). | NEW |
| RC7 | No measurement-position input, so no ±0.7 cm standardisation when the position is known and wrong for age. For blank position this *is* WHO's rule (AMBIGUITIES B3): a design limitation, not a computation error. | HAZ, WHZ | LOW | cases: resolves 35 HAZ / 12 WHZ flips (rows with explicit `measure`); survey 0. | not filed |
| RC8 | Displayed z rounded to 1 dp **before** colour classification (`roundOff` then `getZScoreColor`, `abs < 2` / `< 3`): z = -1.96 shows "-2.0" in the moderate colour. | display | LOW | ≈ 0.05-z band at each cut-off. | not filed |
| RC9 | WFH with height exactly 0.0 drops the height condition (`height != NO_HEIGHT_DEFAULT`) -> 65.0 cm row. | WHZ | LOW | dialogs reject heights <= 0; unreachable from UI. | not filed |

Residual after all modelled causes are fixed: cases 3 WAZ / 20 HAZ / 38 WHZ flips (near-cut-off `near_*` cases: Float
input rounding, monthly-vs-daily LMS at the boundary); survey 0.

### Upstream source lines
* RC1: Float fields `J/domain/Height.java#L16`, `J/domain/Weight.java#L16`; caller `J/fragment/WeightForHeightMonitoringFragment.java#L144`;
  query `J/repository/WeightForHeightRepository.java#L59-L61` (DDL `#L23-L30`, `height REAL`); `J/domain/WeightForHeightZScore.java#L12-L19`.
* RC2: `B/assets/weight_for_height.csv` (1,102 rows, all `lorh = H`, 65.0–120.0); `J/domain/WeightForHeightZScore.java#L9-L12`
  (`MIN_REPRESENTED_HEIGHT = 65f`, no age parameter).
* RC3: `J/domain/WeightZScore.java#L39` and `#L62-L77`; `J/domain/HeightZScore.java#L40`; duplicate month 24 in
  `B/assets/height_z_scores_male.csv` / `_female.csv` + `J/repository/HeightZScoreRepository.java#L27-L43`.
* RC4: `J/domain/WeightZScore.java#L55`, `J/domain/HeightZScore.java#L57`, `J/domain/WeightForHeightZScore.java#L13`;
  stored `J/repository/WeightRepository.java#L116`, `J/repository/HeightRepository.java#L117`; synced
  `J/service/intent/WeightIntentService.java#L58-L65`; UI blanking `J/fragment/WeightMonitoringFragment.java#L227`,
  `J/util/GrowthMonitoringUtils.java#L42-L46`.
* RC5: `J/domain/ZScore.java#L126-L132`.
* RC6: `J/fragment/RecordGrowthDialogFragment.java#L296-L300`, `J/fragment/EditGrowthDialogFragment.java#L261`, `B/res/values/strings.xml#L53`.
* RC8: `J/fragment/WeightForHeightMonitoringFragment.java#L145-L146`, `J/domain/WeightZScore.java#L20-L34`.

## Repro

```
bash verification/java-opensrp-growth-monitoring/repro.sh       # JDK + python3; fetches ZScore.java + assets at 7f97c0a (sha256-checked)
python3 verification/java-opensrp-growth-monitoring/quantify.py # root-cause attribution on cases.csv + survey.csv
```
`Repro.java` compiles the library's own `ZScore.java` verbatim; the static lookup methods are line-for-line copies (each labelled
with its upstream file/lines) minus Android/Timber/SQLite; `repro_sqlite.py` runs the library's WFH DDL and query on a real
SQLite engine. Output vs WHO (`reference/who2006.py` via `verification/common/who.py`):

| Case | Library | WHO | Clinical consequence |
|---|---|---|---|
| RC1 boy 548 d, 78.3 cm, 7.9 kg | WFH **0.0** (Float path; -3.30 if called with a double) | WFL **-3.13** | SAM child shown as "0.0" in normal colour |
| RC2 boy 365 d, 75.0 cm lying, 7.5 kg | WFH -3.17 | WFL -2.98 | MAM child classified SAM |
| RC2 girl 91 d, 58.0 cm, 3.6 kg | WFH **0.0** | WFL **-4.45** | SAM infant shown as "0.0" |
| RC3 girl 16 d, 3.0 kg | WFA -2.36 | -1.33 | normal -> underweight |
| RC3 girl 42 d, 3.0 kg (6-week vaccine visit) | WFA -2.36 | -3.06 | severely underweight -> moderate |
| RC4 boy 1850 d, 13.0 kg / 100.0 cm | WFA 0.0 / HFA 0.0 | -2.66 / -2.23 | stored & synced as 0.0 instead of underweight / stunted |
| RC5 boy 913 d, 8.0 kg | WFA -4.36 | -4.18 | magnitude only |
| RC6 boy ~4 y, 103 cm | cannot be saved ("not above 100 cms") | HAZ/WFH defined | no result |

## Fairness check

* No API documentation beyond the README; the library is used through its own fragments and repositories, which apps such as
  `opensrp-client-child` call (`Utils.java` L350/L392, `BaseChildDetailTabbedActivity.java` L1112/L1146 -> `WeightRepository.add(dob, gender, weight)` etc.).
  The adapter follows those paths: sex -> `Gender.MALE/FEMALE` (WFH: "1"/"2", as at `WeightForHeightMonitoringFragment` L144),
  dates DOB + age (time of day zeroed by the library), kg, cm.
* `Harness.java` was checked line-by-line against upstream. **Three divergences found and fixed** (adapter NOTES.md
  "Adapter corrections"; results/ and results-survey/ re-run):
  1. HFA month 24: harness kept the length row; the device DB keeps the height row (`ON CONFLICT REPLACE`). Survey stunting
     disagreement 53 -> 13 children, i.e. most of the earlier number was an **adapter artefact** (now 0 flips unexplained).
  2. Inputs are `Float` in the library; the double harness **understated** RC1 (survey GAM via library had been 8.81 %;
     realistic Float path 2.38 %). The double-API variant stays available (`OPENSRP_JAVA_OPTS=-Dopensrp.doubleApi=true`).
  3. Height 0.0 behaviour (RC9).
* Remaining assumptions: SQLite REAL-affinity comparison emulated in Java, demonstrated on SQLite 3.53 (`repro_sqlite.py`;
  rule unchanged since SQLite 3.0, so SQLCipher-for-Android behaves the same); UTC time zone.
* Not claimed: RC7 (WHO-consistent for unknown position). The bundled monthly LMS values themselves are not wrong; WFA/HFA
  differences are fully explained by row selection (RC3), RC4 and RC5.

## Deployment

* Depending apps (default-branch build.gradle): `opensrp-client-child` (3.0.0-SNAPSHOT), **ZEIR** – Zambia Electronic
  Immunization Registry `opensrp-client-path-zeir` (2.0.6-SNAPSHOT, `monitor.weight.for.height=true`),
  `opensrp-client-unicef-tunisia` (2.0.7-SNAPSHOT, WFH enabled), `opensrp-client-unicef-angola` (WFH enabled),
  `opensrp-client-giz-malawi` (1.1.22-SNAPSHOT), `opensrp-client-chw-core` (1.1.23-SNAPSHOT), `opensrp-client-kip` (1.0.0),
  `opensrp-client-bangladesh` (path/cbhc/growplus), `BlueCodeSystems/opensrp-client-ecap-chw` (fork v3.0.0, active Nov 2026).
  The WFH tab (RC1/RC2) appears only if the app sets `monitor.weight.for.height=true` (`J/fragment/GrowthDialogFragment.java#L246-L247`);
  WFA/HFA (RC3–RC5) are used by every app above. Whether these apps remain in production is not verifiable from public repos.
* Maintenance: last master commit 2022-12-13; last push to any branch 2024-07-09; 8 open issues without maintainer replies.
  OpenSRP 2 (fhircore) does not use this library (its own z-score work: [fhircore#3700](https://github.com/OpenSRP/fhircore/issues/3700), open).
  Unmerged branches `weight_vs_height` / `muac_weight_height` (2024) rewrite `ZScore.java` but keep plain LMS, monthly rows and
  the exact-match WFH lookup.

## Prior reports searched
All 25 issues of OpenSRP/opensrp-client-growth-monitoring; org-wide GitHub issue searches (`z-score`, `zscore`, `weight for height`,
`WFH`, `weight_for_height`). Found only #14 (RC4, partial) and chw#1171 (requirements relevant to RC2);
[opensrp-client-path#330](https://github.com/OpenSRP/opensrp-client-path/issues/330) is an unrelated older app report. OpenSRP's Jira
(smartregister.atlassian.net) is not publicly searchable.

## Issue drafts (not filed)
ISSUE_1.md (RC1 + RC4 for WFH), ISSUE_2.md (RC2), ISSUE_3.md (RC3), ISSUE_4.md (RC5), ISSUE_5.md (RC6).
