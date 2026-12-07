// Loads the vendored, unmodified cht-core webapp/src/ts/services/z-score.service.ts and turns it into plain JS
// by mechanically removing TypeScript-only syntax (imports, decorator, access modifiers, type annotations).
// The algorithm bodies are untouched.
const fs = require('fs');
const path = require('path');
module.exports = function loadZScoreService(chartsDoc) {
  let src = fs.readFileSync(path.join(__dirname, 'vendor', 'z-score.service.ts'), 'utf8');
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
  const factory = new Function(src + '\nreturn ZScoreService;');
  const ZScoreService = factory();
  const changes = { subscribe() {} };
  const db = { get: () => ({ allDocs: async () => ({ rows: [{ doc: chartsDoc }] }) }) };
  return new ZScoreService(changes, db);
};
