// who-growth-standards 1.0.1 — fractional ages are interpolated between daily LMS rows (src/lms.ts L108-145).
// WHO looks up the nearest whole day (half up). At 730.5 d (= exactly 24.0 months, what any
// months x 30.4375 conversion yields) the interpolation blends day 730 (LENGTH-based median) with
// day 731 (HEIGHT-based median, 0.7 cm lower): a median that belongs to neither standard.
// Run: node verification/js-who-growth-standards/repro_1.mjs
import W from './_lib.mjs';
const { heightForAge, bmiForAge, bmi } = W;
for (const ageDays of [730, 730.5, 731]) {
  console.log(`girl ${ageDays} d, 79.5 cm: heightForAge z = ${heightForAge(79.5, { sex: 'female', ageDays }).zScore.toFixed(4)}`);
}
console.log('WHO reference at 730.5 d (-> day 731, height table): -1.9306 (normal); library -2.0350 (stunted)');
console.log('boy 730.5 d, 81.1 cm:', heightForAge(81.1, { sex: 'male', ageDays: 730.5 }).zScore.toFixed(4), ' WHO -1.9729');
console.log('girl 730.5 d, 9.9 kg, 79.5 cm BMI-for-age:', bmiForAge(bmi(9.9, 79.5), { sex: 'female', ageDays: 730.5 }).zScore.toFixed(4));
