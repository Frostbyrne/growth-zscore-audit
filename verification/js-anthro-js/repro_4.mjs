// anthro-js 0.0.7 — when age is unknown, the `measure` argument is discarded (`lenhei_unit: undefined`
// in the age-missing branch) and the table is always chosen by the 87 cm rule. WHO (Anthro manual
// §3.2.3 / §1.1, igrowup SAS, anthro R): age unknown -> measure l => WFL, h => WFH; the 87 cm rule
// only when measure is ALSO unknown.  src/z-score.ts L215-245 (L239).
// Run: node verification/js-anthro-js/repro_4.mjs
import { anthro_zscores } from './_lib.mjs';
console.log('boy, age unknown, 8.9 kg, 80 cm STANDING: zwfl =', anthro_zscores({ sex: 1, weight: 8.9, lenhei: 80, measure: 'h' }).zwfl,
  ' WHO (WFH table): -2.1462 = MAM');
console.log('boy, age unknown, 12.0 kg, 90 cm LYING:   zwfl =', anthro_zscores({ sex: 1, weight: 12.0, lenhei: 90, measure: 'l' }).zwfl,
  ' WHO (WFL table): -0.7330');
// Library: -1.985 ("normal") and -0.898 (WFH used for a lying measurement).
