Thank you for the quick fix and the regression test. We checked #137 on `live` at its merge commit, 95f317894d9c9631758dab7fffb22df56173cb1a, installed from git into a clean environment.

- `who_children.json`, female height, `decimal_age` 5.0021: the row is now `L 1.0, M 109.4362, S 0.04347`. That matches the WHO girls' length/height-for-age table for day 1827. The male row is unchanged at `M 109.9773, S 0.04214`.
- For a girl measuring 100.0 cm at 1826, 1827 and 1828 days, `Measurement(..., reference='who')` returns −1.9807, **−1.9836** and −1.9869. The day-1827 value was −2.1529 and now equals WHO's −1.9836.

- We also reran our audit adapter on the 860 test cases aged 1800–1856 days. The six girls' height-for-age values at day 1827 that differed before now match the WHO reference to floating-point precision. No other indicator or age changed.

We'll mark this as fixed in the audit report and note that it will ship in the next release after 4.6.5. PyPI is still on 4.6.5 as of today. Thanks again.

---
*AI disclosure: this check and comment were prepared with an AI assistant (Claude).*
