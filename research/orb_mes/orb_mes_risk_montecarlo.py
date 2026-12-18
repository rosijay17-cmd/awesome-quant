import json, numpy as np, datetime as dt
from zoneinfo import ZoneInfo
ET=ZoneInfo('America/New_York')
def load(fs):
    out=[]
    for f in fs:
        for t in json.load(open(f))['report']['trades']:
            d=dt.datetime.fromtimestamp(t['entry']['t'],ET).date()
            out.append((d,t['profit']))
    return out
import os; os.chdir(os.environ.get('TRADES_DIR','.'))
S={'B':load(['5m_2024_110.json','5m_2025_113.json']),
   'B-opt':load(['bopt_2024_66.json','bopt_2025_61.json']),
   'C':load(['5m_2024_41.json','5m_2025_47.json'])}
NDAYS=502  # ~2 years of RTH sessions
def daily(names):
    dd={}
    for n in names:
        for d,p in S[n]: dd[d]=dd.get(d,0)+p
    v=list(dd.values()); return np.array(v+[0.0]*(NDAYS-len(v)))
rng=np.random.default_rng(7); N=20000; Y=251
def stats(names,label):
    arr=daily(names)
    paths=rng.choice(arr,(N,Y))
    eq=np.cumsum(paths,1); peak=np.maximum.accumulate(np.maximum(eq,0),1)
    mdd=(peak-eq).max(1); fin=eq[:,-1]
    # longest losing streak in trades (trade-level)
    tr=np.array([p for n in names for _,p in S[n]])
    ntr=int(round(len(tr)/2))
    tp=rng.choice(tr,(5000,ntr)); ls=[]
    for row in tp:
        m=c=0
        for x in row:
            c=c+1 if x<0 else 0; m=max(m,c)
        ls.append(m)
    ls=np.array(ls)
    # historical-order max DD
    h=[]; 
    for n in names: h+=S[n]
    h.sort(); e=np.cumsum([p for _,p in h]); hd=(np.maximum.accumulate(np.maximum(e,0))-e).max()
    print(f"\n== {label}: {len(tr)} trades/2yr, avg {tr.mean():.1f}/trade, hist maxDD ${hd:,.0f}")
    print(f" 1-yr median P&L ${np.median(fin):,.0f} | P(losing year) {np.mean(fin<0)*100:.0f}%")
    print(f" maxDD median ${np.median(mdd):,.0f}  95th ${np.percentile(mdd,95):,.0f}  99th ${np.percentile(mdd,99):,.0f}")
    for L in [500,1000,1500,2000,2500,3000]:
        print(f"  P(DD>=${L}) {np.mean(mdd>=L)*100:5.1f}%",end='')
    print(f"\n losing streak median {np.median(ls):.0f}, 95th {np.percentile(ls,95):.0f}, max seen {ls.max()}")
for names,l in [(['B'],'B'),(['B-opt'],'B-opt'),(['C'],'C'),(['B-opt','C'],'B-opt + C (2 accts sum)'),(['B','B-opt','C'],'All three together')]:
    stats(names,l)
