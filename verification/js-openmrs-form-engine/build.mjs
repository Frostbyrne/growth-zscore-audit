import * as esbuild from 'esbuild';
import fs from 'node:fs';
const v = process.argv[2];
const stub = new URL('./stubs/empty.js', import.meta.url).pathname;
fs.mkdirSync('build', { recursive: true });
const entry = `build/entry-${v}.ts`;
fs.writeFileSync(entry, `export { CommonExpressionHelpers } from '../pkg/${v}/package/src/utils/common-expression-helpers';
export { loadZScoreReferences } from '../pkg/${v}/package/src/utils/zscore-service';\n`);
await esbuild.build({ entryPoints: [entry], bundle: true, platform: 'node', format: 'cjs', outfile: `build/${v}.cjs`, logLevel: 'error',
  plugins: [{ name: 'stubs', setup(b) { b.onResolve({ filter: /^(@openmrs\/esm-framework|\.\.\/api|\.\.\/validators\/form-validator|\.\/expression-runner|\.\.\/types)$/ }, () => ({ path: stub })); } }] });
