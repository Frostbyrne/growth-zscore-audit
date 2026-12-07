Thanks, and thank you for the kind words. We reran the full audit on the PyPI release, rcpchgrowth 4.6.6:

- **Test cases (26,122):** the only cells that changed from 4.6.5 are 8 height-for-age z-scores, all girls aged 1826.5–1827 days. 6 of them, 4 measured standing and 2 with no measuring position recorded, now match WHO exactly (e.g. 87.8 cm at day 1827: −4.5481, was −4.7853). The other 2 are recorded as recumbent length. They differ by 0.147 because the library takes no measuring-position input, which we already list as a design choice. Height-for-age mismatches above 0.05 fell from 1,057 to 1,052. Nothing else changed.
- **Survey file (22,756 children):** identical to 4.6.5.

The audit report now lists this finding as fixed in v4.6.6: https://frostbyrne.github.io/growth-zscore-audit/

---
*AI disclosure: this rerun and comment were prepared with an AI assistant (Claude).*
