**Target:** https://github.com/spoon-foundation/jsgrowup2/issues/new

**Title:** Fractional ages are floored instead of rounded; WFL/WFH throw for lengths with two decimals

Hi, two smaller issues in jsgrowup2 1.0.8, found while comparing against WHO's method and the WHO `anthro` R package:

**1. Fractional `ageInDays` is floored** (`tableIndex = Math.floor(t.toNumber())`, src/index.ts L125). WHO rounds age
to the nearest day, halves up (WHO Anthro manual §3.2.1 p.8: exactly 24 months = 730.5 days "will derive 731 days";
the igrowup SAS macro uses `round()`; anthro uses `round_up`). Ages computed from months × 30.4375 are usually
fractional.
```js
new Observation(SexSpecification.Male, { ageInDays: 19.9297 }).weightForAge(4.6)   // "1.08"; WHO (day 20): 1.00
```
On a 22,756-child survey, rounding instead of flooring changes the classification of 71 children for stunting, 15 for
underweight and 21 for wasting (after fixing the `recumbent` default, which we report separately). *Fix:*
`Math.floor(t.toNumber() + 0.5)` (and use the same rounded value for the length/height switch).

**2. `weightForLength` / `weightForHeight` throw for lengths with a second decimal.** The lookup uses the length as
an exact key (`parseFloat(t.toFixed(2))`, L128), so 74.25 cm is "not found":
```js
const g = new Observation(SexSpecification.Female, { ageInDays: 400 });
await g.weightForLength(8.0, 74.2);    // "-1.33"
await g.weightForLength(8.0, 74.25);   // Error: t value out of range or not found (74.25)
```
Lengths with two decimals are common when two readings are averaged, and WHO Anthro accepts them (manual §3.2.3
p.8). WHO software interpolates L, M and S linearly between the 0.1 cm rows (igrowup SAS; anthro
`z-score-weight-for-lenhei.R`). Expected for 74.25 cm: -1.35. *Fix:* look up the 0.1 cm rows below and above and
interpolate L, M, S, falling back to the exact row when the length is on the grid.

Reproduction script: (link to verification/js-jsgrowup2/repro_2.mjs in the audit repo).
