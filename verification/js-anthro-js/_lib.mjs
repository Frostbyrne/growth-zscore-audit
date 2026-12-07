// Loads anthro-js 0.0.7 (npm i anthro-js@0.0.7), falling back to the audit adapter's pinned copy.
import { createRequire } from 'module';
const require = createRequire(import.meta.url);
let mod, pkg;
try { mod = require('anthro-js'); pkg = require('anthro-js/package.json'); }
catch { const base = new URL('../../adapters/js-anthro-js/node_modules/anthro-js/', import.meta.url).pathname;
        mod = require(base); pkg = require(base + 'package.json'); }
if (pkg.version !== '0.0.7') throw new Error('expected anthro-js 0.0.7, got ' + pkg.version);
console.info = () => {}; console.warn = () => {};
export const anthro_zscores = mod.default;
