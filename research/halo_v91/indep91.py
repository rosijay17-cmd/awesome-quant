"""Independent V9.1 rebuild (no HALO imports)."""
import json, glob, sys, collections, datetime as dt
from zoneinfo import ZoneInfo
ET=ZoneInfo('America/New_York'); U=dt.timezone.utc
Z=sys.argv[1]; V9=sys.argv[2]
et=lambda ms: dt.datetime.fromtimestamp(ms/1000,U).astimezone(ET)
q=lambda p: round(p*4); sg=lambda x:(x>0)-(x<0)
FL=['2026-06-26','2026-06-30','2026-07-31','2026-08-05','2026-09-22','2026-09-30','2026-11-30','2026-12-14','2026-12-17']
CON={d:('09-26' if d<'2026-09-10' else '12-26' if d<'2026-12-10' else '03-27') for d in FL}
def rows(f): return [json.loads(l) for l in open(f) if l.strip()]
# ---- V9 frozen 5m bars at 15:55 and 16:00 for flagged days, and V9 RTH 16:00 closes for all days
v5=collections.defaultdict(dict)
for f in glob.glob(V9+'/input/M_*.jsonl'):
    inst=json.load(open(f.replace('.jsonl','.json')))['instrument']
    for r in rows(f):
        t=et(r[0]); i=t.hour*60+t.minute
        if i in (955,960): v5[(t.date().isoformat(),inst)][i]=tuple([q(x) for x in r[1:5]]+[int(r[5])])
# ---- 1m flagged windows
one={}
for f in glob.glob(Z+'/input/M_*.jsonl'):
    md=json.load(open(f.replace('.jsonl','.json'))); m={}
    for r in rows(f):
        t=et(r[0]); m[t.hour*60+t.minute]=tuple([q(x) for x in r[1:5]]+[int(r[5])])
    one[(md['id'][-10:],md['reportedInstrument'].split()[0])]=m
def a5(m,rg):
    b=[m[i] for i in rg]; return (b[0][0],max(x[1] for x in b),min(x[2] for x in b),b[-1][3],sum(x[4] for x in b))
print('date       split MES5m ES5m |diff| sync  1m-same-sign  final5m_exact prev5m_exact  MES final-minute chg  maxMES1mRange')
cnt=collections.Counter()
for d in FL:
    mes,es=one[(d,'MES')],one[(d,'ES')]
    assert all(i in mes and i in es for i in range(951,961))
    fm,pm=a5(mes,range(956,961)),a5(mes,range(951,956)); fe=a5(es,range(956,961)); pe=a5(es,range(951,956))
    cm=fm[3]-pm[3]; ce=fe[3]-pe[3]
    mc=[mes[i][3]-mes[i-1][3] for i in range(956,961)]; ec=[es[i][3]-es[i-1][3] for i in range(956,961)]
    same=sum(sg(a)!=0 and sg(a)==sg(b) for a,b in zip(mc,ec))
    sync=sg(cm)!=0 and sg(cm)==sg(ce) and abs(cm-ce)<=max(4,.25*max(abs(cm),abs(ce)))
    old=v5[(d,'MES '+CON[d])]
    split='eval' if d>='2026-09-14' else 'warm'
    cnt[(split,sync)]+=1; cnt['same']+=same
    print(d,split,cm,ce,abs(cm-ce),sync,same,fm==old[960],pm[3]==old[955][3] and pm==old[955],mc,'ES',ec,max(mes[i][1]-mes[i][2] for i in range(956,961)))
print(dict(cnt))
# ---- native daily
nat={}
for f in glob.glob(Z+'/input/D_*.jsonl'):
    md=json.load(open(f.replace('.jsonl','.json')))
    nat[(md['reportedInstrument'],md['request']['mergePolicy'])]={dt.datetime.fromtimestamp(r[6]/1000,U).date().isoformat():tuple([q(x) for x in r[1:5]]+[int(r[5])]) for r in rows(f)}
for k,v in sorted(nat.items()): print('native',k,len(v),min(v),max(v))
v9n={}
for f in glob.glob(V9+'/input/D_*.jsonl'):
    inst=json.load(open(f.replace('.jsonl','.json')))['instrument']
    for r in rows(f): v9n[(dt.datetime.fromtimestamp(r[6]/1000,U).date().isoformat(),inst)]=tuple([q(x) for x in r[1:5]]+[int(r[5])])
for mp in ('doNotMerge','mergeBackAdjust'):
    pairs=[(d,i) for (d,i) in v9n if d in nat[(i,mp)]]
    cl=sum(nat[(i,mp)][d][3]==v9n[(d,i)][3] for d,i in pairs); full=sum(nat[(i,mp)][d]==v9n[(d,i)] for d,i in pairs)
    bad=[(d,i,[a-b for a,b in zip(nat[(i,mp)][d],v9n[(d,i)])]) for d,i in pairs if nat[(i,mp)][d]!=v9n[(d,i)]]
    print(mp,'vs V9 native pairs',len(pairs),'close exact',cl,'OHLCV exact',full,'diffs',bad[:8])
# EMA20 over <=300 prior labels, min 22
HOL={'2026-07-03','2026-09-07','2026-11-26','2026-11-27'}
evd=[]; d=dt.date(2026,9,14)
while d<=dt.date(2026,12,18):
    if d.weekday()<5 and d.isoformat() not in HOL: evd.append(d.isoformat())
    d+=dt.timedelta(1)
def ema(v):
    e=float(v[0])
    for x in v[1:]: e+=2/21*(x-e)
    return e
res={}
for mp in ('doNotMerge','mergeBackAdjust'):
    out=[]
    for d in evd:
        inst='MES '+('12-26' if d<'2026-12-10' else '03-27')
        h=nat[(inst,mp)]; labs=sorted(k for k in h if k<d); v=[h[k][3] for k in labs][-300:]
        s=sg(v[-1]-ema(v)) if len(v)>=22 else 0
        out.append((d,s,len(v),v[-1]/4,ema(v)/4))
    res[mp]=out
    print(mp,'coverage',sum(o[1]!=0 for o in out),'long',sum(o[1]==1 for o in out),'short',sum(o[1]==-1 for o in out),'hist used min/max',min(o[2] for o in out),max(o[2] for o in out))
print('merge vs nomerge sign disagreements',[a[0] for a,b in zip(res['doNotMerge'],res['mergeBackAdjust']) if a[1]!=b[1]])
nov12=[(a,b) for a,b in zip(res['doNotMerge'],res['mergeBackAdjust']) if a[0]=='2026-11-12'][0]; print('Nov12',nov12)
# near-zero margins
marg=sorted((abs(o[3]-o[4]),o[0]) for o in res['doNotMerge'])[:5]; print('smallest native close-EMA margins (pts)',marg)
