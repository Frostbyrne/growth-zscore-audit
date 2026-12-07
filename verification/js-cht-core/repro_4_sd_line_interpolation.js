// RC4 (LOW, by design per medic/cht-core#2915): z is linearly interpolated between the published SD lines
// (3-dp values) of the nearest table row instead of WHO's LMS formula, and the row is the nearest key (no
// interpolation between 0.1 cm rows; ties go to the lower key). Within +-4 SD the error is <= ~0.03 z.
const { zscoreXPath } = require('./cht');
const doc = { _id: 'zscore-charts', charts: [
  // wfa-girls-zscore-expanded-tables.xlsx Day 1522
  { id: 'weight-for-age', data: { female: [{ key: 1522, points: [9.598, 11.081, 12.564, 14.325, 16.433, 18.978, 22.078, 25.897, 29.715] }] } },
  // wfl-boys-zscore-expanded-table.xlsx Length 68.9, 69.0
  { id: 'weight-for-height', data: { male: [
    { key: 68.9, points: [5.938, 6.452, 6.966, 7.537, 8.173, 8.884, 9.681, 10.578, 11.474] },
    { key: 69.0, points: [5.954, 6.47, 6.985, 7.558, 8.196, 8.908, 9.708, 10.607, 11.507] }] } }] };
(async () => {
  const z = await zscoreXPath(doc);
  console.log("girl 1522 d (50 mo), 24.1 kg: CHT WAZ =", z('weight-for-age', 'female', 1522, 24.1).v.toFixed(4), "| WHO 2.5559");
  console.log("boy 300 d, length 68.95 cm, 9.0 kg: CHT WHZ =", z('weight-for-height', 'male', 68.95, 9.0).v.toFixed(4),
    "(row 68.9 used) | WHO 1.1371 (L,M,S interpolated at 68.95)");
})();
