// anthro-js 0.0.7 — age 0 (day of birth) is treated as "age not provided" (`if (!age && csex)` and
// `age ? ... : undefined`, JS falsiness): no weight-, length-, BMI- or head-circumference-for-age
// z-scores for newborns; only an unadjusted WFL is returned.  src/z-score.ts L215-245, L251-252, L265.
// Run: node verification/js-anthro-js/repro_3.mjs
import { anthro_zscores } from './_lib.mjs';
const z = anthro_zscores({ sex: 1, age: 0, weight: 3.3, lenhei: 50, measure: 'l', headc: 34.5 });
console.log('boy day 0, 3.3 kg, 50 cm, HC 34.5:', { zwei: z.zwei, zlen: z.zlen, zwfl: z.zwfl, zbmi: z.zbmi, zhc: z.zhc });
const z1 = anthro_zscores({ sex: 1, age: 1, weight: 3.3, lenhei: 50, measure: 'l', headc: 34.5 });
console.log('same boy day 1:                   ', { zwei: z1.zwei, zlen: z1.zlen, zwfl: z1.zwfl, zbmi: z1.zbmi, zhc: z1.zhc });
console.log('WHO reference day 0: waz -0.0954 haz 0.0612 whz -0.0945 baz -0.1631 hcz 0.0301');
