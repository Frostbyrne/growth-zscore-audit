// Evaluate DHIS2 program-rule expressions with the pinned @dhis2/expression-parser, exactly as the
// DHIS2 rule engine does (ExpressionMode.RULE_ENGINE_ACTION). usage: node d2.mjs "<expr>" ["<expr>" ...]
import * as ep from '@dhis2/expression-parser';
import { readFileSync } from 'node:fs';
const { ExpressionJs, ExpressionMode, ExpressionDataJs } = ep;
const ver = JSON.parse(readFileSync(new URL('./node_modules/@dhis2/expression-parser/package.json', import.meta.url))).version;
export function d2(expr) {
  try {
    return new ExpressionJs(expr, ExpressionMode.RULE_ENGINE_ACTION).evaluate(_ => null, new ExpressionDataJs());
  } catch (e) { return 'ERROR: ' + (e && e.message ? e.message : e); }
}
if (process.argv[1] && process.argv[1].endsWith('d2.mjs'))
  for (const e of process.argv.slice(2)) console.log(`@dhis2/expression-parser ${ver}  ${e}  =>  ${d2(e)}`);
