"""Independent V9-D rebuild from the protocol (no HALO imports). Counts only; no direction-vs-outcome scoring."""
import json, glob, sys, statistics, collections, datetime as dt
from zoneinfo import ZoneInfo
ET=ZoneInfo('America/New_York'); U=dt.timezone.utc; Z=sys.argv[1]
SEG=[('2026-06-11','2026-09-09','MES 09-26'),('2026-09-10','2026-12-09','MES 12-26'),('2026-12-10','2026-12-18','MES 03-27')]
HOL={'2026-07-03','2026-09-07','2026-11-26','2026-11-27'}
et=lambda ms: dt.datetime.fromtimestamp(ms/1000,U).astimezone(ET)
q=lambda p: round(p*4)
def load(mut=None):
    five=collections.defaultdict(dict); nat={}
    for f in sorted(glob.glob(Z+'/input/*.jsonl')):
        meta=json.load(open(f[:-1])) if False else json.load(open(f.replace('.jsonl','.json')))
        inst=meta['instrument']
        for line in open(f):
            if not line.strip(): continue
            ep,o,h,l,c,v,td,sb,se=json.loads(line)
            if meta['periodType' if 'periodType' in meta else 'x']=='Day' if False else meta['request']['periodType']=='Day':
                lab=dt.datetime.fromtimestamp(td/1000,U).date().isoformat()
                nat[(lab,inst)]=(q(o),q(h),q(l),q(c),int(v))
                continue
            t=et(ep)
            # ETH trading day: bars closing after 17:00 (18:05 onward) belong to next day
            mins=t.hour*60+t.minute
            day=t.date()
            if mins>=18*60+5: day=day+dt.timedelta(1); mins-=1440
            elif mins>17*60: continue
            assert ep==se and sb==ep-300000 and t.second==0 and t.minute%5==0
            five[(day.isoformat(),inst)][mins]=(q(o),q(h),q(l),q(c),int(v))
    if mut: mut(five)
    return five,nat
def sched():
    out=[]
    for a,b,inst in SEG:
        d=dt.date.fromisoformat(a)
        while d<=dt.date.fromisoformat(b):
            if d.weekday()<5 and d.isoformat() not in HOL: out.append((d.isoformat(),inst))
            d+=dt.timedelta(1)
    return out
def agg(m,rng):
    bs=[m.get(i) for i in rng]
    if any(b is None for b in bs): return None
    return (bs[0][0],max(b[1] for b in bs),min(b[2] for b in bs),bs[-1][3],sum(b[4] for b in bs))
RTH=range(9*60+35,16*60+1,5); EXT=range(9*60+35,16*60+16,5); ETH=range(-(6*60-5),17*60+1,5)
def run(five,nat):
    cal=sched(); k=0; prevd=None; previ=None; closes=[]; ema=None; rows=[]; rolls=[]; pd=None
    for ds,inst in cal:
        if previ and inst!=previ:
            a=five.get((prevd,previ),{}).get(945); b=five.get((prevd,inst),{}).get(945)
            if a and b and k is not None: rolls.append((prevd,a[3]/4,b[3]/4,(a[3]-b[3])/4,(k+a[3]-b[3])/4)); k+=a[3]-b[3]
            else: k=None; closes=[]; ema=None
            pd=None
        m=five.get((ds,inst),{})
        n=len(closes)
        f=dict(B=0,M5=0,M20=0,C=0)
        if n>=21:
            c=closes[-1]; sg=lambda x:(x>0)-(x<0)
            B=sg(c-ema); M5=sg(c-closes[-6]); M20=sg(c-closes[-21]); f=dict(B=B,M5=M5,M20=M20,C=B if B==M5 else 0)
        r=agg(m,RTH); x=agg(m,EXT); e=agg(m,ETH); nv=nat.get((ds,inst))
        prior=[m.get(i) for i in range(16*60-100,16*60,5)]; last=m.get(960)
        if last and all(prior):
            med=statistics.median(p[1]-p[2] for p in prior); ch=abs(last[3]-prior[-1][3])
            st='flagged' if ch>3*med else 'valid'
        else: st='missing'; med=ch=None
        rows.append(dict(date=ds,inst=inst,f=f,n=n,rth=r,ext=x,eth=e,nat=nv,end=st,med=med,ch=ch,pd=pd is not None,
                         missing=[i for i in RTH if i not in m],nbars=(sum(i in m for i in RTH),sum(i in m for i in EXT),sum(i in m for i in ETH)),
                         marks={i:(nv[3]-m[i][3] if nv and i in m else None) for i in (960,975,1020)}))
        if st=='valid' and k is not None:
            c=last[3]+k; ema=float(c) if ema is None else ema+2/21*(c-ema); closes.append(c)
        else: closes=[]; ema=None
        pd=x; prevd=ds; previ=inst
    return rows,rolls
