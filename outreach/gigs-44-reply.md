Thank you for the quick fix. We reran the audit against `main` at c3d891fe6fdc64844cb3a36931d68def0e71ceb2, which includes e8ad9e2 and fedbf0a. The setup was the same as before: R 4.4.2, the same adapter, and the same case files. The baseline was fb58fe6.

**1. `lhfa` interpolation across 730/731 d: fixed.**
- `value2zscore(81.3, 730.5, sex = "M", family = "who_gs", acronym = "lhfa")` now returns -1.9075, which matches WHO (it was -2.0179). `gigs_lhaz()` gives the same value.
- 730.49 d now gives the day-730 length value, -2.1285, which also matches WHO.
- Over our full test set, length/height-for-age z-scores at ages strictly between 730 and 731 d now match the reference to within 1e-6:
  - synthetic cases: 168 values differed beyond 1e-6 before, 0 now (166 differed by more than 0.05 before)
  - survey file: 722 differed before, 0 now
  - stunting category changes: 7 → 0 (cases) and 32 → 0 (survey)

**2. WFL/WFH split in `gigs_wlz()` / `classify_wasting()`: fixed.**
- `gigs_wlz(9.9, 85, 730.5, 280, "M")` now returns -2.0771 (WFH), which matches WHO. `classify_wasting()` now gives "wasting" (it was -1.8812 and "not_wasting").
- Running `gigs_wlz()` with `gest_days = 280` over the same files, every z-score at 730 < age < 731 d now matches the reference:
  - mismatches: 89 → 0 (cases) and 719 → 0 (survey)
  - wasting category changes: 12 → 0 and 39 → 0
- One small doc point: the NEWS entry says WFL is used "up to `age_days == 730.5`", but the code and `?gigs_wlz` both use WFH at 730.5 d. The code is the behaviour that matches WHO.

**3. `bfa` at 730 < age < 731 d: still open.**
The issue also covered BMI-for-age. The new `split_age_at_two_years()` is applied only when `acronym == "lhfa"`. WHO's BMI-for-age standard has the same length-to-height step between day 730 and day 731, so BMI-for-age is still interpolated across it:

```r
value2zscore(13.7, 730.5, sex = "M", family = "who_gs", acronym = "bfa")  # -1.9876   WHO (day 731): -2.1090
value2zscore(13.7, 730,   sex = "M", family = "who_gs", acronym = "bfa")  # -1.8650
value2zscore(13.7, 731,   sex = "M", family = "who_gs", acronym = "bfa")  # -2.1090
```

In the rerun this still accounts for 166 cases and 719 survey values off by more than 0.05, with 11 and 26 BMI-for-age category changes. Applying the same split when `acronym == "bfa"` (in both `who_gs_v2z_internal()` and `who_gs_z2v_internal()`) should close it.

**No new discrepancies.** Apart from the 730–731 d window, no z-score changed for any indicator. No value anywhere moved further from the reference.

Thanks again. We'll update the report once `bfa` is settled.

---
*AI disclosure: this rerun and comment were prepared with an AI assistant (Claude). The scripts and outputs are in the audit repository.*
