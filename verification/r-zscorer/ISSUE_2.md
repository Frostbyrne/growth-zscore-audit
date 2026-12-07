**Target:** https://github.com/nutriverse/zscorer/issues

**Title:** Standing height just below 65 cm is adjusted twice (+0.7 cm and then the weight-for-height table)

**Versions:** zscorer 0.3.1 (CRAN), R 4.4.2. GitHub main (c9ae0c9) has the same code at R/addWGSR.R L189–L194.

In `getWGSR()` ([R/addWGSR.R L323–L329](https://github.com/cran/zscorer/blob/0.3.1/R/addWGSR.R#L323-L329)) the weight-for-length/height rules are written as consecutive `if` statements:
```r
if(standing == 1 & (index == "wfl" | index == "wfh") & secondPart < 65)  { index = "wfl"; secondPart <- secondPart + 0.7 }
if(standing == 1 & (index == "wfl" | index == "wfh") & secondPart >= 65) { index = "wfh" }
```

Take a standing height of 64.3–64.9 cm:
- The first block adds 0.7 cm, giving 65.0–65.6 cm.
- The second block then tests this modified value, finds it is ≥ 65 cm, and switches to the weight-for-height table.
- In the WHO tables WFH(x) = WFL(x + 0.7), so the 0.7 cm conversion ends up applied twice.

**Repro:**
```r
library(zscorer)  # 0.3.1
getWGSR(sex = 2, firstPart = 6.00, secondPart = 64.4, index = "wfl", standing = 1)  # -2.17
getWGSR(sex = 2, firstPart = 6.00, secondPart = 65.1, index = "wfl", standing = 2)  # -1.91 (expected)
```

**Expected:** −1.91 (−1.9138). A standing height of 64.4 cm under 24 months converts to a length of 65.1 cm, which is scored on weight-for-length (WHO Anthro manual 2011, §3.2.3 pp.8–9). The library's −2.17 would classify this child as moderately wasted.

**Impact:**
- Standing heights of 64.3–64.9 cm come out about 0.25–0.30 z lower, enough to cross −2 or −3.
- For children aged 24 months or more who measure under 65 cm standing, the function also returns a value where WHO gives NA (weight-for-height starts at 65 cm).

**Suggested fix:** use `else if`, or base the decision on the original value before the adjustment, so that only one rule fires.

Thank you for considering this.
