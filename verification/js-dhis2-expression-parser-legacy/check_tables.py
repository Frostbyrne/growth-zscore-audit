#!/usr/bin/env python3
"""Compare every SD-line row of expression-parser v1.4.4 ZScoreTable.kt with the WHO LMS tables
(reference/tables), SD lines computed as M(1+L*S*z)^(1/L) and rounded to 0.1. Reports which WHO table
each legacy WFH row matches (WFL vs WFH) and max abs deviation.
usage: python3 check_tables.py path/to/ZScoreTable.kt"""
import csv, re, sys, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'reference', 'tables')
def load(ind):
    t = {}
    for r in csv.DictReader(open(os.path.join(R, ind + '.csv'))):
        k = r.get('age') or r.get('length') or r.get('height') or r.get('day') or list(r.values())[1]
        t[(int(r['sex']), round(float(k), 1))] = tuple(float(r[c]) for c in ('l', 'm', 's'))
    return t
def sd(lms, z):
    L, M, S = lms
    return M * (1 + L * S * z) ** (1 / L)
s = open(sys.argv[1]).read()
parts = re.split(r'private fun (new\w+)\(\)', s)
wfa, lhfa, wfl, wfh = load('wfa'), load('lhfa'), load('wfl'), load('wfh')
for i in range(1, len(parts), 2):
    name, body = parts[i], parts[i + 1]
    rows = re.findall(r'addEntry\(res, (\d), ([\d.]+), newSDMap\(([^)]*)\)\)', body)
    worst = {}
    for g, p, v in rows:
        sex = int(g) + 1; p = float(p)
        vals = [float(x.strip().rstrip('f')) for x in v.split(',')]
        cands = {}
        if 'WFA' in name: cands['wfa'] = wfa.get((sex, round(p * 30.4375)))
        if 'HFA' in name:
            d = round(p * 30.4375)
            cands['lhfa'] = lhfa.get((sex, d))
        if 'WFH' in name: cands['wfl'] = wfl.get((sex, p)); cands['wfh'] = wfh.get((sex, p))
        for k, lms in cands.items():
            if lms is None: continue
            dev = max(abs(a - sd(lms, z)) for a, z in zip(vals, range(-3, 4)))
            worst.setdefault(k, []).append((dev, p))
    for k, l in worst.items():
        l.sort(); n_ok = sum(1 for d, _ in l if d <= 0.05 + 1e-9)
        print(f'{name:28s} vs {k:4s}: rows={len(l)} within_0.05={n_ok} max_dev={l[-1][0]:.3f}@{l[-1][1]}')
