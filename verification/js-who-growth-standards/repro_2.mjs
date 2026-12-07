// who-growth-standards 1.0.1 — no WHO "restricted application" beyond +/-3 SD for weight-based indicators
// (lmsToZScore, src/lms.ts L17-22, used for every indicator via evaluate(), src/index.ts L73-93).
// WHO TR1 ch.7 pp.302-303: for WFA, WFL/WFH and BMIFA, z beyond +/-3 is computed linearly from the SD3/SD2 distance.
// Run: node verification/js-who-growth-standards/repro_2.mjs
import W from './_lib.mjs';
const r1 = W.weightForHeight(6.4, 74.5, 'male');
console.log('boy 791 d, 6.4 kg, 74.5 cm: weightForHeight z =', r1.zScore.toFixed(4), ' WHO -4.8491 (inside WHO flag limit |z|<=5; library value would be flagged & dropped)');
const r2 = W.weightForLength(4.7, 66.2, 'female');
console.log('girl 365 d, 4.7 kg, 66.2 cm: weightForLength z =', r2.zScore.toFixed(4), ' WHO -4.9569');
const r3 = W.weightForAge(9.5, { sex: 'female', ageDays: 50 });
console.log('girl 50 d, 9.5 kg: weightForAge z =', r3.zScore.toFixed(4), ' WHO +5.8262');
