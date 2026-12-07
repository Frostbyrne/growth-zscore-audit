# js-dhis2-expression-parser (`@dhis2/expression-parser` 1.7.0, git 81dd57b) — findings

- **Scope:** the LMS arithmetic and tables are identical in every LMS release 1.5.0–1.7.0. Deployed DHIS2 releases run
  1.5.0–1.6.1 (see ../DHIS2_DEPLOYMENT.md).
- **Arithmetic check:** against an emulation (WHO LMS with completed-month age, the 87 cm rule and no 0.7 cm conversion),
  the library differs by at most 0.005 for WHZ (2-dp rounding only — interpolation and restricted application are exact)
  and 0.017 for WAZ/HAZ on survey (monthly vs daily WHO LMS rows; 0.076 on cases, only at |z| > 9).
  **The z-score maths is correct; every remaining disagreement comes from inputs the API cannot take.**

## Fairness check
- **Age:** DHIS2 docs: "whole months … `d2:monthsBetween` returns whole months", example
  `d2:zScoreWFA(d2:monthsBetween(A{dateOfBirth},V{event_date}),#{weight},A{sex})`. The adapter passes
  floor(age_days/30.4375); checked `d2:monthsBetween('2026-01-01','2026-03-30')` = 2 for an 88-day-old. Survey ages are
  exact multiples of 30.4375 d. Fair.
- **Inputs:** sex `M`/`F` are listed codes; raw cm passed (no measurement-position or age argument exists). Fair.
- **Rounding:** the library rounds to 2 dp (documented); flips explained by 2-dp rounding alone are excluded.
- **Oedema:** no oedema input; WHZ for oedema rows reflects API scope, not a finding.
- **Dropped:** adapter NOTES claimed "restricted application also applied to HFA" as a quirk. It has no effect (all WHO
  L/HFA rows have L = 1, so restricted = plain LMS). Removed from NOTES; not a finding.
- No adapter computation change; no rerun needed.

## Root causes
Method: `quantify.py` recomputes WHO with one API-forced input change at a time; a flip is attributed to a cause when that
counterfactual reproduces the library's category.

| # | cause | sev | status | cases | survey |
|---|---|---|---|---|---|
| RC1 | Monthly LMS row chosen by completed month (age biased 0–1 month younger) → WAZ/HAZ too high in early infancy | HIGH | KNOWN, open: [DHIS2-22321](https://dhis2.atlassian.net/browse/DHIS2-22321); CoP [76679](https://community.dhis2.org/t/76679) | WAZ 562 of 589 flips; HAZ 714 of 756; max \|Δz\| 4.47 / 2.65 | 0 (survey ages are exact months; DOB-based real use is worse) |
| RC2 | WFL/WFH table chosen by height (WFL < 87 cm, WFH ≥ 87 cm), no 0.7 cm conversion, although age is known. Stunted children ≥ 24 mo under 87 cm get z too high; tall infants < 24 mo ≥ 87 cm get z too low | HIGH | KNOWN, open: [DHIS2-22323](https://dhis2.atlassian.net/browse/DHIS2-22323) | WHZ 522 of 751 flips (222 others are 2-dp rounding); max 1.06 | WHZ 246 of 280 flips. GAM 8.01 % vs WHO 8.38 % (84 children differ; 13 also under 2-dp rounding). SAM 2.07 % vs 2.14 % (18 children). max 0.37 |
| RC3 | HFA: no measurement-position input and no doc guidance on WHO's ±0.7 cm length/height conversion | MEDIUM | **NEW** → ISSUE_1.md | HAZ 26 flips (48 counterfactual); max 0.375 | 0 (no measure recorded) |
| RC4 | Empty input is treated as 0 / female; empty age is scored as a newborn | LOW | KNOWN: [DHIS2-22320](https://dhis2.atlassian.net/browse/DHIS2-22320) | n/a | n/a |
| RC5 | Sex codes: `'1'` = female, `'0'` = male; 1.7.0 errors on unlisted codes such as `'2'` although docs say "any other value means female" | LOW | NEW (minor, not drafted) | – | – |

## Repros (run from repo root)
```
bash verification/js-dhis2-expression-parser/repro_1_whole_month_age.sh
bash verification/js-dhis2-expression-parser/repro_2_wfh_table_by_87cm.sh
bash verification/js-dhis2-expression-parser/repro_3_no_length_height_adjustment.sh
reference/.venv/bin/python verification/js-dhis2-expression-parser/quantify.py js-dhis2-expression-parser cases   # or survey
```
The scripts use `@dhis2/expression-parser@1.7.0` (package-lock pinned, installed in this directory) and evaluate the
program-rule expression string with `ExpressionJs(expr, ExpressionMode.RULE_ENGINE_ACTION)` — no adapter code involved.

| repro | input | 1.7.0 | WHO | consequence |
|---|---|---|---|---|
| RC1 | girl DOB 2026-01-01, visit 2026-03-30 (88 d), 3.9 kg; `d2:zScoreWFA(d2:monthsBetween(..),3.9,'F')` | −2.08 | −3.07 | severely underweight → moderate |
| RC1 | boy 179 d, 61.0 cm, `d2:zScoreHFA` | −2.32 | −3.01 | severe stunting → moderate |
| RC2 | girl 913 d, 85.0 cm standing, 8.8 kg | −2.86 | −3.05 | **SAM → MAM** |
| RC2 | same girl, 9.5 kg | −1.93 | −2.12 | MAM → not wasted |
| RC2 | boy 610 d, 88.0 cm lying, 9.8 kg | −3.05 | −2.86 | MAM → SAM (over-referral) |
| RC3 | boy 12.0 months, 70.4 cm standing; `d2:zScoreHFA(12,70.4,'M')` | −2.25 | −1.95 | not stunted → stunted |

### Upstream source lines
Base: `https://github.com/dhis2/expression-parser/blob/81dd57b10fa68b9a4abf28e860a703d6af5c686a/src/commonMain/kotlin/org/hisp/dhis/lib/expression/math/`
- `ZScore.kt#L46-L56`, `#L70-L75`: age is a whole-month table key.
- `ZScore.kt#L68`, `#L88-L103`, `ZScoreTable.kt#L1180-L1181`: WFH switches table at 87 cm (420 WFL rows 45.0–86.9 and
  331 WFH rows 87.0–120 per sex, identical to WHO LMS).
- `ZScore.kt#L16`: no measurement-position parameter.
- `ZScore.kt#L109-L123`: LMS with restricted application — correct.

## Prior reports
DHIS2 Jira: DHIS2-22321, DHIS2-22323, DHIS2-22320, DHIS2-22324, epic DHIS2-22322, DHIS2-22201 (Done; the LMS rewrite).
CoP: 76679, 77159, 77684 (DHIS2's fix announcement). GitHub: issues not used; PR #103.
