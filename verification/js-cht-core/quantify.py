#!/usr/bin/env python3
"""Quantify CHT root causes from decompose.js output. usage: quantify.py cht_cases.json cht_survey.json"""
import json, sys
def cls(z):
    if z is None: return None
    return 0 if z < -3 else 1 if z < -2 else 2 if z <= 2 else 3 if z <= 3 else 4
def flips(rows, a, k, filt=lambda o: True):
    n = [o for o in rows if filt(o) and o.get(a) is not None and o['ref'][k] is not None and cls(o[a]) != cls(o['ref'][k])]
    return n
def report(name, rows):
    print(f"===== {name} (n={len(rows)})")
    for k in ('waz', 'haz', 'whz'):
        A, B = 'A_' + k, 'B_' + k
        tot = flips(rows, A, k)
        both = [o for o in rows if o.get(A) is not None and o['ref'][k] is not None]
        print(f"-- {k}: A(as configured) flips vs WHO exact = {len(tot)}; A blank where WHO has value = "
              f"{sum(1 for o in rows if o.get(A) is None and o['ref'][k] is not None)}")
        # z exactly 0 -> blank (XPath wrapper)
        z0 = [o for o in rows if o.get('Araw_' + k) == 0]
        print(f"   RC z==0->blank: {len(z0)} rows; e.g. {[(o['id'], o['age'], o['h'], o['w']) for o in z0[:3]]}")
        # clamp
        cl = [o for o in rows if o.get(B) is not None and o['ref'][k] is not None and abs(o['ref'][k]) > 4]
        mx = max((abs(o[B] - o['ref'][k]) for o in cl), default=0)
        whoflag = {'waz': lambda z: z < -6 or z > 5, 'haz': lambda z: abs(z) > 6, 'whz': lambda z: abs(z) > 5}[k]
        print(f"   RC clamp ±4: {len(cl)} rows |WHO z|>4 (max |Δ| {mx:.2f}); of which WHO-flag-implausible: "
              f"{sum(1 for o in cl if whoflag(o['ref'][k]))} (CHT can never flag them)")
        # algorithm-only residual (config B), restricted to |ref|<=4 and integer age / no measure mismatch handled by tag
        def ok(o):
            t = o['tag'] or ''
            return o.get(B) is not None and o['ref'][k] is not None and abs(o['ref'][k]) <= 4 and not t.startswith(('ht_under9mo','switch','age_half','wl_offgrid','wl_midway')) and 'measure' not in t
        res = [o for o in rows if ok(o)]
        if res:
            worst = max(res, key=lambda o: abs(o[B] - o['ref'][k]))
            big = sum(1 for o in res if abs(o[B] - o['ref'][k]) > 0.05)
            fl = [o for o in res if cls(o[B]) != cls(o['ref'][k])]
            print(f"   RC SD-line interpolation (config B, |WHO z|<=4): n={len(res)} max|Δ|={abs(worst[B]-worst['ref'][k]):.4f} "
                  f"(id {worst['id']} WHO {worst['ref'][k]:.4f} CHT {worst[B]:.4f}); >0.05: {big}; class flips: {len(fl)}; "
                  f"flip ex: {[(o['id'], round(o['ref'][k],4), round(o[B],4)) for o in fl[:4]]}")
        fB = flips(rows, B, k)
        print(f"   config B total flips: {len(fB)}; B blank where WHO has value: {sum(1 for o in rows if o.get(B) is None and o['ref'][k] is not None)}")
        if k == 'whz':
            # tooling: WFL chart for >= 731 d
            old = [o for o in rows if o['age'] is not None and o['age'] >= 730.5]
            ch = [o for o in old if o.get(A) is not None and o['ref'][k] is not None]
            d = [o[A] - o['ref'][k] for o in ch]
            fA = flips(old, A, k)
            sam_missed = [o for o in fA if o['ref'][k] < -3 and o[A] >= -3]
            gam_missed = [o for o in fA if o['ref'][k] < -2 and o[A] >= -2]
            print(f"   RC WFL-chart-for->=2y: rows age>=730.5 with value: {len(ch)}, mean Δ {sum(d)/max(1,len(d)):+.3f}, "
                  f"flips {len(fA)} (WHO SAM -> CHT not SAM: {len(sam_missed)}; WHO <-2 -> CHT >=-2: {len(gam_missed)}); "
                  f"blank because height>110: {sum(1 for o in old if o.get(A) is None and o['ref'][k] is not None)}")
            ex = sorted(sam_missed, key=lambda o: o['ref'][k])[:3]
            print('     ex SAM missed:', [(o['id'], o['age'], o['h'], o['w'], round(o['ref'][k], 3), round(o[A], 3)) for o in ex])
for n, p in zip(('cases', 'survey'), sys.argv[1:3]):
    report(n, json.load(open(p)))
