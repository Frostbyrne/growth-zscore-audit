// Adapter: jsgrowup 0.8.0 (GlobalStrategies) — called as in its demo.js
const grow = require('jsgrowup');
const fs = require('fs');
const [inp, out] = process.argv.slice(2);
const lines = fs.readFileSync(inp, 'utf8').split(/\r?\n/).filter(l => l.length);
const hdr = lines[0].split(',');
const rows = lines.slice(1).map(l => { const v = l.split(','); const o = {}; hdr.forEach((h, i) => o[h] = (v[i] ?? '').trim()); return o; });
const num = s => (s === '' || s == null) ? null : Number(s);
console.log = () => {}; // library prints 'zscore > 3' etc.
grow.buildTablesObject().then((data) => {
  const calc = new grow.Calculator(false, false, data); // demo.js defaults
  const z = (...a) => { try { const r = calc.zscoreForMeasurement(...a); return (r === undefined || r === null || !Number.isFinite(Number(r))) ? '' : String(r); } catch (e) { return ''; } };
  const o = ['id,waz,haz,whz,baz,hcz,acz,tsz,ssz'];
  for (const r of rows) {
    const sex = r.sex === '1' ? 'M' : r.sex === '2' ? 'F' : null;
    const days = num(r.age_days), w = num(r.weight_kg), h = num(r.lenhei_cm), hc = num(r.headc_cm);
    const mo = days === null ? null : days / 30.4375; // library takes (decimal) age in months
    let waz = '', haz = '', whz = '', baz = '', hcz = '';
    if (sex) {
      if (mo !== null && w !== null) waz = z(grow.WEIGHT_FOR_AGE, w, mo, sex);
      if (mo !== null && h !== null) haz = z(grow.LENGTH_HEIGHT_FOR_AGE, h, mo, sex);
      if (mo !== null && hc !== null) hcz = z(grow.HEAD_CIRC_FOR_AGE, hc, mo, sex);
      if (w !== null && h !== null) {
        // pick wfl vs wfh: from measure; blank measure -> by age (< 24 months = WHO rounded day < 731 -> length) ; unknown age -> wfl (library re-routes >86 cm to wfh)
        let ind;
        if (r.measure === 'l') ind = grow.WEIGHT_FOR_LENGTH;
        else if (r.measure === 'h') ind = grow.WEIGHT_FOR_HEIGHT;
        else ind = (days !== null && days / 30.4375 >= 24) ? grow.WEIGHT_FOR_HEIGHT : grow.WEIGHT_FOR_LENGTH;
        whz = z(ind, w, mo === null ? 1 : mo, sex, h); // age is not used for wfl/wfh lookup but must be non-zero
        if (mo !== null) baz = z(grow.BODY_MASS_INDEX_FOR_AGE, w / ((h / 100) ** 2), mo, sex);
      }
    }
    o.push([r.id, waz, haz, whz, baz, hcz, '', '', ''].join(','));
  }
  fs.writeFileSync(out, o.join('\n') + '\n');
});
