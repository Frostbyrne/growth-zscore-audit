// Adapter: who-growth-standards 1.0.1 — README quick-start API
import { weightForAge, heightForAge, headCircumferenceForAge, bmiForAge, weightForLength, weightForHeight, bmi } from 'who-growth-standards';
import fs from 'node:fs';
const [inp, out] = process.argv.slice(2);
const lines = fs.readFileSync(inp, 'utf8').split(/\r?\n/).filter(l => l.length);
const hdr = lines[0].split(',');
const rows = lines.slice(1).map(l => { const v = l.split(','); const o = {}; hdr.forEach((h, i) => o[h] = (v[i] ?? '').trim()); return o; });
const num = s => (s === '' || s == null) ? null : Number(s);
const z = f => { try { const r = f(); const n = r && r.zScore; return Number.isFinite(n) ? String(n) : ''; } catch (e) { return ''; } };
const o = ['id,waz,haz,whz,baz,hcz,acz,tsz,ssz'];
for (const r of rows) {
  const sex = r.sex === '1' ? 'male' : r.sex === '2' ? 'female' : null;
  const days = num(r.age_days), w = num(r.weight_kg), h = num(r.lenhei_cm), hc = num(r.headc_cm);
  let waz = '', haz = '', whz = '', baz = '', hcz = '';
  if (sex) {
    const inpt = { sex, ageDays: days };
    if (days !== null) {
      if (w !== null) waz = z(() => weightForAge(w, inpt));
      if (h !== null) haz = z(() => heightForAge(h, inpt));
      if (hc !== null) hcz = z(() => headCircumferenceForAge(hc, inpt));
      if (w !== null && h !== null) baz = z(() => bmiForAge(bmi(w, h), inpt));
    }
    if (w !== null && h !== null) {
      // README: weightForLength "under 2 years, measured lying down", weightForHeight "2 years and over, measured standing".
      // Age decides when known ("2 years" = day 731 after rounding the age to a whole day, half up, as WHO does);
      // age unknown -> measure; both unknown -> 87 cm rule (WHO). [verification 2026-12: was measure-first and
      // unrounded age, which routed 730.5 d (= 24.0 months) to weightForLength — an adapter artefact.]
      const useL = days !== null ? Math.floor(days + 0.5) < 731 : (r.measure === 'l' || (r.measure === '' && h < 87));
      whz = z(() => useL ? weightForLength(w, h, sex) : weightForHeight(w, h, sex));
    }
  }
  o.push([r.id, waz, haz, whz, baz, hcz, '', '', ''].join(','));
}
fs.writeFileSync(out, o.join('\n') + '\n');
