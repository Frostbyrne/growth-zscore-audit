// Shared helper: loads jsgrowup 0.8.0 (npm i jsgrowup@0.8.0; here from the adapter's node_modules)
import { createRequire } from 'module';
import path from 'path';
import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.join(here, '../../adapters/js-jsgrowup/package.json'));
export const grow = require('jsgrowup');
console.log = ((orig) => (...a) => { if (!(typeof a[0] === 'string' && a[0].startsWith('zscore'))) orig(...a); })(console.log);
export async function calculator(adjustHeightData = false, adjustWeightScores = false) {
  const data = await grow.buildTablesObject();
  return new grow.Calculator(adjustHeightData, adjustWeightScores, data);   // demo.js defaults: false, false
}
export function show(label, fn, who, note = '') {
  let v; try { v = fn(); } catch (e) { v = `Error(${e.message})`; }
  console.log(`${label.padEnd(60)} library=${String(v).padStart(8)}  WHO=${who === null ? 'n/a' : who.toFixed(3)}  ${note}`);
}
