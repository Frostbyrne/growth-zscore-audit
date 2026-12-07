// Adapter: jsgrowup2 1.0.8 (SPOON foundation) — used as in dist/demo.js
import { Observation, SexSpecification } from 'jsgrowup2';
import fs from 'node:fs';
const [inp, out] = process.argv.slice(2);
const lines = fs.readFileSync(inp, 'utf8').split(/\r?\n/).filter(l => l.length);
const hdr = lines[0].split(',');
const rows = lines.slice(1).map(l => { const v = l.split(','); const o = {}; hdr.forEach((h, i) => o[h] = (v[i] ?? '').trim()); return o; });
const num = s => (s === '' || s == null) ? null : Number(s);
const fmt = r => { const n = Number(r); return (r === null || r === undefined || !Number.isFinite(n)) ? '' : String(n); };
async function z(f) { try { return fmt(await f()); } catch (e) { return ''; } }
const o = ['id,waz,haz,whz,baz,hcz,acz,tsz,ssz'];
for (const r of rows) {
  const sex = r.sex === '1' ? SexSpecification.Male : r.sex === '2' ? SexSpecification.Female : null;
  const days = num(r.age_days), w = num(r.weight_kg), h = num(r.lenhei_cm), hc = num(r.headc_cm), mu = num(r.muac_cm);
  const res = { waz: '', haz: '', whz: '', baz: '', hcz: '', acz: '' };
  if (sex) {
    let obs = null;
    if (days !== null) { try { obs = new Observation(sex, { ageInDays: days }); } catch (e) { obs = null; } }
    // WFL/WFH need no age; library still requires an age spec in the constructor -> use a dummy if age unknown
    let obsNoAge = obs;
    if (!obsNoAge) { try { obsNoAge = new Observation(sex, { ageInDays: 0 }); } catch (e) {} }
    if (obs) {
      if (w !== null) res.waz = await z(() => obs.weightForAge(w));
      if (h !== null) res.haz = await z(() => (r.measure === '' ? obs.lengthOrHeightForAge(h) : obs.lengthOrHeightForAge(h, r.measure === 'l')));
      if (hc !== null) res.hcz = await z(() => obs.headCircumferenceForAge(hc));
      if (mu !== null) res.acz = await z(() => obs.armCircumferenceForAge(mu));
      if (w !== null && h !== null) res.baz = await z(() => obs.bmiForAge(w / ((h / 100) ** 2)));
    }
    if (w !== null && h !== null && obsNoAge) {
      // Table choice (library has none; its JSDoc says WFL "birth to 2 years", WFH "2 to 5 years"):
      // age known -> by age (< 731 d -> length table); age unknown -> measure; blank -> WHO 87 cm rule.
      const useL = days !== null ? Math.floor(days + 0.5) < 731 : (r.measure === 'l' || (r.measure === '' && h < 87));
      res.whz = await z(() => useL ? obsNoAge.weightForLength(w, h) : obsNoAge.weightForHeight(w, h));
    }
  }
  o.push([r.id, res.waz, res.haz, res.whz, res.baz, res.hcz, res.acz, '', ''].join(','));
}
fs.writeFileSync(out, o.join('\n') + '\n');
