#!/usr/bin/env python3
"""Root-cause decomposition model for the pygrowup family (pygrowup 0.8.2, jsgrowup 0.8.0)
and the look-alike designs (pygrowup-erknet 0.9.4, e-baumer/zscores).

The WHO method (reference/who2006.py, WHO mode) is re-implemented in double precision with
switchable deviations ("causes"). For each library:
  1. ALL of its causes switched on must reproduce the library's actual output
     (results/<impl>.csv) -> validates that the cause list is complete;
  2. each cause switched on ALONE (everything else WHO-correct) is compared with the exact
     WHO reference -> per-cause impact (n |dz|>0.05, classification flips, NA/extra),
     on cases.csv and on survey.csv (with prevalence of stunting / GAM etc.).

usage: pgu_model.py IMPL [--survey] [--validate]
"""
import csv, json, math, os, sys, argparse, collections
from decimal import Decimal, ROUND_HALF_EVEN, ROUND_HALF_UP

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'analysis'))
from compare import category  # noqa: E402

IND = ['waz', 'haz', 'whz', 'baz', 'hcz']

# ---------------------------------------------------------------- tables
def load_ref(ind):
    t = {}
    for r in csv.DictReader(open(os.path.join(ROOT, 'reference', 'tables', ind + '.csv'))):
        k = 'age' if 'age' in r else ('length' if 'length' in r else 'height')
        x = Decimal(r[k]); key = int(x) if k == 'age' else int(x * 10)
        t[(int(r['sex']), key)] = (float(r['l']), float(r['m']), float(r['s']))
    return t
REF = {k: load_ref(k) for k in ('wfa', 'lhfa', 'hcfa', 'bmi', 'wfl', 'wfh')}

PGU_DIR = os.path.join(ROOT, 'adapters', 'py-pygrowup', '.venv', 'lib', 'python3.14', 'site-packages', 'pygrowup', 'tables')
_PGU = {}
def pgu_table(name):
    if name not in _PGU:
        lst = json.load(open(os.path.join(PGU_DIR, name + '_zscores.json')))
        fld = next(f for f in ('Length', 'Height', 'Month', 'Week') if f in lst[0])
        d = {}
        for row in lst:  # same as pygrowup's __reformat_table: later rows overwrite (lhfa month 24)
            d[row[fld]] = (float(row['L']), float(row['M']), float(row['S']))
        _PGU[name] = d
    return _PGU[name]

EB_DIR = os.path.join(ROOT, 'adapters', 'py-ebaumer-zscores', 'src', 'data')
_EB = {}
def eb_table(name):
    if name not in _EB:
        rows = list(csv.DictReader(open(os.path.join(EB_DIR, name + '.csv'))))
        k = [c for c in rows[0] if c in ('Month', 'Height', 'Length')][0]
        _EB[name] = [(float(r[k]), (float(r['L']), float(r['M']), float(r['S']))) for r in rows]
    return _EB[name]

# ---------------------------------------------------------------- math
def lmsz(y, L, M, S, restricted):
    z = math.log(y / M) / S if L == 0 else ((y / M) ** L - 1) / (L * S)
    if not restricted or abs(z) <= 3:
        return z
    sd = lambda k: M * (1 + L * S * k) ** (1 / L)
    if z > 3:
        return 3 + (y - sd(3)) / (sd(3) - sd(2))
    return -3 + (y - sd(-3)) / (sd(-2) - sd(-3))

def interp(tab, sex, x):  # WHO: linear interpolation of L,M,S between 0.1 cm rows
    x10 = round(x * 10, 9); lo = math.floor(x10); f = x10 - lo
    a = tab.get((sex, lo))
    if a is None: return None
    if f < 1e-9: return a
    b = tab.get((sex, lo + 1))
    if b is None: return None
    return tuple(a[i] + f * (b[i] - a[i]) for i in range(3))

def half_up(x):
    return int(math.floor(x + 0.5))

def rnd2(z, mode):
    if z is None: return None
    q = ROUND_HALF_EVEN if mode == 'even' else ROUND_HALF_UP
    return float(Decimal(repr(z)).quantize(Decimal('0.01'), rounding=q))

