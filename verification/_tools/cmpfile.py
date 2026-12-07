#!/usr/bin/env python3
"""cmpfile.py CASES.csv REF.csv IMPL.csv [tol]  -> per indicator: n, n|d|>tol, max|d|, implNA, extra, flips (compare.py cuts)
   plus survey-style prevalence flips at -2/-3 (whz,waz,haz)."""
import csv, sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'analysis'))
from compare import category
cp, rp, ip = sys.argv[1:4]; tol = float(sys.argv[4]) if len(sys.argv) > 4 else 1e-9
L = lambda p: {r['id']: r for r in csv.DictReader(open(p))}
def f(s):
    try:
        v = float(s); return v if math.isfinite(v) else None
    except: return None
C, R, I = L(cp), L(rp), L(ip)
for k in 'waz haz whz baz hcz acz tsz ssz'.split():
    n = nd = na = ex = fl = f2 = f3 = 0; mx = 0
    for i in C:
        r, v = f(R[i].get(k)), f(I.get(i, {}).get(k))
        if r is None and v is None: continue
        if v is None: na += 1; continue
        if r is None: ex += 1; continue
        n += 1; d = abs(r - v); mx = max(mx, d); nd += d > tol
        fl += category(k, r) != category(k, v); f2 += (r < -2) != (v < -2); f3 += (r < -3) != (v < -3)
    if n or na or ex: print(f'{k}: n={n} diff={nd} max={mx:.4g} implNA={na} extra={ex} flips={fl} flip<-2={f2} flip<-3={f3}')
