**Target:** https://github.com/jbaldivieso/pygrowup2/issues/new

**Title:** Age handling: fractional days truncated, day-730 length/height boundary, and `age_in_days=0` / no-age crash

Hi, three small age-handling issues in pygrowup2 1.0.0 (PyPI), found while comparing against WHO's method and the
WHO `anthro` R package. Each has a one-line fix.

**1. Fractional `age_in_days` is truncated, not rounded** (`self.t = int(age_in_days)`, pygrowup.py L50).
WHO rounds age to the nearest day, halves up (WHO Anthro manual §3.2.1 p.8: an age of exactly 24 months = 730.5 days
"will derive 731 days and not 730.5"; the igrowup SAS macro uses `round()`; anthro uses `round_up`). Ages from
`age_in_months * 30.4375` are usually fractional, so this matters for survey data.
```python
o = Observation(sex=Observation.MALE, age_in_days=730.5)   # exactly 24 months
o.t                                    # 730  (WHO: 731)
o.lhfa(Decimal("82.0"), recumbent=False)   # -1.90 ; WHO (day 731, height table): -1.68
Observation(sex=Observation.MALE, age_in_days=19.9297).wfa(Decimal("4.6"))   # 1.08 ; WHO (day 20): 1.00
```
For our 22,756-child survey, rounding instead of truncating changes the stunting status of 116 children
(83 of them recorded at exactly 24 months) and the underweight status of 15. *Fix:* `self.t = int(Decimal(str(age_in_days)).to_integral_value(ROUND_HALF_UP))`.
(`age_in_months` has the same issue at L64.)

**2. The 0.7 cm adjustment switches at day 730, but the length table runs through day 730** (L384/L386,
`self.t >= 365 * 2`). WHO: "the length-based interval ends at 730 days and the height-based interval starts at 731
days" (WHO MGRS Methods and Development 2006, p. xviii and §6.1). At day 730 a recumbent length has 0.7 cm taken off
and a standing height doesn't get +0.7, even though the day-730 row is length-based:
```python
o = Observation(sex=Observation.MALE, age_in_days=730)
o.lhfa(Decimal("82.0"), recumbent=True)    # -2.13 ("stunted"); WHO: -1.90
o.lhfa(Decimal("82.0"), recumbent=False)   # -1.90 ; WHO: -1.67
```
jsgrowup2 fixed this in 1.0.8 (`LENGTH_TO_HEIGHT_TRANSITION_DAY = 731`); the same change would work here.

**3. `age_in_days=0` (and no age at all) raise `TypeError`** (L48 `if age_in_days:` treats 0 as missing, then
L73 `if self.t < 0` compares None). Newborns measured on the day of birth get no z-scores, and the documented
"weight for length/height without an age" use raises too:
```python
Observation(sex=Observation.MALE, age_in_days=0)   # TypeError: '<' not supported between 'NoneType' and 'int'
Observation(sex=Observation.MALE)                  # same
```
*Fix:* `if age_in_days is not None:` (and similarly for `age_in_months`), and `if self.t is not None and self.t < 0:`.
Expected for a day-0 boy, 3.3 kg / 49.9 cm: WAZ -0.10, LAZ 0.01, WFL -0.03.

Reproduction scripts: (links to verification/py-pygrowup2/repro_2.py, repro_3.py, repro_4.py in the audit repo).
