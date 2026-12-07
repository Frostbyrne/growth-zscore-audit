// jsgrowup 0.8.0 -- inherited from pygrowup (see verification/_shared/pygrowup-family.md):
// PG1 coarse age lookup  (floor(month) of the monthly tables; floor(week) <= 13 weeks)   https://github.com/GlobalStrategies/jsgrowup/blob/6934bdb17bf2ba03b75206320856786b6269c388/index.js#L65-L79
// PG2 WFL->WFH reroute above 86 cm for under-2s                                       https://github.com/GlobalStrategies/jsgrowup/blob/6934bdb17bf2ba03b75206320856786b6269c388/index.js#L91-L104
// PG3 WFL/WFH at nearest 0.5 cm, no interpolation                                     https://github.com/GlobalStrategies/jsgrowup/blob/6934bdb17bf2ba03b75206320856786b6269c388/index.js#L55-L63
// PG4 no 0.7 cm length/height standardisation; adjustHeightData adds 0.7 to the WEIGHT https://github.com/GlobalStrategies/jsgrowup/blob/6934bdb17bf2ba03b75206320856786b6269c388/index.js#L262-L267
// PG5 restricted LMS off by default; when on, not for BMI and decided on the 2-dp z    https://github.com/GlobalStrategies/jsgrowup/blob/6934bdb17bf2ba03b75206320856786b6269c388/index.js#L298-L315
// Run: node verification/js-jsgrowup/repro_2.mjs
import { grow, calculator, show } from './_common.mjs';
const c = await calculator();
const adj = await calculator(true, false);
show('PG1 boy 360 d (11.83 mo), 70.5 cm lying  HAZ', () => c.zscoreForMeasurement(grow.LENGTH_HEIGHT_FOR_AGE, 70.5, 360 / 30.4375, 'M'), -2.1290, '<- WHO stunted');
show('PG2 girl 700 d, 87.0 cm, 9.9 kg  WFL', () => c.zscoreForMeasurement(grow.WEIGHT_FOR_LENGTH, 9.9, 700 / 30.4375, 'F', 87.0), -1.9600, '<- WHO normal');
show('PG3 boy 500 d, 70.2 cm, 7.2 kg  WFL', () => c.zscoreForMeasurement(grow.WEIGHT_FOR_LENGTH, 7.2, 500 / 30.4375, 'M', 70.2), -2.0280, '<- WHO MAM');
show('PG4 boy 400 d, 71.6 cm STANDING  HAZ', () => c.zscoreForMeasurement(grow.LENGTH_HEIGHT_FOR_AGE, 71.6, 400 / 30.4375, 'M'), -1.9650, '<- WHO not stunted');
show('PG4 boy 900 d, 88 cm, 10.3 kg WFH adjustHeightData=true', () => adj.zscoreForMeasurement(grow.WEIGHT_FOR_HEIGHT, 10.3, 900 / 30.4375, 'M', 88.0), -2.3870, '<- +0.7 kg on weight');
show('PG5 boy 600 d, 5.2 kg  WFA (default, unrestricted)', () => c.zscoreForMeasurement(grow.WEIGHT_FOR_AGE, 5.2, 600 / 30.4375, 'M'), -5.9870, '<- < -6 => flagged');
