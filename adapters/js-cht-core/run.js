// Adapter: CHT (Community Health Toolkit) z-score utility, i.e. the XPath function
//   z-score('<chart>', sex, x, y)   used in CHT app forms
const fs = require('fs');
const path = require('path');
const load = require('./load_service');
const [inp, out] = process.argv.slice(2);
console.error = () => {};
const doc = JSON.parse(fs.readFileSync(path.join(__dirname, 'data', 'zscore-charts.json'), 'utf8'));
const lines = fs.readFileSync(inp, 'utf8').split(/\r?\n/).filter(l => l.length);
const hdr = lines[0].split(',');
const rows = lines.slice(1).map(l => { const v = l.split(','); const o = {}; hdr.forEach((h, i) => o[h] = (v[i] ?? '').trim()); return o; });
const num = s => (s === '' || s == null) ? undefined : Number(s);
load(doc).getScoreUtil().then(zscore => {
  // medic-xpath-extensions.js: `if (!result) return ''` -> a z-score of exactly 0 becomes '' in forms. We mirror that.
  const z = (...a) => { try { const r = zscore(...a); return (!r || !Number.isFinite(Number(r))) ? '' : String(r); } catch (e) { return ''; } };
  const o = ['id,waz,haz,whz,baz,hcz,acz,tsz,ssz'];
  for (const r of rows) {
    const sex = r.sex === '1' ? 'male' : r.sex === '2' ? 'female' : undefined;
    const w = num(r.weight_kg), h = num(r.lenhei_cm);
    // CHT forms pass age as an integer number of days (documented example binds age as type="integer";
    // ages come from cht:difference-in-days). Fractional ages (survey: months*30.4375) are converted to whole days
    // with WHO's rule (round half up, AM s3.2.1) so that the key lookup is not fed values a form never produces.
    const d = r.age_days === '' ? undefined : Math.floor(Number(r.age_days) + 0.5);
    o.push([r.id, z('weight-for-age', sex, d, w), z('height-for-age', sex, d, h), z('weight-for-height', sex, h, w), '', '', '', '', ''].join(','));
  }
  fs.writeFileSync(out, o.join('\n') + '\n');
});
