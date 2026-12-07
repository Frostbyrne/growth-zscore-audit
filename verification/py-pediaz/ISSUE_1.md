**Target:** https://github.com/asharifi1983/PediaZ/issues/new

**Title:** Under-5 z-scores: monthly-table interpolation is off for young infants, 60-61 month ages clipped, and age 0 treated as missing

Hello, and thanks for releasing PediaZ. Your README says infants under 24 months and individual z-scores haven't been
compared yet, so here are results from such a comparison. We checked PediaZ v.01 (commit 9a74ace) against WHO's
method (WHO MGRS *Methods and development*, 2006/2007; WHO Anthro and the WHO `anthro` R package, which use the WHO
daily LMS tables). We found three issues for children 0-5 years:

**1. Monthly LMS tables interpolated in age are inaccurate in the first weeks.** WHO's software looks age up in the
*daily* tables (`*_expanded_tables` / anthro), because L, M, S change non-linearly in early infancy. Interpolating
linearly between month 0 and month 1 gives:

| child | PediaZ WFA / HFA / BFA | WHO WFA / HFA / BFA |
|---|---|---|
| girl, 10 d, 3.6 kg, 52.0 cm | 0.11 / 0.72 / -0.34 | 0.33 / 0.61 / 0.00 |
| boy, 7 d, 3.0 kg, 50.0 cm | -1.25 / -0.52 / -1.47 | -1.02 / -0.59 / -1.05 |
| boy, 14 d, 3.0 kg, 50.0 cm | -1.74 / -1.10 / -1.75 | -1.54 / -1.23 / -1.32 |

Across our test cases, the error under 1 month reaches 0.28 for WFA and over 2 for BFA. After about 6 months it is
≤ 0.02. *Suggested fix:* for ages ≤ 1856 days, look up the WHO daily tables (age in days = months × 30.4375, rounded
to the nearest day, as in WHO Anthro manual §3.2.1). You could keep monthly interpolation for the 5-19 y reference.

**2. Ages between 60 and 61 months are clipped to the 60-month row.** WHO computes z-scores up to 60 *completed*
months, i.e. through day 1856 (Anthro manual §3.3.2). `np.clip` on line 265 means 60.0-60.98 months all use the
60-month LMS. Example: girl 1855 days (60.94 months), 100.0 cm: PediaZ HFA -1.98 (not stunted), WHO -2.07 (stunted).
The daily tables from (1) fix this too.

**3. Age 0 is treated as missing.** `prepare()` sets all values ≤ 0 to NaN (line 438), so a newborn measured on the
day of birth gets no z-scores at all. Expected for a boy at 0 days, 3.3 kg, 49.9 cm: WFA -0.10, HFA 0.01, WFL -0.03,
BFA -0.12. *Suggested fix:* only reject negative ages (`num.where(num >= 0)` for `age_months`; keep `> 0` for
weight and height).

Reproduction scripts calling `prepare()`/`compute_indicator()` directly: (link to verification/py-pediaz/ in the
audit repo).
