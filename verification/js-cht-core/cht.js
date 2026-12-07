// Minimal loader for the *unmodified* pinned cht-core sources in ./upstream (run ./fetch_upstream.sh first).
// z-score.service.ts is Angular/TypeScript: we strip only TS-only syntax (imports, decorator, access modifiers,
// one type annotation) and evaluate the class; algorithm bodies are untouched. medic-xpath-extensions.js is plain
// CommonJS and is required as-is. zscoreXPath(...) is exactly what an Enketo form's `z-score(...)` calls.
const fs = require('fs');
const path = require('path');
function loadService(chartsDoc) {
  let src = fs.readFileSync(path.join(__dirname, 'upstream', 'z-score.service.ts'), 'utf8');
  src = src.replace(/^import .*$/mg, '')
    .replace(/@Injectable\(\{[\s\S]*?\}\)\s*/, '')
    .replace(/export class/, 'class')
    .replace(/private readonly CONFIGURATION_DOC_ID = DOC_IDS\.ZSCORE_CHARTS;/, "CONFIGURATION_DOC_ID = 'zscore-charts';")
    .replace(/private readonly (\w+)/g, '$1')
    .replace(/private tables;/, 'tables;')
    .replace(/constructor\(\s*private changesService:ChangesService,\s*private dbService:DbService,\s*\)\s*\{/,
             'constructor(changesService, dbService) { this.changesService = changesService; this.dbService = dbService;')
    .replace(/private (\w+\()/g, '$1')
    .replace(/const current:any =/, 'const current =');
  const ZScoreService = new Function(src + '\nreturn ZScoreService;')();
  const db = { get: () => ({ allDocs: async () => ({ rows: [{ doc: chartsDoc }] }) }) };
  return new ZScoreService({ subscribe() {} }, db);
}
async function zscoreXPath(chartsDoc) {
  const util = await loadService(chartsDoc).getScoreUtil();
  const ext = require('./upstream/medic-xpath-extensions.js');
  ext.init(util, null, null, null);
  const xp = ext.func['z-score'];
  // XPath args arrive as typed objects {t, v}; result is {t:'num'|'str', v}
  const fn = (chart, sex, x, y) => xp({ t: 'str', v: chart }, { t: 'str', v: sex }, { t: 'num', v: x }, { t: 'num', v: y });
  fn.raw = util; // the service's (tableId, sex, x, y) function, before the XPath wrapper
  return fn;
}
module.exports = { loadService, zscoreXPath };
