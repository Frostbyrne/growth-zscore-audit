// jsgrowup2 1.0.8 — (a) fractional ageInDays is floored (Math.floor) instead of rounded to the nearest day
// (WHO: 730.5 d -> day 731); (b) weightForLength/weightForHeight look the length up as an exact table key
// parseFloat(length.toFixed(2)); any length with a second decimal (e.g. the mean of two readings, 74.25 cm)
// is "not found" and throws, instead of interpolating between the 0.1 cm rows.
//   node verification/js-jsgrowup2/repro_2.mjs
import { createRequire } from 'node:module';
import path from 'node:path';
const base = path.resolve(process.env.JSG2_DIR ?? 'adapters/js-jsgrowup2/node_modules/jsgrowup2');
const pkg = createRequire(import.meta.url)(path.join(base, 'package.json'));
if (pkg.version !== '1.0.8') throw new Error('expected jsgrowup2 1.0.8, got ' + pkg.version);
const { Observation, SexSpecification } = await import(path.join(base, 'dist/index.mjs'));

const a = new Observation(SexSpecification.Male, { ageInDays: 19.9297 });
console.log('(a) boy 19.9297 d, 4.6 kg  weightForAge :', await a.weightForAge(4.6), ' WHO (day 20): 1.00');
const g = new Observation(SexSpecification.Female, { ageInDays: 400 });
for (const L of [74.2, 74.25, 74.3]) {
  try { console.log(`(b) girl 400 d, 8.0 kg, ${L} cm weightForLength:`, await g.weightForLength(8.0, L)); }
  catch (e) { console.log(`(b) girl 400 d, 8.0 kg, ${L} cm weightForLength: ERROR`, e.message); }
}
console.log('    WHO (reference): 74.25 cm -> WFL -1.35 (interpolated)');
