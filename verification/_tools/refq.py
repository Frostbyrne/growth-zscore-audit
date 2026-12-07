#!/usr/bin/env python3
"""Ad-hoc WHO reference values.  usage: refq.py [--anthro-compat] [--round2] "sex,age_days,weight,lenhei,measure,oedema,headc,muac,tsf,ssf" ...
Run with reference/.venv/bin/python."""
import sys, os, subprocess, tempfile, csv
H = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(H, '..', '..', 'reference', 'who2006.py')
flags = [a for a in sys.argv[1:] if a.startswith('--')]; rows = [a for a in sys.argv[1:] if not a.startswith('--')]
with tempfile.TemporaryDirectory() as d:
    inp, out = os.path.join(d, 'i.csv'), os.path.join(d, 'o.csv')
    with open(inp, 'w') as f:
        f.write('id,sex,age_days,weight_kg,lenhei_cm,measure,oedema,headc_cm,muac_cm,tsf_mm,ssf_mm,tag\n')
        for i, r in enumerate(rows, 1):
            p = (r.split(',') + [''] * 10)[:10]; p[5] = p[5] or 'n'; f.write(f'{i},' + ','.join(p) + ',q\n')
    subprocess.run([sys.executable, REF, inp, out] + flags, check=True)
    for r, o in zip(rows, csv.DictReader(open(out))):
        print(r, '->', {k: (round(float(v), 4) if v else None) for k, v in o.items() if k != 'id'})
