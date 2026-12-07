// jsgrowup 0.8.0 -- J1 (own): every indicator throws "Invalid age" when parseInt(ageInMonths) === 0,
// i.e. no z-score at all (not even weight-for-length, which does not depend on age) for infants
// younger than 30.44 days. WHO standards start at day 0.
// Run: node verification/js-jsgrowup/repro_1.mjs
// Source: https://github.com/GlobalStrategies/jsgrowup/blob/6934bdb17bf2ba03b75206320856786b6269c388/index.js#L241
import { grow, calculator, show } from './_common.mjs';
const c = await calculator();
const mo = 10 / 30.4375;   // boy, 10 days
show('boy 10 d, 2.6 kg  WFA', () => c.zscoreForMeasurement(grow.WEIGHT_FOR_AGE, 2.6, mo, 'M'), -2.1628, '<- WHO: underweight');
show('boy 10 d, 48.0 cm lying  L/HFA', () => c.zscoreForMeasurement(grow.LENGTH_HEIGHT_FOR_AGE, 48.0, mo, 'M'), -1.9100);
show('boy 10 d, 2.6 kg, 48.0 cm  WFL', () => c.zscoreForMeasurement(grow.WEIGHT_FOR_LENGTH, 2.6, mo, 'M', 48.0), -1.4259);
show('same child, age passed as 1 month (control)', () => c.zscoreForMeasurement(grow.WEIGHT_FOR_LENGTH, 2.6, 1, 'M', 48.0), -1.4259);
