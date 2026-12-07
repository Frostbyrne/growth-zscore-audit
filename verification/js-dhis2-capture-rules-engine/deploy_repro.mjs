// Same inputs, three engines: (a) web Capture JS engine (what Capture runs on DHIS2 2.41.x, incl. 2.41.11),
// (b) @dhis2/rule-engine 3.8.7 = server-side engine pinned by dhis2-core 2.41.11 (dhis-2/pom.xml),
// (c) @dhis2/rule-engine 3.8.2 = Kotlin engine bundled in Capture 107.8.1, the Capture build shipped with DHIS2 2.42.7 / 2.42.7.1.
// usage: node deploy_repro.mjs <dir containing rule-engine-3.8.7/ and rule-engine-3.8.2/ unpacked npm packages>
// (deploy_repro.sh prepares that directory).
import { getZScoreWFA, getZScoreWFH } from './lib.mjs';
const dir = process.argv[2];
const kt = async v => (await import(`${dir}/rule-engine-${v}/package/expression-parser.mjs`));
const engines = { '3.8.7': await kt('3.8.7'), '3.8.2': await kt('3.8.2') };
const evalK = (m, e) => { try { return m.ExpressionJs ? new m.ExpressionJs(e, m.ExpressionMode.RULE_ENGINE_ACTION).evaluate(_ => null, new m.ExpressionDataJs()) : 'n/a'; } catch (x) { return 'ERR ' + x.message; } };
const rows = [
  ["d2:zScoreWFA(9, 7.1, 'M')", () => getZScoreWFA(9, 7.1, 'M'), -2.06],
  ["d2:zScoreWFH(74.3, 7.0, 'F')", () => getZScoreWFH(74.3, 7.0, 'F'), -2.95],
  ["d2:zScoreWFH(75, 6.6, 'M')", () => getZScoreWFH(75, 6.6, 'M'), -4.47],
  ["d2:zScoreWFH(95.0, 11.6, 'F')", () => getZScoreWFH(95.0, 11.6, 'F'), -2.08],
];
console.log('expression | web Capture JS engine (2.41.x) | server 2.41.11 (rule-engine 3.8.7) | Capture 107.8.1 bundled in 2.42.7 (rule-engine 3.8.2) | WHO (2 dp)');
for (const [e, js, who] of rows) console.log(`${e} | ${js()} | ${evalK(engines['3.8.7'], e)} | ${evalK(engines['3.8.2'], e)} | ${who}`);
