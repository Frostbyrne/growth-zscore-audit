// Self-check: reproduce cht-core's own e2e expectations (tests/e2e/default/enketo/submit-z-score-form.wdio-spec.js)
const load = require('./load_service');
const charts = [
 { id: 'weight-for-age', data: { male: [ { key: 0, points: [1.701,2.08,2.459,2.881,3.346,3.859,4.419,5.031,5.642] }, { key: 1, points: [1.692,2.065,2.437,2.854,3.317,3.83,4.394,5.013,5.633] }, { key: 2, points: [1.707,2.08,2.454,2.872,3.337,3.852,4.421,5.045,5.669] } ],
   female: [ { key: 0, points: [1.671,2.033,2.395,2.794,3.232,3.711,4.23,4.793,5.356] }, { key: 1, points: [1.635,1.994,2.352,2.752,3.196,3.685,4.222,4.81,5.398] }, { key: 2, points: [1.643,2.002,2.362,2.764,3.21,3.704,4.249,4.846,5.443] } ] } },
 { id: 'height-for-age', data: { female: [ { key: 0, points: [41.697,43.56,45.422,47.285,49.148,51.01,52.873,54.736,56.598] } ], male: [] } },
];
load({ charts }).getScoreUtil().then(z => {
  const a = z('weight-for-age', 'female', 0, 2), b = z('height-for-age', 'female', 0, 45);
  console.log(a, b);
  if (String(a) !== '-3.091160220994475' || String(b) !== '-2.226638023630504') { console.error('E2E MISMATCH'); process.exit(1); }
  console.log('e2e expectations reproduced');
});