if __name__=='__main__':
    five,nat=load(); rows,rolls=run(five,nat)
    ev=[r for r in rows if r['date']>='2026-09-14']
    print('scheduled total',len(rows),'eval',len(ev),'weeks',len({(dt.date.fromisoformat(r['date'])-dt.timedelta(dt.date.fromisoformat(r['date']).weekday())) for r in ev}))
    print('native available',sum(r['nat'] is not None for r in rows))
    print('rolls',rolls)
    print('days with RTH gaps',[(r['date'],[f"{i//60}:{i%60:02}" for i in r['missing']][:5],len(r['missing'])) for r in rows if r['missing']])
    print('eval bar counts set',collections.Counter(r['nbars'] for r in ev))
    print('flagged/missing endpoints all',[(r['date'],r['end'],r['ch'],r['med']) for r in rows if r['end']!='valid'])
    F='OHLCV'
    for lab,sub in (('ALL',rows),('EVAL',ev)):
        rp=[r for r in sub if r['rth'] and r['nat']]; ep=[r for r in sub if r['eth'] and r['nat']]
        print(lab,'RTH pairs',len(rp),{F[i]:sum(r['nat'][i]==r['rth'][i] for r in rp) for i in range(5)},'all',sum(r['nat']==r['rth'] for r in rp))
        print(lab,'ETH pairs',len(ep),{F[i]:sum(r['nat'][i]==r['eth'][i] for r in ep) for i in range(5)},'OHLV',sum(all(r['nat'][i]==r['eth'][i] for i in (0,1,2,4)) for r in ep))
        print(lab,'close==mark',{i:sum(r['marks'][i]==0 for r in sub) for i in (960,975,1020)},'median |diff| ticks',{i:statistics.median(abs(r['marks'][i]) for r in sub if r['marks'][i] is not None) for i in (960,975,1020)})
    nov9=[r for r in ev if r['date']=='2026-11-09'][0]; print('Nov9 native-ETH (ticks/vol)',[a-b for a,b in zip(nov9['nat'],nov9['eth'])])
    bad=[(r['date'],[F[i] for i in (0,1,2,4) if r['nat'][i]!=r['eth'][i]]) for r in ev if r['eth'] and r['nat'] and any(r['nat'][i]!=r['eth'][i] for i in (0,1,2,4))]
    print('eval ETH OHLV mismatch dates',len(bad),bad)
    print('PD levels available eval',sum(r['pd'] for r in ev),[r['date'] for r in ev if not r['pd']])
    for m in ('B','M5','M20','C'):
        d=[r for r in ev if r['f'][m]]
        lab=[r for r in d if r['end']=='valid' and r['rth'] and r['rth'][3]!=r['rth'][0]]
        wk={(dt.date.fromisoformat(r['date'])-dt.timedelta(dt.date.fromisoformat(r['date']).weekday())) for r in lab}
        print(m,'directional',len(d),'long',sum(r['f'][m]==1 for r in d),'short',sum(r['f'][m]==-1 for r in d),'paired viable rows',len(lab),'weeks',len(wk))
    print('directional dates (B)',[r['date'] for r in ev if r['f']['B']][0],'..',[r['date'] for r in ev if r['f']['B']][-1])
    lab=[r for r in ev if r['end']=='valid' and r['rth'] and r['rth'][3]!=r['rth'][0]]
    print('valid endpoints',sum(r['end']=='valid' for r in ev),'labelable nonflat',len(lab))
    import pickle; pickle.dump((rows,rolls),open('mine9.pkl','wb'))
