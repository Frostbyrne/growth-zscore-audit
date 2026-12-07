// anthro-js 0.0.7 — WFL/WFH table chosen from the UNROUNDED age (age_in_days < 731), while the
// length/height adjustment and all age-based rows use Math.round(age). A child entered as exactly
// 24 months (730.5 d, what every "age in months x 30.4375" pipeline produces) is scored on the
// weight-for-LENGTH table although WHO (and anthro R, which this ports) round to day 731 -> WFH.
// src/z-score-weight-for-lenhei.ts L57-70 vs src/z-score-helper.ts adjust_lenhei (Math.round).
// Run: node verification/js-anthro-js/repro_1.mjs
import { anthro_zscores } from './_lib.mjs';
for (const [sex, age, weight, lenhei] of [[2, 730.5, 7.8, 75.6], [1, 730.5, 9.5, 83.3], [1, 731, 9.5, 83.3]]) {
  const z = anthro_zscores({ sex, age, is_age_in_month: false, weight, lenhei });
  console.log(`sex=${sex} age=${age} d w=${weight} lenhei=${lenhei} (measure omitted): zwfl=${z.zwfl}`);
}
// Same child via months:
console.log('girl, age=24 months:', anthro_zscores({ sex: 2, age: 24, is_age_in_month: true, weight: 7.8, lenhei: 75.6 }).zwfl);
console.log('WHO reference (day 731, WFH table): girl 7.8 kg 75.6 cm -> -2.1375 (MAM); boy 9.5 kg 83.3 cm -> -2.1380 (MAM)');
// Library: girl -1.971, boy -1.95 at 730.5 d (both "normal"); boy at 731 d -> -2.138 (correct).
