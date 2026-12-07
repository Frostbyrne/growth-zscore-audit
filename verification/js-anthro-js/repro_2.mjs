// anthro-js 0.0.7 — any z-score that rounds to 0.000 is returned as undefined (missing).
// flag_zscore(): `if (!valid_zscore || !zscore) return { z: undefined }` — 0 is falsy in JS.
// src/z-score-helper.ts (flag_zscore), also used by weight-for-lenhei.
// Run: node verification/js-anthro-js/repro_2.mjs
import { anthro_zscores } from './_lib.mjs';
const z = anthro_zscores({ sex: 1, age: 913.125, weight: 13.3, lenhei: 92.0 });
console.log('boy 913.125 d (30 mo), 13.3 kg: zwei =', z.zwei, '(expected 0.000; WHO reference +0.00045)');
const z2 = anthro_zscores({ sex: 1, age: 913.125, weight: 13.4, lenhei: 92.0 });
console.log('same boy, 13.4 kg:            zwei =', z2.zwei);
