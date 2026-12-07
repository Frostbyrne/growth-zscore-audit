// Root-cause decomposition on cases.csv / survey.csv. Runs the pinned CHT code with three chart configs:
//  A  "converter": integer days (round half up, as the adapter); charts exactly as cht-core scripts/zscore-table-to-json.js builds them
//     WHO's weight-for-LENGTH table only)  == our adapter
//  B  "two-chart deployer": A plus a WFH chart (WHO weight-for-height 65-120 cm); the form picks WFL if age < 731 d,
//     WFH otherwise, and passes integer days (round half up, as WHO). Remaining error = algorithm only.
// usage: node decompose.js cases.csv ref.csv out.json
const X = require(process.env.XLSX_MOD || '../../adapters/js-cht-core/node_modules/xlsx');
const fs = require('fs'); const path = require('path');
const { zscoreXPath } = require('./cht');
const W = path.join(__dirname, '..', '..', 'reference', 'sources', 'who');
const read = f => X.utils.sheet_to_json(X.readFile(path.join(W, f)).Sheets[X.readFile(path.join(W, f)).SheetNames[0]], { header: 1 }).slice(1).filter(r => r.length >= 13);
const conv = (f) => read(f).map(r => ({ key: Number(r[0]), points: r.slice(4, 13).map(Number) }));
const charts = {
  wfa: { male: conv('wfa-boys-zscore-expanded-tables.xlsx'), female: conv('wfa-girls-zscore-expanded-tables.xlsx') },
  hfa: { male: conv('lhfa-boys-zscore-expanded-tables.xlsx'), female: conv('lhfa-girls-zscore-expanded-tables.xlsx') },
  wfl: { male: conv('wfl-boys-zscore-expanded-table.xlsx'), female: conv('wfl-girls-zscore-expanded-table.xlsx') },
  wfh: { male: conv('wfh-boys-zscore-expanded-tables.xlsx'), female: conv('wfh-girls-zscore-expanded-tables.xlsx') },
};
const doc = { _id: 'zscore-charts', charts: [
  { id: 'weight-for-age', data: charts.wfa }, { id: 'height-for-age', data: charts.hfa },
  { id: 'weight-for-height', data: charts.wfl }, { id: 'wfh-standing', data: charts.wfh }] };
const csv = p => { const L = fs.readFileSync(p, 'utf8').split(/\r?\n/).filter(Boolean); const h = L[0].split(',');
  return L.slice(1).map(l => { const v = l.split(','); const o = {}; h.forEach((k, i) => o[k] = (v[i] ?? '').trim()); return o; }); };
const [cp, rp, op] = process.argv.slice(2);
const cases = csv(cp); const ref = Object.fromEntries(csv(rp).map(r => [r.id, r]));
const num = s => s === '' || s == null ? null : Number(s);
const val = r => (r && r.t === 'num') ? r.v : null;
zscoreXPath(doc).then(z => {
  const out = [];
  for (const c of cases) {
    const sex = c.sex === '1' ? 'male' : c.sex === '2' ? 'female' : null; if (!sex) continue;
    const d = num(c.age_days), w = num(c.weight_kg), h = num(c.lenhei_cm);
    const di = d === null ? null : Math.floor(d + 0.5);
    const o = { id: c.id, tag: c.tag, age: d, h, w, ref: { waz: num(ref[c.id].waz), haz: num(ref[c.id].haz), whz: num(ref[c.id].whz) } };
    if (d !== null && w !== null) { o.A_waz = val(z('weight-for-age', sex, di, w)); o.Araw_waz = z.raw('weight-for-age', sex, di, w); o.B_waz = val(z('weight-for-age', sex, di, w)); }
    if (d !== null && h !== null) { o.A_haz = val(z('height-for-age', sex, di, h)); o.Araw_haz = z.raw('height-for-age', sex, di, h); o.B_haz = val(z('height-for-age', sex, di, h)); }
    if (w !== null && h !== null) { o.A_whz = val(z('weight-for-height', sex, h, w)); o.Araw_whz = z.raw('weight-for-height', sex, h, w);
      o.B_whz = d === null ? null : val(z(di < 731 ? 'weight-for-height' : 'wfh-standing', sex, h, w)); }
    out.push(o);
  }
  fs.writeFileSync(op, JSON.stringify(out));
  console.log('rows', out.length);
});
