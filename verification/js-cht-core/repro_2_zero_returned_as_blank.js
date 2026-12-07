// RC2: medic-xpath-extensions.js `z-score` returns '' when the computed z-score is falsy (`if (!result)`), so a
// child exactly on the median line (z = 0) gets an empty field, the same as "not computable".
// Chart row: WHO wfa-girls-zscore-expanded-tables.xlsx, Day 9 (SD4neg..SD4) - what the converter produces.
const { zscoreXPath } = require('./cht');
const doc = { _id: 'zscore-charts', charts: [{ id: 'weight-for-age', data: { female: [
  { key: 9, points: [1.769, 2.141, 2.513, 2.932, 3.4, 3.921, 4.5, 5.14, 5.78] }] } }] };
(async () => {
  const z = await zscoreXPath(doc);
  console.log("girl, 9 days, 3.4 kg:");
  console.log("  ZScoreService util ('weight-for-age','female',9,3.4) =", z.raw('weight-for-age', 'female', 9, 3.4));
  console.log("  XPath z-score(...) as seen by the form =", JSON.stringify(z('weight-for-age', 'female', 9, 3.4)));
  console.log("  for comparison 3.41 kg ->", JSON.stringify(z('weight-for-age', 'female', 9, 3.41)));
  console.log("  WHO WAZ = +0.0010 (2 dp: 0.00) - a normal, median-weight child; CHT stores an empty value");
})();
