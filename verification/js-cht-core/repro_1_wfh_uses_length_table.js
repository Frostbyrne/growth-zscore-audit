// RC1: the `weight-for-height` chart produced by cht-core's own converter (scripts/zscore-table-to-json.js, linked
// from the CHT docs) is WHO's weight-for-LENGTH table (45-110 cm). CHT's z-score() has only one x argument, so it
// cannot switch to WHO's weight-for-height table (65-120 cm) at 2 years. A child >= 2 y measured standing is scored
// as if the standing height were a recumbent length (WHO WFH(h) == WFL(h + 0.7) exactly, so this is equivalent to
// omitting the 0.7 cm standardisation), and children taller than 110 cm get no result at all.
// Chart rows below are copied verbatim from WHO's expanded tables (wfl-boys-zscore-expanded-table.xlsx, rows 89.9-90.1 and 110.0;
// columns SD4neg..SD4), i.e. exactly what the converter puts in the doc.
const { zscoreXPath } = require('./cht');
const doc = { _id: 'zscore-charts', charts: [{ id: 'weight-for-height', data: { male: [
  { key: 89.9, points: [9.287, 10.073, 10.858, 11.729, 12.697, 13.776, 14.984, 16.338, 17.693] },
  { key: 90.0, points: [9.305, 10.092, 10.879, 11.751, 12.721, 13.802, 15.011, 16.368, 17.725] },
  { key: 90.1, points: [9.323, 10.111, 10.899, 11.773, 12.745, 13.827, 15.039, 16.398, 17.757] },
  { key: 110.0, points: [13.007, 14.211, 15.414, 16.760, 18.269, 19.968, 21.888, 24.066, 26.244] },
] } },
  // what a correct config would add: WHO weight-for-height table (wfh-boys-zscore-expanded-tables.xlsx, row 90.0)
  { id: 'weight-for-height-standing', data: { male: [
  { key: 90.0, points: [9.429, 10.226, 11.022, 11.905, 12.886, 13.980, 15.204, 16.576, 17.949] }] } }] };
(async () => {
  const z = await zscoreXPath(doc);
  const show = (h, w, who) => console.log(`boy 36 months (1096 d), standing height ${h} cm, weight ${w} kg:` +
    ` CHT z-score('weight-for-height','male',${h},${w}) = ${JSON.stringify(z('weight-for-height', 'male', h, w))}` +
    `  | WHO WHZ (weight-for-height table) = ${who}`);
  show(90.0, 10.1, '-3.1576 (SAM)            -> CHT -2.99 = MAM: SAM child not referred for therapeutic feeding');
  show(90.0, 11.0, '-2.0265 (MAM, GAM)       -> CHT -1.86 = normal: wasted child missed');
  show(112.0, 15.0, '-2.9167 (MAM)            -> CHT: no result (> 110 cm)');
  console.log('same algorithm with the WHO weight-for-height row instead:',
    z('weight-for-height-standing', 'male', 90.0, 10.1).v.toFixed(4), z('weight-for-height-standing', 'male', 90.0, 11.0).v.toFixed(4),
    '(WHO -3.1576, -2.0265) -> the error is in the chart, not in the interpolation');
})();
