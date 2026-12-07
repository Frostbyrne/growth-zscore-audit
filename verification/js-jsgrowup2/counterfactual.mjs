// Counterfactual runs of jsgrowup2 1.0.8 on survey.csv (run from adapters/js-jsgrowup2 so node resolves 'jsgrowup2').
// default: lengthOrHeightForAge(h) (library default recumbent=false, as in dist/demo.js); ageInDays raw (library floors)
// rec:     lengthOrHeightForAge(h, age < 731)
// rec_rnd: rec + age rounded half-up to whole day before passing
// In all variants the caller picks WFL vs WFH on the age rounded half-up (WHO rule), as the adapter does.
import { Observation, SexSpecification } from 'jsgrowup2';
import fs from 'node:fs';
const [inp, ...variants] = process.argv.slice(2);
const L = fs.readFileSync(inp, 'utf8').trim().split('\n'); const H = L[0].split(',');
const rows = L.slice(1).map(l => Object.fromEntries(l.split(',').map((v, i) => [H[i], v])));
for (const v of (variants.length ? variants : ['default', 'rec', 'rec_rnd'])) {
  const out = ['id,waz,haz,whz'];
  for (const r of rows) {
    let age = Number(r.age_days); if (v === 'rec_rnd') age = Math.floor(age + 0.5);
    const o = new Observation(r.sex === '1' ? SexSpecification.Male : SexSpecification.Female, { ageInDays: age });
    const w = r.weight_kg === '' ? null : Number(r.weight_kg), h = r.lenhei_cm === '' ? null : Number(r.lenhei_cm);
    const z = async f => { try { return await f(); } catch { return ''; } };
    const waz = w === null ? '' : await z(() => o.weightForAge(w));
    const haz = h === null ? '' : await z(() => v === 'default' ? o.lengthOrHeightForAge(h) : o.lengthOrHeightForAge(h, age < 731));
    const whz = (w === null || h === null) ? '' : await z(() => Math.floor(Number(r.age_days) + 0.5) < 731 ? o.weightForLength(w, h) : o.weightForHeight(w, h));
    out.push([r.id, waz, haz, whz].join(','));
  }
  fs.writeFileSync(`/tmp/jg2_${v}.csv`, out.join('\n') + '\n'); console.error('wrote', v);
}
