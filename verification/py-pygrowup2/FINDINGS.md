# py-pygrowup2 — verification findings

Library: **pygrowup2 1.0.0** (PyPI, only release, 2026-01-08; import name `pygrowup`), source
https://github.com/jbaldivieso/pygrowup2 at `638b117bbd17389baf356216c5ea73e35d2e1f03` (= master = wheel, verified
byte-identical). BSD-3. Repo active (last commit 2026-01-09), not archived, 5 stars, 1 closed issue / 0 open.
Reach: PyPI 490 downloads/last month (pypistats.org, 2026-12-07). JS port: jsgrowup2 (see ../js-jsgrowup2).
Lineage: rewrite of ewheeler/pygrowup with day tables; for causes inherited from the original pygrowup see
../_shared/pygrowup-family.md. The causes below are specific to pygrowup2 (and partly shared with jsgrowup2).

Severity: HIGH = can change a clinical classification for realistic inputs; MEDIUM = numeric error > 0.05 z or
missing results for realistic inputs; LOW = edge case / documented behaviour. The library rounds to 2 dp, so it is
judged against the reference `--round2` (tolerance 0.0051).

## Fairness check
README "Usage" calls `obs.length_or_height_for_age(Decimal('77'))` for a 13-month-old without `recumbent`,
`Observation(sex=..., age_in_days=...)`, `obs.wfl(w, l)`, and says BMI must be computed by the caller. The
adapter does exactly that (blank measure -> no `recumbent` argument; l/h -> `recumbent=True/False`; WFL vs WFH
chosen by the WHO age rule; BMI from raw weight/length).
**Adapter correction made:** the library leaves the WFL/WFH choice to the caller. The adapter applied `age < 731`
to the *unrounded* age, so a child aged exactly 730.5 d (24.0 months, 722 survey children) was sent to WFL, whereas
the WHO rule uses the rounded day (731 → WFH). That was our artefact, not the library's. It is now
`floor(age + 0.5) < 731`, and cases and survey have been rerun. This removed the 21 GAM / 4 SAM survey flips that
an earlier draft had attributed to pygrowup2; those findings are dropped.

## Root causes

| # | Root cause | Severity | Status | Evidence |
|---|---|---|---|---|
| 1 | `lhfa(measurement, recumbent=False)`: the default assumes a **standing** height, so every child < 730 d whose length is passed without `recumbent` (as in the README example) gets **+0.7 cm**. WHO: when position is not recorded, assume the age-appropriate position and do not adjust (Anthro manual §3.2.3; igrowup SAS l.376-378; anthro `adjust_lenhei`). Introduced 2026-01-08 in commit 45a587b ("Fix improper handling of length-for-age..."); before it the flag was ignored under 2 y. | **HIGH** | **NEW** | survey (22,756 real children, position never recorded): stunting **35.40 % vs 37.55 %** (WHO, 2 dp); **548** children change stunting status. Changing only this call (`recumbent=(t<731)`) gives 37.75 % / 116 flips. HAZ +0.2 to +0.3 z for every child < 2 y. |
| 2 | Fractional `age_in_days` is **truncated** (`int()`), not rounded to the nearest day (WHO: half-up, AM §3.2.1 p.8 "730.5 -> 731"; SAS `round()`; anthro `round_up`). At exactly 24.0 months (730.5 d) this picks the last *length* row instead of the first *height* row. | MEDIUM (HIGH at 730.5 d) | NEW | survey: after fixing #1, the remaining **116 stunting (83 of them aged exactly 730.5 d) and 15 underweight** flips all disappear when ages are rounded before the call (0 left). 12,090 survey children have a fractional day >= 0.5; 722 are at 730.5 d (HAZ -0.22 z). cases: WAZ error up to 0.12 in neonates (19.93 d scored as day 19). |
| 3 | 0.7 cm adjustment switches at `t >= 365*2` (730) instead of 731: at day 730 a standing height gets no +0.7 and a recumbent length gets -0.7, while still scored on the day-730 *length* row. | MEDIUM | NEW for pygrowup2 (same bug **FIXED in jsgrowup2 1.0.8**, 2026-09-16, not back-ported) | cases: all 154 day-730 rows with a recorded measure differ by 0.22-0.23 z (82.0 cm lying boy: -2.13 "stunted" vs WHO -1.90). |
| 4 | `age_in_days=0` crashes: `if age_in_days:` treats 0 as missing, `self.t` stays None, `if self.t < 0` raises TypeError -> no z-scores for newborns on the day of birth. Same TypeError with no age, although the docstring says WFL/WFH can be computed without age. | MEDIUM | NEW | cases: all 29 day-0 rows and all 288 age-unknown rows blank (WHO computes WFL/WFH without age, AM §3.2.1 p.8). survey: 0 rows affected. |
| 5 | WFL/WFH round the length to 0.1 cm (`quantize`, half-even) and use that row; no interpolation of L, M, S (WHO SAS/anthro interpolate). | LOW | NEW (minor) | cases `wl_midway`: max 0.043, 5 WHZ flips (x.x5 cm inputs only). survey: no effect (1-decimal lengths). |
| 6 | API: `wfl`/`wfh` (and caller-computed BMI) take no measurement position, so the ±0.7 cm conversion for a wrongly positioned measurement is not applied there (lhfa does apply it). Undocumented asymmetry. | LOW | design | cases with recorded wrong position (`ht_under9mo`, grid `h` under 2 y): WHZ up to 1.06, BAZ up to 0.88. survey: none. |
| 7 | Hard plausibility limits raise: weight < 1 kg (WFA/WFL), BMI outside 5-60, skinfolds > 30 mm. | LOW | design | cases: 3 WAZ, 105 BAZ, 292 TSZ, 164 SSZ blanks (extreme inputs). survey: 2 BAZ. |
| 8 | No oedema handling (weight-based z returned for oedema = y); = PG7 in ../_shared/pygrowup-family.md. | LOW | not documented | 120 cases rows. |
| 9 | 2-dp output (`quantize`, = PG6 in the shared file); the first-pass z is rounded *before* the abs(z) > 3 test. | LOW | - | max 0.0053 vs `--round2`; 0 survey flips. |
| 10 | Ages > 1856 d use WHO 2007 monthly tables (WFA <= 10 y, BMI/LHFA <= 19 y). | LOW | documented | "extra" values beyond the WHO 2006 range in `age_bound`/`age_half` cases. |

