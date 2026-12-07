Target: https://github.com/medic/cht-core/issues/new?template=bug_report.md (label "Type: Bug")

Title: z-score() returns an empty string when the z-score is exactly 0

**Describe the bug**

The `z-score` XPath function treats a result of `0` as "no result":
https://github.com/medic/cht-core/blob/4f275112a5bb045194646ecc6dc9b2748ba26d1e/webapp/src/js/enketo/medic-xpath-extensions.js#L212-L215

```js
const result = zscoreUtil.apply(null, args);
if (!result) {            // 0 is falsy
  return XPR.string('');
}
```

A child whose measurement equals the median (SD0) value of the chart row gets `''` instead of `0`. The form can't tell
this child apart from one whose z-score couldn't be computed (missing input, key outside the table). In XPath, both
`'' < -2` and `'' >= -2` are false, so any "normal" branch based on the value doesn't fire, and the saved report has an
empty z-score.

**To Reproduce**

Chart `weight-for-age`, female, key 9, points `[1.769, 2.141, 2.513, 2.932, 3.4, 3.921, 4.5, 5.14, 5.78]` (WHO WFA
girls, day 9). `z-score('weight-for-age', 'female', 9, 3.4)`:
* ZScoreService util returns `0`
* the XPath function returns `{ t: 'str', v: '' }`
* with 3.41 kg it returns `{ t: 'num', v: 0.0192 }`

WHO value: WAZ = +0.001 (0.00 to 2 dp), a normal child.
Standalone repro: `verification/js-cht-core/repro_2_zero_returned_as_blank.js` (audit repository).

**Expected behavior**

Return `XPR.number(0)`. Only `undefined`/`null` (not computable) should map to `''`, e.g.
`if (result === undefined || result === null) { return XPR.string(''); }`.

**Environment**
- App: webapp (Enketo forms)
- Version: since 3.0.0 (commit 684b9d8f88, 2018); verified on master 4f275112 and 5.3.3

**Additional context**

Rare in practice: it needs a weight or height exactly equal to a 3-decimal median. 0 of 22,756 children in a real
survey hit it. The fix is one line. Found during an independent audit of WHO growth z-score implementations.
