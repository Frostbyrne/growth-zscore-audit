# py-ig-anthro — verification findings

**Library:** Intergrowth_Anthro_AnthroPlus (`IG_Anthro_AP.py`, `run_Anthro()`).
**Source:** https://github.com/mattschoenbauer/Intergrowth_Anthro_AnthroPlus, commit `54c86277a932c76c086249764f9695f00847c158`
(2019-05-31, last commit). No license declared.
**Repo status:** not archived, 1 star, **0 issues ever**, dormant since 2019.
**Reach:** GitHub only, not on PyPI, so reach is small.

## Fairness check
The adapter loads the tool's real `run_Anthro()` from a clone at the pinned commit (`_load.py`) and passes the inputs as the tool
expects. Output is rounded to 2 dp by the tool, so it is compared against the reference run with `--round2`. **No adapter changes.**

Apart from the oedema rows (IG1), the tool matches WHO (2 dp) on **all 22,756 survey children**. It follows WHO more closely than WHO's own
anthro R package: it adds 0.7 cm for standing heights under 9 months and computes up to day 1856.

| # | Root cause | Where | cases / survey impact | Severity |
|---|---|---|---|---|
| IG1 | **Oedema suppresses WHZ and BAZ but not WAZ**: WAZ is computed unconditionally, and only the WFL/BMI block checks `od`. WHO discards weight for oedema (Anthro manual §3.2.2 p.8; SAS l.930–937; anthro R) | [L589–597](https://github.com/mattschoenbauer/Intergrowth_Anthro_AnthroPlus/blob/54c86277a932c76c086249764f9695f00847c158/IG_Anthro_AP.py#L589-L597) vs [L600](https://github.com/mattschoenbauer/Intergrowth_Anthro_AnthroPlus/blob/54c86277a932c76c086249764f9695f00847c158/IG_Anthro_AP.py#L600) | 120 cases, 38 survey children get a WAZ (with a "Subnutricao grave" label) where WHO gives NA | MEDIUM |
| IG2 | Floating-point interpolation bracket `math.floor(length*10 + 1)/10`, transliterated from anthro R (AMBIGUITIES A3): after −0.7 cm, 103.1 → 102.39999999999999 and the 102.5 cm row is used | [L379–381](https://github.com/mattschoenbauer/Intergrowth_Anthro_AnthroPlus/blob/54c86277a932c76c086249764f9695f00847c158/IG_Anthro_AP.py#L379-L381), [L411–413](https://github.com/mattschoenbauer/Intergrowth_Anthro_AnthroPlus/blob/54c86277a932c76c086249764f9695f00847c158/IG_Anthro_AP.py#L411-L413) | 3 cases, Δ ≤ 0.03, 1 SAM/MAM flip exactly at −3.00; survey 0 | LOW (inherited from anthro R) |
| — | No output when age is unknown (the tool requires a birth date); no rejection of zero/negative inputs | design | 288 noage cases; missing:* rows | LOW (design / garbage in) |

## Repros (`adapters/py-ig-anthro/.venv/bin/python verification/py-ig-anthro/repro_N.py`)

| repro | input | tool | WHO |
|---|---|---|---|
| repro_1 (IG1) | boy 400 d, 75 cm lying, 7.0 kg, oedema = y | WAZ −3.13 "Subnutricao grave para a idade"; WHZ/BAZ blank | WAZ/WHZ/BAZ NA |
| repro_2 (IG2) | boy ≥ 731 d, 103.1 cm lying (→ 102.4 cm) | WHZ −3.03 (SAM) | −3.0049 → −3.00 (2 dp) = MAM |

## Prior reports / status
IG1 is **NEW**, with a draft in `ISSUE_1.md`. IG2 is inherited from anthro R.
