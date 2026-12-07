// jsgrowup2 1.0.8 — lengthOrHeightForAge(measurement, recumbent = false): the default assumes a standing
// height, so a length passed without the flag for a child < 731 d gets +0.7 cm. The package's own demo
// (dist/demo.js, src/demo.ts) does exactly that for a 21-day-old girl.
// Run from the repo root (uses adapters/js-jsgrowup2/node_modules/jsgrowup2, or set JSG2_DIR):
//   node verification/js-jsgrowup2/repro_1.mjs
import { createRequire } from 'node:module';
import path from 'node:path';
const base = path.resolve(process.env.JSG2_DIR ?? 'adapters/js-jsgrowup2/node_modules/jsgrowup2');
const pkg = createRequire(import.meta.url)(path.join(base, 'package.json'));
if (pkg.version !== '1.0.8') throw new Error('expected jsgrowup2 1.0.8, got ' + pkg.version);
const { Observation, SexSpecification } = await import(path.join(base, 'dist/index.mjs'));

const obs = new Observation(SexSpecification.Female, { ageInDays: 21 });   // demo.js inputs
console.log('demo call   lengthOrHeightForAge(55.1)       :', await obs.lengthOrHeightForAge(55.1));
console.log('explicit    lengthOrHeightForAge(55.1, true) :', await obs.lengthOrHeightForAge(55.1, true));
const boy = new Observation(SexSpecification.Male, { ageInDays: 390 });
console.log('boy 390 d 77 cm, no flag                     :', await boy.lengthOrHeightForAge(77));
console.log('WHO (reference, position unknown or lying): girl 21 d 55.1 cm -> 1.37; boy 390 d 77 cm -> 0.12');
