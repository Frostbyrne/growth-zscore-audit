import csv, json, sys, os, importlib
ROOT='/home/frost/growth-audit'
def ref(tab):
    R={}
    for r in csv.DictReader(open(f'{ROOT}/reference/tables/{tab}.csv')):
        x=list(r.values())[1]; R[(r['sex'], round(float(x),1))]=(float(r['l']),float(r['m']),float(r['s']))
    return R
def cmp(name, rows, R, stol=1e-6):
    bad=[]
    for key,(l,m,s) in rows.items():
        rr=R.get(key)
        if rr is None: continue
        if abs(l-rr[0])>1e-6 or abs(m-rr[1])>1e-6 or abs(s-rr[2])>stol: bad.append((key,(l,m,s),rr))
    miss=[k for k in R if k[0] in {k2[0] for k2 in rows} and k not in rows]
    print(name, 'rows',len(rows),'bad',len(bad), bad[:3], 'missing-in-lib', len(miss), miss[:3])
mode=sys.argv[1]
if mode=='pg2':
    for lib,tab in [('wfa','wfa'),('lfa','lhfa'),('wfl','wfl'),('wfh','wfh'),('bmifa','bmi'),('hcfa','hcfa'),('acfa','acfa'),('tsfa','tsfa'),('ssfa','ssfa')]:
        D=importlib.import_module(f'pygrowup.tables.by_day.{lib}').DATA
        rows={}
        for sx,sn in (('1','male'),('2','female')):
            for k,v in D[sn].items(): rows[(sx, round(float(k),1))]=(float(v['l']),float(v['m']),float(v['s']))
        cmp('pygrowup2 '+lib, rows, ref(tab))
elif mode=='jg2':
    d=sys.argv[2]
    for lib,tab in [('wfa','wfa'),('lfa','lhfa'),('wfl','wfl'),('wfh','wfh'),('bmifa','bmi'),('hcfa','hcfa'),('acfa','acfa')]:
        D=json.load(open(f'{d}/by_day_{lib}.json'))
        rows={}
        for sx,sn in (('1','male'),('2','female')):
            for k,v in D[sn].items(): rows[(sx, round(float(k),1))]=(float(v['l']),float(v['m']),float(v['s']))
        cmp('jsgrowup2 '+lib, rows, ref(tab))
elif mode=='cgm':
    import cgmzscore
    P=os.path.join(os.path.dirname(cgmzscore.__file__),'tables')
    for f,tab,k,sx in [('wfa_boys_0_5','wfa','Day','1'),('wfa_girls_0_5','wfa','Day','2'),('lhfa_boys_0_5','lhfa','Day','1'),('lhfa_girls_0_5','lhfa','Day','2')]:
        rows={(sx,round(float(r[k]),1)):(float(r['L']),float(r['M']),float(r['S'])) for r in json.load(open(f'{P}/{f}_zscores.json'))}
        cmp('cgm '+f, rows, {kk:v for kk,v in ref(tab).items() if kk[0]==sx}, stol=5.01e-5)
