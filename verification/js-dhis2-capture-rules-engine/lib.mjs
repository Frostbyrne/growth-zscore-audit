// Loads d2:zScore* from DHIS2 capture-app at a pinned commit, straight from GitHub (sha256-checked).
// Not our adapter: this fetches the upstream file itself and calls its exported functions directly.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath, pathToFileURL } from 'node:url';
export const COMMIT = '0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d'; // capture-app master 2026-12-06, package version 107.9.10
const SHA = '2ccd5b2f0a1504245ab0d11b275bf42a8e7d3693f60c29d502675e2a136481e3';
const URL_ = `https://raw.githubusercontent.com/dhis2/capture-app/${COMMIT}/packages/rules-engine/src/d2Functions/zScoreFunctions.ts`;
const dir = path.join(path.dirname(fileURLToPath(import.meta.url)), 'upstream');
const f = path.join(dir, 'zScoreFunctions.mjs'); // the .ts file has no type annotations; it is valid JS
if (!fs.existsSync(f)) {
  fs.mkdirSync(dir, { recursive: true });
  const r = await fetch(URL_); if (!r.ok) throw new Error(`fetch ${r.status}`);
  fs.writeFileSync(f, Buffer.from(await r.arrayBuffer()));
}
const got = crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
if (got !== SHA) throw new Error(`sha256 mismatch ${got}`);
export const { getZScoreWFA, getZScoreHFA, getZScoreWFH } = await import(pathToFileURL(f).href);
