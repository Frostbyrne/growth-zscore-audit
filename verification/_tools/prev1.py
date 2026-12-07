#!/usr/bin/env python3
"""Survey prevalence + per-child classification differences for ONE results CSV.
usage: prev1.py RESULTS.csv [--ref reference|reference-r2] [--cases cases/survey.csv]"""
import csv, os, sys, argparse
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'analysis'))
from prevalence import classify, load
ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
ap = argparse.ArgumentParser(); ap.add_argument('res'); ap.add_argument('--ref', default='reference')
ap.add_argument('--cases', default=os.path.join(ROOT, 'cases', 'survey.csv')); a = ap.parse_args()
C = load(a.cases); R = load(os.path.join(ROOT, 'results-survey', a.ref + '.csv')); Z = load(a.res)
has = any((r.get('whz') or '').strip() for r in Z.values())
out = []
rc = {i: classify(c, R.get(i, {})) for i, c in C.items()}; zc = {i: classify(c, Z.get(i, {}), has) for i, c in C.items()}
for k in ['stunt', 'uw', 'gam', 'sam', 'ow']:
    zv = [v[k] for v in zc.values() if k in v]; rv = [v[k] for v in rc.values() if k in v]
    if not zv: out.append(f'{k}=-'); continue
    diff = sum(1 for i in C if k in rc[i] and k in zc[i] and rc[i][k] != zc[i][k])
    miss = sum(1 for i in C if k in rc[i] and k not in zc[i])
    out.append(f'{k}={100*sum(zv)/len(zv):.2f}% (ref {100*sum(rv)/len(rv):.2f}%, n={len(zv)}, flips={diff}, missing={miss})')
print(os.path.basename(a.res), '|', ' | '.join(out))
