// anthro-js 0.0.7 — upper table end-points give no WFL/WFH: at exactly 110.0 cm (WFL) or 120.0 cm (WFH)
// the "upper" bracket row 110.1 / 120.1 does not exist, m/l/s stay undefined, z = NaN -> undefined.
// src/z-score-weight-for-lenhei.ts L53-54, L93-104.  (WHO: both end-points are inside the range.)
// Run: node verification/js-anthro-js/repro_5.mjs
import { anthro_zscores } from './_lib.mjs';
console.log('boy 1655 d, 17.28 kg, 120.0 cm h: zwfl =', anthro_zscores({ sex: 1, age: 1655, weight: 17.28, lenhei: 120.0, measure: 'h' }).zwfl, ' WHO -2.859');
console.log('boy 1655 d, 17.28 kg, 119.9 cm h: zwfl =', anthro_zscores({ sex: 1, age: 1655, weight: 17.28, lenhei: 119.9, measure: 'h' }).zwfl);