# ---------------------------------------------------------------- causes
# Each library = a set of cause flags. Flag meanings:
#  age_pgu_int   : age-based LMS from WHO weekly(0-13 wk)/monthly tables, age = int(days/30.4375)
#                  (pygrowup README helper), week = floor(m*30.4374/7), month = floor(m)
#  age_pgu_dec   : same lookup but with decimal months days/30.4375 (jsgrowup demo)
#  age_month_int : monthly table at completed month (e-baumer)
#  age_nearest_lo: nearest day, exact .5 ties -> lower day (erknet); age >1856 d unrounded -> NA
#  wl_05_up      : WFL/WFH LMS at height rounded to nearest 0.5 cm (halves up), no interpolation
#  wl_05_lo      : nearest 0.5 cm, ties -> lower (e-baumer argmin)
#  wl_01_nearest : nearest 0.1 cm row, no interpolation (erknet)
#  wl_reroute86  : wfl with h > 86 -> WFH table; wfh with h < 65 -> WFL table; NA <45 / >120
#  wl_norange    : no range check, clamp to first/last row (e-baumer)
#  wl_fallback   : WFL request with h > 110 falls back to WFH table (erknet)
#  norestrict    : no restricted LMS for WFA/WFL/WFH/BMI
#  norestrict_wfa: no restricted LMS for WFA only (erknet)
#  noadj         : measure ignored, no +-0.7 cm length/height standardisation (HAZ, BAZ, WHZ)
#  wl_by_measure : (jsgrowup adapter) table chosen by measure l/h when known, else by age
#  round2_even / round2_up : output rounded to 2 dp
#  restrict_on_round: (unused by default libs)
#  nooedema      : oedema ignored (weight-based z still reported)
#  whz_needs_age : WFL/WFH not computed when age unknown
#  reject_lt1mo  : every indicator rejected when int(age months) == 0 (jsgrowup)
#  reject_w_lt1  : measurement with int part 0 rejected (jsgrowup: weight < 1 kg)
#  bmi_gt60_na   : BAZ NA when age > 60.0 months (jsgrowup routes to the unloaded CDC 2-20 y table)
#  wl_ignores_age: WFL/WFH computed whatever the age (WHO/anthro: NA when age known and > 1856 d)
LIBS = {
    'py-pygrowup': ['age_pgu_int', 'wl_05_up', 'wl_reroute86', 'norestrict', 'noadj', 'round2_even',
                    'nooedema', 'whz_needs_age', 'wl_ignores_age'],
    'js-jsgrowup': ['age_pgu_dec', 'wl_05_up', 'wl_reroute86', 'norestrict', 'noadj', 'round2_up',
                    'nooedema', 'wl_by_measure', 'reject_lt1mo', 'reject_w_lt1', 'wl_ignores_age', 'bmi_gt60_na'],
    'py-pygrowup-erknet': ['age_nearest_lo', 'wl_01_nearest', 'wl_fallback', 'norestrict_wfa', 'noadj', 'nooedema', 'wl_ignores_age'],
    'py-ebaumer-zscores': ['age_month_int', 'wl_05_lo', 'wl_norange', 'norestrict', 'noadj', 'round2_up', 'nooedema', 'wl_ignores_age'],
}
LIB_IND = {'py-pygrowup': IND, 'js-jsgrowup': IND, 'py-pygrowup-erknet': IND,
           'py-ebaumer-zscores': ['waz', 'haz', 'whz']}

def fnum(s):
    s = (s or '').strip()
    try:
        return float(s) if s else None
    except ValueError:
        return None

def age_lms(ind, sex, days, F):
    """LMS for age-based indicator. ind in wfa,lhfa,hcfa,bmi. Returns None if NA."""
    sx = 'boys' if sex == 1 else 'girls'
    if 'age_pgu_int' in F or 'age_pgu_dec' in F:
        m = int(days / 30.4375) if 'age_pgu_int' in F else days / 30.4375
        wk = m * 30.4374 / 7
        pname = {'wfa': 'wfa', 'lhfa': 'lhfa', 'hcfa': 'hcfa', 'bmi': 'bmifa'}[ind]
        if m <= 3 and wk <= 13:
            return pgu_table(f'{pname}_{sx}_0_13').get(str(int(math.floor(wk))))
        mo = str(int(math.floor(m)))
        if ind == 'bmi':
            return pgu_table(f'bmifa_{sx}_0_2' if m < 24 else f'bmifa_{sx}_2_5').get(mo)
        return pgu_table(f'{pname}_{sx}_0_5').get(mo)
    if 'age_month_int' in F:
        m = int(days / 30.4375)
        if ind == 'wfa': name = f'wfa_{sx}'
        elif ind == 'lhfa': name = f'lfa_{sx}' if m < 24 else f'hfa_{sx}'
        else: return None
        if m > 60: return None
        return next((v for k, v in eb_table(name) if k == m), None)
    if 'age_nearest_lo' in F:
        if days > 1856: return None
        # erknet: min(keys, key=|k - x|), keys = day * (1/30.4375), x = days/30.4375 (float ties -> lower)
        x = days / 30.4375; fl = int(math.floor(days)); f = 1 / 30.4375
        d = fl if abs(fl * f - x) <= abs((fl + 1) * f - x) else fl + 1
        if x > 1856 * f: return None
        return REF[ind].get((sex, d))
    d = half_up(days)
    if d > 1856: return None
    return REF[ind].get((sex, d))

