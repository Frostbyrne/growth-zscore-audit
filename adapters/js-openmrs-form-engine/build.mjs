import * as esbuild from 'esbuild';
const stub = new URL('./stubs/empty.js', import.meta.url).pathname;
await esbuild.build({
  entryPoints: ['entry.ts'], bundle: true, platform: 'node', format: 'cjs', outfile: 'build/bundle.cjs', logLevel: 'error',
  plugins: [{ name: 'stubs', setup(b) {
    b.onResolve({ filter: /^(@openmrs\/esm-framework|\.\.\/api|\.\.\/validators\/form-validator|\.\/expression-runner|\.\.\/types)$/ }, () => ({ path: stub }));
  } }],
});
