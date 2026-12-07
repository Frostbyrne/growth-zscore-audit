// Minimal repros for DHIS2 Capture-app JS rules engine d2:zScoreWFA / d2:zScoreHFA / d2:zScoreWFH.
// Calls the upstream functions directly (capture-app @ 0bfdc5d6, packages/rules-engine 107.9.10).
// Run: node verification/js-dhis2-capture-rules-engine/repro.mjs
// WHO-correct values: reference/.venv/bin/python verification/common/who.py <sex> <age_days> <kg> <cm>
// (printed alongside; computed by reference/who2006.py, WHO 2006 LMS, daily tables, restricted application).
import { getZScoreWFA, getZScoreHFA, getZScoreWFH, COMMIT } from './lib.mjs';
const B = `https://github.com/dhis2/capture-app/blob/${COMMIT}/packages/rules-engine/src/d2Functions/zScoreFunctions.ts`;
const cases = [
  { rc: 'RC1 SD lines rounded to 0.1 kg (WFA/HFA tables)', call: 'd2:zScoreWFA(9, 7.1, "M")', fn: () => getZScoreWFA(9, 7.1, 'M'),
    input: 'boy, 274 days (9 completed months), 7.1 kg', who: -2.057171, src: `${B}#L80 (row 9: -2SD = 7.1; WHO -2SD = 7.145) + #L596-L616`,
    effect: 'underweight (WAZ < -2) -> not underweight; any child whose weight equals a rounded SD line gets exactly -2.00 / -3.00' },
  { rc: 'RC2 completed-month rows, no daily tables', call: 'd2:zScoreWFA(1, 3.7, "M")', fn: () => getZScoreWFA(1, 3.7, 'M'),
    input: 'boy, 60 days (DOB 2026-07-01, visit 2026-08-30; d2:monthsBetween = 1), 3.7 kg', who: -3.119947, src: `${B}#L618-L626`,
    effect: 'severely underweight (< -3) -> normal (-1.40): the child is compared with the 1-month (30-day) reference' },
  { rc: 'RC3 WFL/WFH table chosen by height 87 cm, not age; no 0.7 cm standardisation', call: 'd2:zScoreWFH(77.5, 7.9, "M")', fn: () => getZScoreWFH(77.5, 7.9, 'M'),
    input: 'boy, 761 days (25 months), standing height 77.5 cm, 7.9 kg', who: -3.103935, src: `${B}#L203 (WFL row 77.5 used; rows < 87 come from wfl_boys_z_exp, comment L291-L293)`,
    effect: 'SAM (WHZ < -3) -> MAM: stunted 2-year-old scored on the weight-for-LENGTH table' },
  { rc: 'RC4 height rounded to nearest 0.5 cm, no interpolation', call: 'd2:zScoreWFH(74.3, 7.0, "F")', fn: () => getZScoreWFH(74.3, 7.0, 'F'),
    input: 'girl, 548 days (18 months), length 74.3 cm, 7.0 kg', who: -2.950215, src: `${B}#L638-L646 (Math.round(heightInCm * 2) / 2) and #L197`,
    effect: 'MAM -> SAM (scored at 74.5 cm, 0.2 cm too tall); the error runs in both directions' },
  { rc: 'RC5 beyond +-3 SD returns constant +-3.5', call: 'd2:zScoreWFH(75, 6.6, "M")', fn: () => getZScoreWFH(75, 6.6, 'M'),
    input: 'boy, 396 days, 75.0 cm, 6.6 kg', who: -4.473017, src: `${B}#L599-L600`,
    effect: 'still SAM, but severity is lost (-4.47 reported as -3.5)' },
  { rc: 'RC5 (data-entry error not flaggable)', call: 'd2:zScoreWFH(75, 4.0, "M")', fn: () => getZScoreWFH(75, 4.0, 'M'),
    input: 'boy, 396 days, 75.0 cm, 4.0 kg (implausible; typo for 9.0?)', who: -8.793875, src: `${B}#L599-L600`,
    effect: 'WHO flags |WHZ| > 5 as implausible; the library returns -3.5, indistinguishable from a genuine SAM child' },
  { rc: 'RC6 empty input -> value', call: 'd2:zScoreWFA(12, "", "M")', fn: () => getZScoreWFA(12, '', 'M'),
    input: 'weight missing (rule without d2:hasValue)', who: null, src: `${B}#L599`,
    effect: 'empty weight is scored as SAM-range -3.5 (WHO: no result); empty/unknown sex code -> female table (L1, L620-L624)' },
];
for (const c of cases) {
  let out; try { out = c.fn(); } catch (e) { out = `ERROR ${e.message}`; }
  console.log(`${c.rc}\n  input   : ${c.input}\n  call    : ${c.call}\n  library : ${out}\n  WHO     : ${c.who === null ? 'no result' : c.who.toFixed(2) + ' (exact ' + c.who + ')'}\n  effect  : ${c.effect}\n  source  : ${c.src}\n`);
}
