// who-growth-standards 1.0.1 — no length/height (0.7 cm) standardisation and no measuring-position input
// (heightForAge / weightForLength / bmi take the value "at face value", README "Scope and limits").
// WHO (Anthro manual §3.2.3; TR1 §3.1): under 731 d a standing height gets +0.7 cm; from 731 d a lying length -0.7 cm.
// Documented design limitation, shown here for completeness.
// Run: node verification/js-who-growth-standards/repro_3.mjs
import W from './_lib.mjs';
console.log('boy 400 d measured STANDING 71.6 cm: heightForAge z =', W.heightForAge(71.6, { sex: 'male', ageDays: 400 }).zScore.toFixed(4),
  ' WHO (as 72.3 cm length): -1.9648 (normal; library says stunted)');
