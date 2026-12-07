// Adapter: OpenMRS O3 form engine (@openmrs/esm-form-engine-lib 5.0.0) z-score expression helpers
//   calcWeightForHeightZscore(height, weight), calcHeightForAgeZscore(height), calcBMIForAgeZscore(height, weight)
// These read the patient's birthDate and compute age against *today* (new Date()), so we set
// birthDate = now - age_days for each case, exactly as a form running today would see it.
const fs = require('fs');
const { CommonExpressionHelpers, loadZScoreReferences } = require('./build/bundle.cjs');
const [inp, out] = process.argv.slice(2);
console.warn = () => {};
const lines = fs.readFileSync(inp, 'utf8').split(/\r?\n/).filter(l => l.length);
const hdr = lines[0].split(',');
const rows = lines.slice(1).map(l => { const v = l.split(','); const o = {}; hdr.forEach((h, i) => o[h] = (v[i] ?? '').trim()); return o; });
const num = s => (s === '' || s == null) ? null : Number(s);
const f = x => (x === null || x === undefined || x === '' || !Number.isFinite(Number(x))) ? '' : String(Number(x));
(async () => {
  // the form engine loads tables for helpers mentioned in the form schema
  await loadZScoreReferences({ pages: [{ x: 'calcWeightForHeightZscore calcHeightForAgeZscore calcBMIForAgeZscore' }] });
  const o = ['id,waz,haz,whz,baz,hcz,acz,tsz,ssz'];
  for (const r of rows) {
    const sex = r.sex === '1' ? 'M' : r.sex === '2' ? 'F' : null;
    const d = num(r.age_days), w = num(r.weight_kg), h = num(r.lenhei_cm);
    let haz = '', whz = '', baz = '';
    if (sex && d !== null) {
      const birthDate = new Date(Date.now() - d * 86400000).toISOString();
      const helpers = new CommonExpressionHelpers(null, { birthDate, sex }, [], {});
      const call = (fn) => { try { return f(fn()); } catch (e) { return ''; } };
      if (h !== null) haz = call(() => helpers.calcHeightForAgeZscore(h));
      if (h !== null && w !== null) whz = call(() => helpers.calcWeightForHeightZscore(h, w));
      if (h !== null && w !== null) baz = call(() => helpers.calcBMIForAgeZscore(h, w));
    }
    o.push([r.id, '', haz, whz, baz, '', '', '', ''].join(','));
  }
  fs.writeFileSync(out, o.join('\n') + '\n');
})();
