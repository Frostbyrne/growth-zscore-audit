// Adapter: DHIS2 Capture app JS rules engine d2:zScore* (packages/rules-engine/src/d2Functions/zScoreFunctions.ts)
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
// The vendored .ts file contains no type annotations; load it as an ES module unchanged.
const tmp = path.join(here, 'vendor', 'zScoreFunctions.mjs');
fs.copyFileSync(path.join(here, 'vendor', 'zScoreFunctions.ts'), tmp);
const { getZScoreWFA, getZScoreHFA, getZScoreWFH } = await import(pathToFileURL(tmp).href);
const [inp, out] = process.argv.slice(2);
const lines = fs.readFileSync(inp, 'utf8').split(/\r?\n/).filter(l => l.length);
const hdr = lines[0].split(',');
const rows = lines.slice(1).map(l => { const v = l.split(','); const o = {}; hdr.forEach((h, i) => o[h] = (v[i] ?? '').trim()); return o; });
const num = s => (s === '' || s == null) ? null : Number(s);
function call(f, ...a) {
  try { const r = f(...a); if (r === null || r === undefined) return ''; const n = Number(r); return Number.isFinite(n) ? String(n) : ''; }
  catch (e) { return ''; }
}
const o = ['id,waz,haz,whz,baz,hcz,acz,tsz,ssz'];
for (const r of rows) {
  const sex = r.sex === '1' ? 'M' : r.sex === '2' ? 'F' : null;
  const days = num(r.age_days), w = num(r.weight_kg), h = num(r.lenhei_cm);
  const months = days === null ? null : Math.floor(days / 30.4375 + 1e-9); // as d2:monthsBetween (completed months)
  let waz = '', haz = '', whz = '';
  if (sex) {
    if (months !== null && w !== null) waz = call(getZScoreWFA, months, w, sex);
    if (months !== null && h !== null) haz = call(getZScoreHFA, months, h, sex);
    if (h !== null && w !== null) whz = call(getZScoreWFH, h, w, sex);
  }
  o.push([r.id, waz, haz, whz, '', '', '', '', ''].join(','));
}
fs.writeFileSync(out, o.join('\n') + '\n');
