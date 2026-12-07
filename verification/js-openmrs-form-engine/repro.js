// Minimal repros for @openmrs/esm-form-engine-lib z-score helpers, calling the library's own
// CommonExpressionHelpers exactly as a form expression does (helper bound to the current patient).
//
//   ./setup.sh                      # fetch npm tarballs + bundle unmodified sources
//   TZ=UTC node repro.js 5.0.0      # released version (O3 RefApp 3.8.0 ships identical z-score code)
//   TZ=UTC node repro.js 5.0.1-pre.2830   # npm "next" = main with #852 (O3-6083)
//
// WHO-correct values: reference/.venv/bin/python verification/common/who.py <sex> <age_days> <kg> <cm> [l|h]
const path = require('path');
const v = process.argv[2] || '5.0.0';
const { CommonExpressionHelpers, loadZScoreReferences } = require(path.join(__dirname, 'build', `${v}.cjs`));
console.warn = () => {};

// patient object as built by usePatientData(): FHIR birthDate (YYYY-MM-DD) + sex 'M'/'F'
const DAY = 86400000;
function patientAged(days, sex) {
  const today = new Date(); today.setUTCHours(0, 0, 0, 0);
  return { birthDate: new Date(today - days * DAY).toISOString().slice(0, 10), sex };
}
const H = (days, sex) => new CommonExpressionHelpers(null, patientAged(days, sex), [], {});

const cases = [
  // id, description, call, WHO exact z (reference/who2006.py), WHO category
  ['RC1a', 'boy 365 d, length 75.0 cm, 8.3 kg', h => H(365, 'M').calcWeightForHeightZscore(75.0, 8.3), -1.6715, 'normal'],
  ['RC1b', 'boy 365 d, length 75.0 cm, 12.0 kg', h => H(365, 'M').calcWeightForHeightZscore(75.0, 12.0), 2.6999, 'overweight (> +2)'],
  ['RC2a', 'boy 1100 d (3 y), standing height 95.0 cm, 12.0 kg', h => H(1100, 'M').calcWeightForHeightZscore(95.0, 12.0), -2.0215, 'MAM (< -2)'],
  ['RC2b', 'boy 1100 d (3 y), standing height 95.0 cm, 11.1 kg', h => H(1100, 'M').calcWeightForHeightZscore(95.0, 11.1), -3.0553, 'SAM (< -3)'],
  ['RC2c', 'boy 1650 d (4.5 y), standing height 112.0 cm, 19.0 kg', h => H(1650, 'M').calcWeightForHeightZscore(112.0, 19.0), -0.1432, 'normal'],
  ['RC3', 'girl 1840 d (60.4 mo), standing height 100.0 cm, 13.0 kg', h => H(1840, 'F').calcWeightForHeightZscore(100.0, 13.0), -1.7918, 'normal'],
  ['RC4', 'girl measured at 700 d (length 80.0 cm), form entered/edited 60 days later (now 760 d)',
    h => H(760, 'F').calcHeightForAgeZscore(80.0), -1.7389, 'not stunted (WHO at 700 d)'],
];

// RC1 in a real form: Ethiopia EMR "TSFP Register Children 6 to 59 Months" calculateExpression
// (palladium-group/ethiopiaemr-openmrs-content@85b76b2b, TSFP_Register_Children_6_to_59_Months.json l.277), answer labels inlined.
const ETH = "(isEmpty(height) || isEmpty(weight)) ? null : ((calcWeightForHeightZscore(Number(height),Number(weight))) == null || (calcWeightForHeightZscore(Number(height),Number(weight))) === '') ? null : ((calcWeightForHeightZscore(Number(height),Number(weight))) < -3 ? 'Below -3: SAM' : (calcWeightForHeightZscore(Number(height),Number(weight))) < -2 ? '-3 to -2: MAM' : (calcWeightForHeightZscore(Number(height),Number(weight))) <= 1 ? '-2 to +1: Normal' : (calcWeightForHeightZscore(Number(height),Number(weight))) <= 2 ? '+1 to +2: Possible risk of overweight' : (calcWeightForHeightZscore(Number(height),Number(weight))) <= 3 ? '+2 to +3: Overweight' : 'Above +3: Obese')";
function evalForm(helpers, vars) {
  const scope = { ...helpers, isEmpty: (x) => x === null || x === undefined || x === '', ...vars };
  return new Function(...Object.keys(scope), `return ${ETH};`)(...Object.values(scope));
}
cases.push(
  ['RC1d', 'Ethiopia TSFP form, boy 365 d, 75.0 cm, 10.8 kg', h => evalForm(H(365, 'M'), { height: 75.0, weight: 10.8 }), 1.5079, '+1 to +2: Possible risk of overweight'],
  ['RC1e', 'Ethiopia TSFP form, boy 365 d, 75.0 cm, 12.0 kg', h => evalForm(H(365, 'M'), { height: 75.0, weight: 12.0 }), 2.6999, '+2 to +3: Overweight'],
  ['RC1f', 'Ethiopia TSFP form, boy 365 d, 75.0 cm, 12.8 kg', h => evalForm(H(365, 'M'), { height: 75.0, weight: 12.8 }), 3.4450, 'Above +3: Obese'],
);

(async () => {
  await loadZScoreReferences({ pages: [{ x: 'calcWeightForHeightZscore calcHeightForAgeZscore' }] });
  console.log(`@openmrs/esm-form-engine-lib ${v}`);
  for (const [id, d, f, z, cat] of cases) {
    let out; try { out = JSON.stringify(f()); } catch (e) { out = 'throws ' + e.message; }
    console.log(`${id.padEnd(5)} ${d}\n      library -> ${out}   WHO z = ${z === null ? '(see who.py)' : z.toFixed(4)}  [${cat}]`);
  }
})();