def wl_lms(table, sex, h, F):
    if 'wl_05_up' in F or 'wl_05_lo' in F:
        if 'wl_05_up' in F:
            hr = int(h / 0.5 + 0.5) * 0.5
        else:  # e-baumer: argmin |row - h| over 0.5 rows, ties -> first (lower)
            lo = math.floor(h * 2) / 2
            hr = lo if (h - lo) <= (lo + 0.5 - h) + 1e-12 else lo + 0.5
        return REF[table].get((sex, int(round(hr * 10))))
    if 'wl_01_nearest' in F:
        lo = math.floor(round(h * 10, 9))   # erknet: nearest float key, ties -> lower (first)
        k = lo if abs(float(f'{lo / 10:.1f}') - h) <= abs(float(f'{(lo + 1) / 10:.1f}') - h) else lo + 1
        return REF[table].get((sex, k))
    return interp(REF[table], sex, h)

def model(row, F):
    out = {k: None for k in IND}
    sex = {'1': 1, '2': 2}.get(row['sex'].strip())
    if sex is None: return out
    days = fnum(row['age_days'])
    if days is not None and days < 0: days = None
    w, h, hc = fnum(row['weight_kg']), fnum(row['lenhei_cm']), fnum(row['headc_cm'])
    w = w if (w is not None and w > 0) else None
    h = h if (h is not None and h > 0) else None
    hc = hc if (hc is not None and hc > 0) else None
    meas = row['measure'].strip().lower()
    oed = row['oedema'].strip().lower() == 'y' and 'nooedema' not in F
    if 'reject_w_lt1' in F:
        if w is not None and int(w) == 0: w = None
    if 'reject_lt1mo' in F and days is not None and int(days / 30.4375) == 0:
        return out
    age_ok = days is not None
    dint = half_up(days) if days is not None else None
    # +-0.7 standardisation
    clen = h
    if h is not None and 'noadj' not in F and dint is not None:
        if dint < 731 and meas == 'h': clen = round(h + 0.7, 10)
        elif dint >= 731 and meas == 'l': clen = round(h - 0.7, 10)
    rw = lambda ind: (ind in ('wfa', 'bmi', 'wfl', 'wfh')) and 'norestrict' not in F and not (ind == 'wfa' and 'norestrict_wfa' in F)
    def az(ind, y):
        if y is None or not age_ok: return None
        lms = age_lms(ind, sex, days, F)
        return lmsz(y, *lms, rw(ind)) if lms else None
    if not oed: out['waz'] = az('wfa', w)
    out['haz'] = az('lhfa', clen)
    if w is not None and clen is not None and not oed and not ('bmi_gt60_na' in F and days is not None and days / 30.4375 > 60):
        out['baz'] = az('bmi', w / (clen / 100) ** 2)
    out['hcz'] = az('hcfa', hc)
    if w is not None and clen is not None and not oed and not (days is None and 'whz_needs_age' in F):
        if 'wl_by_measure' in F and meas in ('l', 'h'):
            table = 'wfl' if meas == 'l' else 'wfh'
        elif days is not None:
            table = 'wfl' if dint < 731 else 'wfh'
        elif meas in ('l', 'h'):
            table = 'wfl' if meas == 'l' else 'wfh'
        else:
            table = 'wfl' if clen < 87 else 'wfh'
        if days is not None and dint > 1856 and 'wl_ignores_age' not in F:
            table = None   # WHO: WFL/WFH only to 1856 d when age known (libraries ignore age here)
        x = clen
        if table and 'wl_reroute86' in F:
            if table == 'wfl' and x > 86: table = 'wfh'
            elif table == 'wfh' and x < 65: table = 'wfl'
            if x < 45 or x > 120: table = None
        elif table and 'wl_fallback' in F:
            if table == 'wfl' and x > 110: table = 'wfh'
        if table:
            lo, hi = (45, 110) if table == 'wfl' else (65, 120)
            if 'wl_norange' in F:
                x = min(max(x, lo), hi)
            if lo - 1e-9 <= x <= hi + 1e-9:
                lms = wl_lms(table, sex, x, F)
                if lms: out['whz'] = lmsz(w, *lms, rw(table))
    for k in IND:
        if out[k] is not None and isinstance(out[k], complex): out[k] = None
        if 'round2_even' in F: out[k] = rnd2(out[k], 'even')
        if 'round2_up' in F: out[k] = rnd2(out[k], 'up')
    return out

