// Attribution: run who-growth-standards 1.0.1 with each WHO rule switched on cumulatively.
// usage: node attrib.mjs <cases.csv> <outprefix>   -> <outprefix>_{asis,round,restrict,adjust}.csv
import { createRequire } from 'module';
import fs from 'node:fs';
const require = createRequire(new URL('../../adapters/js-who-growth-standards/', import.meta.url).pathname);
const W = require('who-growth-standards');
const [inp, pre] = process.argv.slice(2);
const lines = fs.readFileSync(inp, 'utf8').split(/\r?\n/).filter(l => l.length);
const hdr = lines[0].split(',');
const rows = lines.slice(1).map(l => { const v = l.split(','); const o = {}; hdr.forEach((h, i) => o[h] = (v[i] ?? '').trim()); return o; });
const num = s => (s === '' || s == null) ? null : Number(s);
const SD = (k, l, m, s) => m * Math.pow(1 + l * s * k, 1 / l);
function zr(ind, sex, y, x, restrict) {
  const t = W.getTable(ind, sex); const { l, m, s } = W.lookupLms(t, x);
  const z = W.lmsToZScore(y, l, m, s);
  if (!restrict || Math.abs(z) <= 3) return z;
  if (z > 3) { const s3 = SD(3, l, m, s); return 3 + (y - s3) / (s3 - SD(2, l, m, s)); }
  const s3 = SD(-3, l, m, s); return -3 + (y - s3) / (SD(-2, l, m, s) - s3);
}
const T = f => { try { const v = f(); return Number.isFinite(v) ? String(v) : ''; } catch { return ''; } };
for (const [name, rnd, restrict, adjust] of [['asis', 0, 0, 0], ['round', 1, 0, 0], ['restrict', 1, 1, 0], ['adjust', 1, 1, 1]]) {
  const o = ['id,waz,haz,whz,baz,hcz,acz,tsz,ssz'];
  for (const r of rows) {
    const sex = r.sex === '1' ? 'male' : r.sex === '2' ? 'female' : null;
    let d = num(r.age_days); const w = num(r.weight_kg); let h = num(r.lenhei_cm); const hc = num(r.headc_cm);
    const dr = d === null ? null : Math.floor(d + 0.5);
    if (rnd && d !== null) d = dr;
    let out = ['', '', '', '', ''];
    if (sex) {
      if (adjust && h !== null && dr !== null) { if (r.measure === 'h' && dr < 731) h = +(h + 0.7).toFixed(4); if (r.measure === 'l' && dr >= 731) h = +(h - 0.7).toFixed(4); }
      if (d !== null && dr <= 1856) {
        if (w !== null) out[0] = T(() => zr('wfa', sex, w, d, restrict));
        if (h !== null) out[1] = T(() => zr('lhfa', sex, h, d, 0));
        if (w !== null && h !== null) out[3] = T(() => zr('bfa', sex, W.bmi(w, h), d, restrict));
        if (hc !== null) out[4] = T(() => zr('hcfa', sex, hc, d, 0));
      }
      if (w !== null && h !== null) {
        const useL = dr !== null ? dr < 731 : (r.measure === 'l' || (r.measure === '' && h < 87));
        out[2] = T(() => zr(useL ? 'wfl' : 'wfh', sex, w, h, restrict));
      }
    }
    o.push([r.id, ...out, '', '', ''].join(','));
  }
  fs.writeFileSync(`${pre}_${name}.csv`, o.join('\n') + '\n');
}
