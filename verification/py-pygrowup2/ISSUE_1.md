**Target:** https://github.com/jbaldivieso/pygrowup2/issues/new

**Title:** `lhfa()` default `recumbent=False` adds +0.7 cm to every under-2 length passed without the flag (README example included)

Hi, and thanks for maintaining pygrowup2. While cross-checking several WHO growth-standard implementations against
WHO's published method, we found that the default of `lhfa(measurement, recumbent=False, auto_adjust=True)` changes
results for the most common call pattern.

**Version:** pygrowup2 1.0.0 (PyPI), Python 3.14.

**What happens:** since commit 45a587b (released in 1.0.0), `lhfa()` adds 0.7 cm when `t < 730` and
`recumbent` is false. Because `recumbent` defaults to `False`, any caller who doesn't pass the flag is treated as
having measured an infant standing. The README's own example does this:

```python
from decimal import Decimal
from pygrowup import Observation
obs = Observation(sex=Observation.MALE, age_in_days=13*30)
obs.length_or_height_for_age(Decimal('77'))          # -> 0.41
obs.lhfa(Decimal('77'), recumbent=True)               # -> 0.12
```

**Expected:** 0.12. Children under 24 months are normally measured lying down. When the position isn't recorded,
WHO's tools assume the position that fits the child's age and don't adjust: WHO Anthro manual §3.2.3 (pp. 8-9)
describes the ±0.7 cm conversion only for a *known* wrong position, the WHO igrowup SAS macro imputes the position
from age and adjusts nothing, and the WHO `anthro` R package (`adjust_lenhei`) adds nothing when `measure` is
missing. (The jsgrowup2 test suite makes the same assumption, src/tests/test.ts: "If lOrH is not specified, assume appropriate
measurement for age".)

**Impact:** for a real national survey of 22,756 children where position was not recorded, calling `lhfa(h)` as in
the README gives a stunting prevalence of 35.4 % instead of 37.6 % (WHO Anthro/anthro), and 548 children change
stunting status. Every child under 2 years is scored about 0.2-0.3 z higher.

**Suggested fix (any of):**
1. make the default `recumbent=None`, meaning "position unknown / appropriate for age", and adjust only when the
   caller passes an explicit `True`/`False`; or
2. keep the signature but update the README example to pass `recumbent=True` for children under 2, and document
   that leaving it out means "measured standing".

Option 1 matches WHO software and keeps explicit callers unchanged.

Reproduction script and the comparison data: (link to verification/py-pygrowup2/repro_1.py in the audit repo).
