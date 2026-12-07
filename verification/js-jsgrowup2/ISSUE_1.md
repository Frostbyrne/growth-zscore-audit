**Target:** https://github.com/spoon-foundation/jsgrowup2/issues/new

**Title:** `lengthOrHeightForAge()` default `recumbent = false` adds 0.7 cm to under-2 lengths, including in the demo

Hi, and thanks for jsgrowup2. While cross-checking WHO growth-standard implementations against WHO's method, we
found that since 1.0.7 the default of `lengthOrHeightForAge(measurement, recumbent = false)` changes the result of
the most common call.

**Version:** jsgrowup2 1.0.8 (npm), Node v22.23.4.

**What happens:** if the caller leaves out `recumbent`, the child is treated as having been measured standing, and
0.7 cm is added for every age < 731 days. The package's demo (`src/demo.ts`) calls it this way:
```js
const obs = new Observation(SexSpecification.Female, { ageInDays: 21 });
await obs.lengthOrHeightForAge(55.1);         // "1.73"
await obs.lengthOrHeightForAge(55.1, true);   // "1.37"
```
**Expected:** 1.37. A 21-day-old is measured lying down. When the position isn't recorded, WHO's tools assume the
position that fits the child's age and don't adjust: WHO Anthro manual §3.2.3 (pp. 8-9) describes the ±0.7 cm
conversion only for a *known* wrong position, the WHO igrowup SAS macro imputes the position from age, and the WHO
`anthro` R package adds nothing when `measure` is missing. Your own test suite does the same
(`src/tests/test.ts`: "If lOrH is not specified, assume appropriate measurement for age").

**Impact:** for a real national survey of 22,756 children (position not recorded), calling
`lengthOrHeightForAge(h)` as in the demo gives a stunting prevalence of 35.2 % instead of 37.6 % (WHO), and 518
children change stunting status. Every child under 2 years is scored about 0.2-0.3 z higher.

**Suggested fix:** make the parameter `recumbent?: boolean`. Treat `undefined` as "position unknown / appropriate
for age" (no adjustment), and adjust only for an explicit `true`/`false`. Callers who pass the flag see no change.
Alternatively, update the demo to pass `true` for children under 2 and document that leaving it out means
"measured standing".

(The same default exists in the Python sibling pygrowup2 1.0.0; we're reporting it there as well.)

Reproduction script: (link to verification/js-jsgrowup2/repro_1.mjs in the audit repo).
