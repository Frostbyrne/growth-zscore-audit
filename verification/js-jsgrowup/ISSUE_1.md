**Target:** https://github.com/GlobalStrategies/jsgrowup/issues/new

**Title:** All z-scores (including weight-for-length) throw "Invalid age" for infants younger than 1 month

**Body:**

Hello, and thank you for jsgrowup. In jsgrowup 0.8.0, `zscoreForMeasurement` rejects any age whose integer part is 0 (https://github.com/GlobalStrategies/jsgrowup/blob/6934bdb17bf2ba03b75206320856786b6269c388/index.js#L241):

```js
if (!ageInMonths || parseInt(ageInMonths, 10) === 0) { throw new Error('Invalid age'); }
```
So no z-score can be computed for a child aged 0–30 days. This includes weight-for-length, which does not depend on age at all. The WHO Child Growth Standards start at birth (day 0), and the bundled 0–13-week tables have a week-0 row.

**Minimal repro**
```js
const grow = require('jsgrowup');
grow.buildTablesObject().then((data) => {
  const c = new grow.Calculator(false, false, data);
  const age = 10 / 30.4375;                       // 10 days
  try { console.log(c.zscoreForMeasurement(grow.WEIGHT_FOR_AGE, 2.6, age, 'M')); } catch (e) { console.log(e.message); }        // Invalid age
  try { console.log(c.zscoreForMeasurement(grow.WEIGHT_FOR_LENGTH, 2.6, age, 'M', 48)); } catch (e) { console.log(e.message); } // Invalid age
});
```
**Expected** (WHO, boy, 10 days, 2.6 kg, 48 cm lying): WAZ −2.16 (underweight), LAZ −1.91, WLZ −1.43.
**Actual:** `Error: Invalid age` for every indicator.

**Impact:** neonatal screening gets no result, and an app that treats the error as "no data" will silently drop newborns.

**Suggested fix:** check `ageInMonths == null || ageInMonths < 0` instead of `parseInt(...) === 0`, and don't require an age for wfl/wfh. (The same `parseInt(measurement) === 0` check also rejects weights below 1 kg.)
