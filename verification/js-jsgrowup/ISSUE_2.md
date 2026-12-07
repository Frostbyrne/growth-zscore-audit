**Target:** https://github.com/GlobalStrategies/jsgrowup/issues/new

**Title:** Weight-for-length/height issues inherited from pygrowup: table switch above 86 cm, 0.5 cm rounding, adjustHeightData changes the weight, BMI never restricted

**Body:**

jsgrowup 0.8.0 reproduces four behaviours of pygrowup 0.8.x that differ from the WHO method (WHO MGRS Group, *WHO Child Growth Standards: Methods and development*, 2006). We are also reporting them to pygrowup. The WHO values below come from WHO's published LMS tables.

1. **WFL → WFH switch above 86 cm** (https://github.com/GlobalStrategies/jsgrowup/blob/6934bdb17bf2ba03b75206320856786b6269c388/index.js#L91-L104). A child under 24 months must use the WFL table for 45–110 cm (2006 report p. xviii).
   `zscoreForMeasurement('wfl', 9.9, 700/30.4375, 'F', 87.0)` → **−2.14**; WHO **−1.96**. A normal child is classified as moderately wasted.
2. **Length rounded to the nearest 0.5 cm, no interpolation** (https://github.com/GlobalStrategies/jsgrowup/blob/6934bdb17bf2ba03b75206320856786b6269c388/index.js#L55-L63). WHO publishes 0.1 cm tables and interpolates.
   `zscoreForMeasurement('wfl', 7.2, 500/30.4375, 'M', 70.2)` → **−1.96**; WHO **−2.03**. A wasted child is missed. In a 22,756-child survey, 166 children changed category.
3. **`adjustHeightData = true` adds 0.7 to the weight** for wfh (`m += 0.7`, where m is the weight), and wfl subtracts 0.7 from the weight (https://github.com/GlobalStrategies/jsgrowup/blob/6934bdb17bf2ba03b75206320856786b6269c388/index.js#L262-L267). The WHO ±0.7 cm correction applies to the length/height (2006 report §3.1).
   `new Calculator(true, false, data).zscoreForMeasurement('wfh', 10.3, 900/30.4375, 'M', 88.0)` → **−1.53**; WHO **−2.39**.
4. **With `adjustWeightScores = true`, BMI-for-age is not restricted**, and the restriction is decided on the 2-dp-rounded z (https://github.com/GlobalStrategies/jsgrowup/blob/6934bdb17bf2ba03b75206320856786b6269c388/index.js#L298-L315). WHO applies the restricted LMS to BMI-for-age as well (2006 report ch. 7, pp. 302–303).

**Suggested fixes:** choose WFL/WFH by age (< 24 months → WFL) and never switch tables; use the WHO 0.1 cm expanded tables with linear interpolation of L, M and S; apply the 0.7 cm correction to the height (and to lhfa and BMI) using a position argument; include BMI in the restricted calculation and test the unrounded z. Repro scripts: verification/js-jsgrowup/repro_2.mjs in the audit repository.