# ---------------------------------------------------------------- driver
def load(p):
    return {r['id']: r for r in csv.DictReader(open(p, newline=''))}

def prev(Z, C):
    """survey prevalence (WHO flag exclusions on the impl's own z, like analysis/prevalence.py)"""
    n = collections.Counter(); k = collections.Counter()
    for i, z in Z.items():
        haz, whz, waz = z.get('haz'), z.get('whz'), z.get('waz')
        if haz is not None and -6 <= haz <= 6: n['stunt'] += 1; k['stunt'] += haz < -2
        if whz is not None and abs(whz) <= 5:
            n['gam'] += 1; k['gam'] += whz < -2; k['sam'] += whz < -3; k['ow'] += whz > 2
        if waz is not None and -6 <= waz <= 5: n['uw'] += 1; k['uw'] += waz < -2
    n['sam'] = n['ow'] = n['gam']
    return {x: 100.0 * k[x] / n[x] if n[x] else float('nan') for x in ('stunt', 'gam', 'sam', 'uw', 'ow')}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('impl'); ap.add_argument('--survey', action='store_true')
    ap.add_argument('--validate', action='store_true'); ap.add_argument('--show', type=int, default=0)
    a = ap.parse_args()
    cases = load(os.path.join(ROOT, 'cases', 'survey.csv' if a.survey else 'cases.csv'))
    refp = os.path.join(ROOT, 'results-survey', 'reference.csv') if a.survey else os.path.join(ROOT, 'reference', 'out', 'cases_who.csv')
    REFZ = {i: {k: fnum(r.get(k)) for k in IND} for i, r in load(refp).items()}
    F = LIBS[a.impl]; inds = LIB_IND[a.impl]
    if a.validate:
        act = load(os.path.join(ROOT, 'results-survey' if a.survey else 'results', a.impl + '.csv'))
        bad = collections.Counter(); ex = collections.defaultdict(list); mx = collections.Counter()
        for i, c in cases.items():
            m = model(c, F)
            for k in inds:
                v = fnum(act[i][k]); mv = m[k]
                if (v is None) != (mv is None) or (v is not None and abs(v - mv) > 0.0101):
                    bad[k] += 1; ex[k].append((i, c['tag'], mv, v))
                elif v is not None:
                    mx[k] = max(mx[k], abs(v - mv))
        for k in inds:
            print(f'validate {a.impl} {k}: mismatches={bad[k]} (of {len(cases)}), max|model-lib| on matches={mx[k]:.3g}')
            for e in ex[k][:a.show]: print('    ', e)
        return
    print(f'{a.impl} on {"survey" if a.survey else "cases"}: per-cause impact vs exact WHO (cause alone; all others WHO-correct)')
    base = {i: model(c, []) for i, c in cases.items()}
    # sanity: the WHO model itself vs reference
    d0 = max((abs(base[i][k] - REFZ[i][k]) for i in cases for k in inds if base[i][k] is not None and REFZ[i][k] is not None), default=0)
    na0 = sum((base[i][k] is None) != (REFZ[i][k] is None) for i in cases for k in inds)
    print(f'  [model sanity, no causes] max|model-ref|={d0:.2g}  NA-mismatch={na0}')
    combos = [[f] for f in F] + [F]
    if a.survey:
        P = prev(REFZ, cases); print('  reference prevalence: ' + ' '.join(f'{x}={v:.2f}%' for x, v in P.items()))
    for fl in combos:
        Z = {i: model(c, fl) for i, c in cases.items()}
        parts = []
        for k in inds:
            n05 = flips = na = extra = 0
            for i in cases:
                r, v = REFZ[i][k], Z[i][k]
                if r is not None and v is None: na += 1
                elif r is None and v is not None: extra += 1
                elif r is not None:
                    n05 += abs(v - r) > 0.05
                    flips += category(k, v) != category(k, r)
            if n05 or flips or na or extra:
                parts.append(f'{k}: >0.05={n05} flips={flips} NA={na} extra={extra}')
        label = 'ALL' if fl is F else fl[0]
        line = f'  {label:16s} ' + (' | '.join(parts) if parts else 'no effect')
        if a.survey:
            P = prev(Z, cases); line += '\n' + ' ' * 19 + 'prev: ' + ' '.join(f'{x}={v:.2f}%' for x, v in P.items())
        print(line)

if __name__ == '__main__':
    main()
