// Adapter: anthro-js 0.0.7 — default export, element-wise, as in README
const anthro_zscores = require('anthro-js').default;
const fs = require('fs');
const [inp, out] = process.argv.slice(2);
console.warn = () => {}; console.error = () => {};
const lines = fs.readFileSync(inp, 'utf8').split(/\r?\n/).filter(l => l.length);
const hdr = lines[0].split(',');
const rows = lines.slice(1).map(l => { const v = l.split(','); const o = {}; hdr.forEach((h, i) => o[h] = (v[i] ?? '').trim()); return o; });
const num = s => (s === '' || s == null) ? undefined : Number(s);
const f = x => (x === undefined || x === null || !Number.isFinite(Number(x))) ? '' : String(x);
const o = ['id,waz,haz,whz,baz,hcz,acz,tsz,ssz'];
for (const r of rows) {
  let z = {};
  try {
    const args = {
      sex: Number(r.sex), age: num(r.age_days), is_age_in_month: false,
      weight: num(r.weight_kg), lenhei: num(r.lenhei_cm), headc: num(r.headc_cm), armc: num(r.muac_cm),
      triskin: num(r.tsf_mm), subskin: num(r.ssf_mm), oedema: r.oedema || 'n',
    };
    if (r.measure !== '') args.measure = r.measure; // blank -> omit -> library imputes
    z = anthro_zscores(args) || {};
  } catch (e) { z = {}; }
  o.push([r.id, f(z.zwei), f(z.zlen), f(z.zwfl), f(z.zbmi), f(z.zhc), f(z.zac), f(z.zts), f(z.zss)].join(','));
}
fs.writeFileSync(out, o.join('\n') + '\n');
