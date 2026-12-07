// Loads who-growth-standards 1.0.1 (npm i who-growth-standards@1.0.1), else the audit adapter's pinned copy.
import { createRequire } from 'module';
const require = createRequire(import.meta.url);
let W, pkg;
try { W = require('who-growth-standards'); pkg = require('who-growth-standards/package.json'); }
catch { const base = new URL('../../adapters/js-who-growth-standards/node_modules/who-growth-standards/', import.meta.url).pathname;
        W = require(base + 'dist/index.cjs'); pkg = require(base + 'package.json'); }
if (pkg.version !== '1.0.1') throw new Error('expected who-growth-standards 1.0.1, got ' + pkg.version);
export default W;
