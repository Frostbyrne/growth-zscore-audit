// RC3: findZScore() clamps to [-4, +4] (MINIMUM_Z_SCORE / MAXIMUM_Z_SCORE). Classification at -3/-2/+2/+3 is
// unaffected, but values WHO would flag as biologically implausible (WHZ |z| > 5, HAZ |z| > 6, WAZ < -6 / > 5;
// WHO Anthro manual s3.4.2) can never be recognised: a data-entry error is recorded as an ordinary "-4" SAM child.
// Rows: WHO wfh-boys-zscore-expanded-tables.xlsx Height 90.0; lhfa-boys-zscore-expanded-tables.xlsx Day 1096.
const { zscoreXPath } = require('./cht');
const doc = { _id: 'zscore-charts', charts: [
  { id: 'weight-for-height', data: { male: [{ key: 90.0, points: [9.429, 10.226, 11.022, 11.905, 12.886, 13.98, 15.204, 16.576, 17.949] }] } },
  { id: 'height-for-age', data: { male: [{ key: 1096, points: [81.26, 84.968, 88.675, 92.382, 96.089, 99.796, 103.503, 107.21, 110.917] }] } }] };
(async () => {
  const z = await zscoreXPath(doc);
  console.log("boy 1096 d, 90.0 cm, 8.0 kg: CHT WHZ =", z('weight-for-height', 'male', 90.0, 8.0).v, "| WHO -5.7937 (flag: |WHZ|>5, implausible)");
  console.log("boy 1096 d, 70.0 cm:        CHT HAZ =", z('height-for-age', 'male', 1096, 70.0).v, "| WHO -7.0375 (flag: |HAZ|>6, implausible)");
  console.log("boy 1096 d, 125 cm:         CHT HAZ =", z('height-for-age', 'male', 1096, 125.0).v, "| WHO", ((125 - 96.0889) / (96.0889 * 0.03858)).toFixed(4));
})();
