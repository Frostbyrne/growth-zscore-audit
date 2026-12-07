"""Root-cause attribution for anthro 1.1.1: apply candidate fixes cumulatively to the library
source (in memory) and count remaining disagreements with the WHO reference.
usage: adapters/py-anthro/.venv/bin/python attrib.py cases|survey"""
import csv, math, sys, types, os, inspect
import anthro.anthro as A
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
which = sys.argv[1]
cases = list(csv.DictReader(open(f'{ROOT}/cases/{which}.csv')))
ref = {r['id']: r for r in csv.DictReader(open(f'{ROOT}/reference/out/cases_who.csv' if which == 'cases' else f'{ROOT}/results-survey/reference.csv'))}
SRC = inspect.getsource(A)
FIX = [
 ('R1 age rounding: banker\'s round() -> half-up',
  [('days = round(float(rad))', 'days = math.floor(float(rad) + 0.5)')]),
 ('R2 length/height switch at day 730 instead of 731',
  [('days < 730) else "H")', 'days < 731) else "H")'), ('use_wfl = (days < 730)', 'use_wfl = (days < 731)')]),
 ('R3 WFL/WFH ignores the +-0.7 cm standardisation',
  [('row = _lookup_cm(pri, h_cm, step) or _lookup_cm(sec, h_cm, step)',
    'hw = R["height_cm_adj"] if R["height_cm_adj"] is not None else h_cm\n        row = _lookup_cm(pri, hw, step) or _lookup_cm(sec, hw, step)')]),
 ('R4 out-of-range lengths: +-0.2 cm neighbour search and fallback to the other table',
  [('for delta in (step, -step, 2 * step, -2 * step):', 'for delta in ():'),
   ('or _lookup_cm(sec, hw, step)', '')]),
 ('R5 no interpolation between 0.1 cm rows (length rounded to 0.1)',
  [('            set_z("wflh", lms_z(w_kg, row["l"], row["m"], row["s"]), _classify_zscore)',
    '''            lo = math.floor(round(hw*10, 6))/10; t = (hw - lo)/0.1
            r0 = _lookup_cm(pri, lo, step); r1 = _lookup_cm(pri, lo+0.1, step) if t > 1e-9 else r0
            if r0 is None or r1 is None: row = None
            else:
                ip = lambda k: r0[k] + t*(r1[k]-r0[k])
                set_z("wflh", lms_z(w_kg, ip("l"), ip("m"), ip("s")), _classify_zscore)''')]),
 ('R6 oedema does not suppress WFA/WFLH/BMI',
  [('    R["weight_kg"] = w_kg\n', '    R["weight_kg"] = w_kg\n    w_for_wt = w_kg\n'),
   ('    if not w_kg:\n        R["wfa"]', '    if oedema: w_kg = None\n    if not w_kg:\n        R["wfa"]')]),
 ('R7 MAX_AGE_DAYS = 1826 (WHO tables/software run to 1856)',
  [('MAX_AGE_DAYS = 1826', 'MAX_AGE_DAYS = 1856')]),
]
def load(src):
    m = types.ModuleType('anthro_patched'); m.__file__ = A.__file__
    exec(compile(src, 'anthro_patched', 'exec'), m.__dict__); return m
MAP = {"waz": "z_wfa", "haz": "z_lhfa", "whz": "z_wflh", "baz": "z_bmi", "acz": "z_acfa"}
def run(m):
    bad = {k: 0 for k in MAP}; badids = {k: set() for k in MAP}
    for r in cases:
        p = {'sex': r['sex']}
        f = lambda s: float(s) if s.strip() else None
        if f(r['age_days']) is not None: p['age_days'] = f(r['age_days'])
        for k, c in (('weight_kg', 'weight_kg'), ('height_cm', 'lenhei_cm'), ('muac_cm', 'muac_cm')):
            if f(r[c]) is not None: p[k] = f(r[c])
        if r['measure'].strip().upper() in ('L', 'H'): p['measure'] = r['measure'].strip().upper()
        p['oedema'] = r['oedema'].strip().lower() == 'y'
        R = m.compute(p)
        for k, key in MAP.items():
            v = R.get(key); v = v if isinstance(v, (int, float)) else None
            rv = ref[r['id']][k]; rv = float(rv) if rv else None
            if (v is None) != (rv is None) or (v is not None and abs(v - rv) > 6e-5):
                bad[k] += 1; badids[k].add(r['id'])
    return bad, badids
src = SRC
b0, ids0 = run(load(src)); print('baseline (as shipped):', b0)
prev = ids0
for name, reps in FIX:
    for a, b in reps:
        assert a in src, (name, a); src = src.replace(a, b)
    b, ids = run(load(src))
    fixed = {k: len(prev[k] - ids[k]) for k in MAP}; new = {k: len(ids[k] - prev[k]) for k in MAP}
    print(f'{name}\n   cells fixed by this step: {fixed}  (newly broken: {new})  remaining: {b}')
    prev = ids
