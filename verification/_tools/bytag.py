#!/usr/bin/env python3
"""Break down an implementation's disagreement with the reference by case tag.

usage: bytag.py IMPL [--survey] [--ref reference|reference-r2|reference-anthrocompat] [--tol 1e-6]
            [--ind waz,haz,...] [--tag PREFIX] [--show N]
For each indicator and tag prefix (text before first ':'): n compared, n |d|>tol, max |d|,
impl-NA-where-ref-has-value, impl-value-where-ref-NA, category flips (compare.py cut-offs).
"""
import csv, sys, os, argparse, collections, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'analysis'))
from compare import category, CUTS
ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
ap = argparse.ArgumentParser()
ap.add_argument('impl'); ap.add_argument('--survey', action='store_true')
ap.add_argument('--ref', default='who', help='who|who_r2|compat|compat_r2'); ap.add_argument('--tol', type=float, default=1e-6)
ap.add_argument('--ind', default='waz,haz,whz,baz,hcz,acz,tsz,ssz'); ap.add_argument('--tag', default=None)
ap.add_argument('--show', type=int, default=0); ap.add_argument('--full', action='store_true', help='group by full tag')
a = ap.parse_args()
cdir = 'results-survey' if a.survey else 'results'
cases = os.path.join(ROOT, 'cases', 'survey.csv' if a.survey else 'cases.csv')
def load(p): return {r['id']: r for r in csv.DictReader(open(p))}
def f(s):
    try:
        v = float(s); return v if math.isfinite(v) else None
    except: return None
C = load(cases)
SV = {'who': 'reference', 'who_r2': 'reference-r2', 'compat': 'reference-anthrocompat', 'compat_r2': 'reference-anthrocompat'}
R = load(os.path.join(ROOT, 'results-survey', SV[a.ref] + '.csv')) if a.survey else load(os.path.join(ROOT, 'reference', 'out', 'cases_' + a.ref + '.csv'))
I = load(os.path.join(ROOT, cdir, a.impl + '.csv'))
for ind in a.ind.split(','):
    st = collections.defaultdict(lambda: [0, 0, 0.0, 0, 0, 0]); ex = []
    for i, c in C.items():
        tag = c['tag'] if a.full else c['tag'].split(':')[0]
        if a.tag and not c['tag'].startswith(a.tag): continue
        r = f(R.get(i, {}).get(ind)); v = f(I.get(i, {}).get(ind)) if i in I else None
        s = st[tag]
        if r is None and v is None: continue
        if r is not None and v is None: s[3] += 1; ex.append((9e9, i, r, v)); continue
        if r is None: s[4] += 1; ex.append((8e9, i, r, v)); continue
        d = abs(v - r); s[0] += 1
        if d > a.tol: s[1] += 1; ex.append((d, i, r, v))
        s[2] = max(s[2], d)
        if ind in CUTS and category(ind, v) != category(ind, r): s[5] += 1
    tot = [sum(x[k] for x in st.values()) for k in (0, 1, 3, 4, 5)]
    if not any(tot[1:]): print(f'== {ind}: clean (n={tot[0]})'); continue
    print(f'== {ind}: n={tot[0]} diff>{a.tol}={tot[1]} implNA={tot[2]} extra={tot[3]} flips={tot[4]}')
    for t, s in sorted(st.items(), key=lambda kv: -(kv[1][1] + kv[1][3] + kv[1][4])):
        if s[1] or s[3] or s[4]:
            print(f'   {t:40s} n={s[0]:6d} diff={s[1]:6d} max={s[2]:.4g} implNA={s[3]} extra={s[4]} flips={s[5]}')
    ex.sort(key=lambda e: -e[0])
    for d, i, r, v in ex[:a.show]:
        c = C[i]; print(f'      id={i} sex={c["sex"]} age={c["age_days"]} w={c["weight_kg"]} l={c["lenhei_cm"]} m={c["measure"]} oed={c["oedema"]} hc={c["headc_cm"]} muac={c["muac_cm"]} tag={c["tag"]} ref={r} impl={v}')
