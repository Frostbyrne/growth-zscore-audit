**Target:** https://github.com/e-baumer/zscores/issues/new

**Title:** Weight-for-length/height: 0.5 cm nearest row, no range check, and no restricted LMS beyond ±3 SD

**Body:**

Hello, and thank you for publishing this calculator. Comparing it (commit c3462a5) with the WHO Child Growth Standards method (WHO MGRS Group, *Methods and development*, 2006), we found three differences that change results for realistic inputs. The WHO values below come from WHO's published LMS tables.

1. **Nearest 0.5 cm row, no interpolation** (https://github.com/e-baumer/zscores/blob/c3462a5e4d8bbc93b94ec3b75bc16b20ba7dc503/zscore_finder.py#L84-L92). WHO publishes WFL/WFH LMS in 0.1 cm steps ("expanded tables"), and WHO software interpolates between rows.
   `z_score(gender=1, measure='wfl', weight=7.2, length=70.2)` → **−1.96**; WHO **−2.03** (moderate wasting missed). In a real survey of 22,756 children, 166 changed wasting/overweight category.
2. **No range check.** WFL is defined for 45–110 cm and WFH for 65–120 cm (2006 report p. xviii). Values outside are scored on the first or last row.
   `z_score(gender=1, measure='wfl', weight=1.9, length=44.0)` → **−2.85** (WHO: not defined). `z_score(gender=1, measure='wfh', weight=25, height=130)` → **1.16** (WHO: not defined).
3. **No restricted application of the LMS method beyond ±3 SD** for weight-based indicators (2006 report ch. 7, pp. 302–303) (https://github.com/e-baumer/zscores/blob/c3462a5e4d8bbc93b94ec3b75bc16b20ba7dc503/zscore_finder.py#L67-L82).
   `z_score(gender=1, measure='wfa', weight=5.2, age=19)` → **−6.79**; WHO **−5.99**. Below −6 the standard WHO plausibility flag drops the child from analysis.

**Suggested fixes:** use the 0.1 cm tables and interpolate L, M and S linearly; raise an error outside 45–110 / 65–120 cm; apply z* = 3 + (y − SD3)/(SD3 − SD2) for z > 3 and −3 + (y − SD3neg)/(SD2neg − SD3neg) for z < −3 to wfa, wfl and wfh. (Also note that `gender` values other than 1, e.g. `'M'`, are silently treated as girls.)