Clinical consequence of #1: a survey analyst following the README under-reports stunting by 2.2 percentage
points (about 6 % relative) on a real national survey; an infant measured lying (the normal case under 2 y) is
scored as if 0.7 cm taller, so borderline-stunted infants are missed.

## Repros (call the library directly; pinned version asserted)
```
adapters/py-pygrowup2/.venv/bin/python verification/py-pygrowup2/repro_1.py  # #1 README call 0.41 vs WHO 0.12
adapters/py-pygrowup2/.venv/bin/python verification/py-pygrowup2/repro_2.py  # #2 730.5 d -> t=730: -1.90 vs WHO -1.68; 19.93 d WFA 1.08 vs 1.00
adapters/py-pygrowup2/.venv/bin/python verification/py-pygrowup2/repro_3.py  # #4 age 0 / no age -> TypeError
adapters/py-pygrowup2/.venv/bin/python verification/py-pygrowup2/repro_4.py  # #3 day 730: -2.13 vs WHO -1.90
adapters/py-pygrowup2/.venv/bin/python verification/py-pygrowup2/counterfactual.py cases/survey.csv
reference/.venv/bin/python verification/_tools/prev1.py /tmp/pg2_default.csv --ref reference-r2   # also _rec, _rec_rnd
```
Counterfactual (survey, vs WHO 2 dp): default 35.40 % / 548 stunting flips -> `recumbent=(t<731)` 37.75 % / 116 ->
plus age rounded 37.52 % / **0 flips** in stunting, underweight, GAM, SAM and overweight. #1 and #2 explain all
of pygrowup2's survey disagreement.

## Upstream source (commit 638b117)
* #1, #3: https://github.com/jbaldivieso/pygrowup2/blob/638b117bbd17389baf356216c5ea73e35d2e1f03/pygrowup/pygrowup.py#L367-L387 ;
  README example https://github.com/jbaldivieso/pygrowup2/blob/638b117bbd17389baf356216c5ea73e35d2e1f03/README.md#L54-L67 ;
  introducing commit https://github.com/jbaldivieso/pygrowup2/commit/45a587b159
* #2, #4: https://github.com/jbaldivieso/pygrowup2/blob/638b117bbd17389baf356216c5ea73e35d2e1f03/pygrowup/pygrowup.py#L48-L76
* #5: .../pygrowup/pygrowup.py#L453 and #L473
* #9: .../pygrowup/pygrowup.py#L164 and #L294 ; #7: #L341 (BMI 5-60), #L438 (weight >= 1)

## Prior reports
GitHub issues/PRs: only #1 (README install, closed). Nothing on any finding -> all NEW.

## Issue drafts
* ISSUE_1.md — #1 recumbent default (HIGH)
* ISSUE_2.md — #2 age truncation, #3 day-730 boundary, #4 age-0 / no-age crash (MEDIUM; one issue, three small fixes)
