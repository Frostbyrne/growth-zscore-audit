**Title:** Fractional age_days rounded half-to-even (Python round), unlike WHO and the JS build

**File at:** https://github.com/flame-cai/anthro/issues

---

**Version:** anthro 1.1.1, `anthro.py` L259 `round(age_days)`.

Python's `round()` rounds halves to even: 2.5 → 2, 730.5 → 730. WHO rounds halves up. The WHO Anthro manual §3.2.1 p.8 says
"when age is imported as exactly 24 months [730.5 d] the software will derive 731 days"; igrowup SAS uses `round()` and
anthro R uses `round_up`. The JS build uses `Math.round`, which is correct.

**Repro** (`verification/py-anthro/repro_3.py`): age 2.5 d gives WAZ −1.6378 (day 2), while WHO gives −1.6910 (day 3). Age 730.5 d (exactly 24 months) is
treated as day 730, a length-based day.

**Impact:** in a real survey with ages in months, about 1,045 children per indicator (all at 24.0 and 56.0 months) are looked up one
day off, and 13 change stunting category.

**Suggested fix:** `int(math.floor(age_days + 0.5))`.
