// Adapter: DHIS2 expression-parser d2:zScoreWFA / d2:zScoreHFA / d2:zScoreWFH
import * as ep from '@dhis2/expression-parser';
import fs from 'node:fs';
const { ExpressionJs, ExpressionMode, ExpressionDataJs } = ep;
const [inp, out] = process.argv.slice(2);

function parseCsv(text) {
  const lines = text.split(/\r?\n/).filter(l => l.length);
  const hdr = lines[0].split(',');
  return lines.slice(1).map(l => { const v = l.split(','); const o = {}; hdr.forEach((h, i) => o[h] = (v[i] ?? '').trim()); return o; });
}
const num = s => (s === '' || s == null) ? null : Number(s);
function evalExpr(e) {
  try {
    const x = new ExpressionJs(e, ExpressionMode.RULE_ENGINE_ACTION);
    const r = x.evaluate(_ => null, new ExpressionDataJs());
    if (r === null || r === undefined) return '';
    const n = Number(r);
    return Number.isFinite(n) ? String(n) : '';
  } catch (err) { return ''; }
}
const rows = parseCsv(fs.readFileSync(inp, 'utf8'));
const outLines = ['id,waz,haz,whz,baz,hcz,acz,tsz,ssz'];
for (const r of rows) {
  // documented: sex string; 'M' is a listed male code, 'F' a listed female code
  const sex = r.sex === '1' ? 'M' : r.sex === '2' ? 'F' : null;
  const days = num(r.age_days), w = num(r.weight_kg), h = num(r.lenhei_cm);
  // documented: whole months, as from d2:monthsBetween(DOB, event_date) (completed months)
  const months = days === null ? null : Math.floor(days / 30.4375 + 1e-9);
  let waz = '', haz = '', whz = '';
  if (sex) {
    if (months !== null && w !== null) waz = evalExpr(`d2:zScoreWFA(${months}, ${w}, '${sex}')`);
    if (months !== null && h !== null) haz = evalExpr(`d2:zScoreHFA(${months}, ${h}, '${sex}')`);
    if (h !== null && w !== null) whz = evalExpr(`d2:zScoreWFH(${h}, ${w}, '${sex}')`);
  }
  outLines.push([r.id, waz, haz, whz, '', '', '', '', ''].join(','));
}
fs.writeFileSync(out, outLines.join('\n') + '\n');
