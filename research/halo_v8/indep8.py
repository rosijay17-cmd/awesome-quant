"""Independent V8 rebuild from protocol text (does not import HALO code)."""
import json, sys, math, glob, os, collections, datetime as dt
from zoneinfo import ZoneInfo
ET = ZoneInfo('America/New_York')
Z = sys.argv[1]
HOL = set('2025-01-01 2025-01-09 2025-01-20 2025-02-17 2025-04-18 2025-05-26 2025-06-19 2025-07-03 2025-07-04 2025-09-01 2025-11-27 2025-11-28 2025-12-24 2025-12-25 2026-01-01 2026-01-19 2026-02-16 2026-04-03 2026-05-25 2026-06-19 2026-07-03'.split())
SEG = [('2025-01-02','2025-03-12','MNQ 03-25'),('2025-03-13','2025-06-11','MNQ 06-25'),('2025-06-12','2025-09-10','MNQ 09-25'),('2025-09-11','2025-12-10','MNQ 12-25'),('2025-12-11','2026-03-11','MNQ 03-26'),('2026-03-12','2026-06-10','MNQ 06-26'),('2026-06-11','2026-09-04','MNQ 09-26')]
def load(mutate=None):
    raw = collections.defaultdict(dict)
    files = [Z+'/input/v6_warmup.jsonl'] + sorted(glob.glob(Z+'/input/fresh/*.jsonl')) + sorted(glob.glob(Z+'/input/overlap/*.jsonl'))
    for f in files:
        for line in open(f):
            if not line.strip(): continue
            inst,e,o,h,l,c,v = json.loads(line)
            t = dt.datetime.fromtimestamp(e/1000, dt.timezone.utc).astimezone(ET)
            m = t.hour*60 + t.minute - 570
            if not (1 <= m <= 390) or t.second: continue
            k = (t.date().isoformat(), inst)
            ok = all(x > 0 and abs(x*4-round(x*4)) < 1e-7 for x in (o,h,l,c)) and l <= min(o,c) <= max(o,c) <= h and v > 0
            b = (round(o*4), round(h*4), round(l*4), round(c*4)) if ok else None
            if m in raw[k] and raw[k][m] != b: b = None
            raw[k][m] = b
    if mutate: mutate(raw)
    return raw
def sched():
    out=[]; d=dt.date(2025,1,2)
    while d <= dt.date(2026,9,4):
        s=d.isoformat()
        if d.weekday()<5 and s not in HOL: out.append((s, next(i for a,b,i in SEG if a<=s<=b)))
        d+=dt.timedelta(1)
    return out
def agg(bs): return (bs[0][0], max(b[1] for b in bs), min(b[2] for b in bs), bs[-1][3])
sgn = lambda x: (x>0)-(x<0)
# ---------- detectors ----------
class S1:
    def __init__(s): s.b=[]; s.hp=None; s.lp=None; s.used=set(); s.side=0
    def ready(s): return s.side!=0
    def push(s,bar,t):
        s.b.append(bar); n=len(s.b)
        if n>=5:
            j=n-3; nb=[s.b[k] for k in (j-2,j-1,j+1,j+2)]
            if all(s.b[j][1]>x[1] for x in nb): s.hp=(j,s.b[j][1])
            if all(s.b[j][2]<x[2] for x in nb): s.lp=(j,s.b[j][2])
        c=bar[3]
        if s.hp and ('h',s.hp[0]) not in s.used and c>s.hp[1]:
            s.used.add(('h',s.hp[0])); k='INIT' if s.side==0 else 'BOS' if s.side==1 else 'CHOCH'; s.side=1; return (1,k,s.hp[1])
        if s.lp and ('l',s.lp[0]) not in s.used and c<s.lp[1]:
            s.used.add(('l',s.lp[0])); k='INIT' if s.side==0 else 'BOS' if s.side==-1 else 'CHOCH'; s.side=-1; return (-1,k,s.lp[1])
class Swings:
    """alternating extrema; same side only replaces if strictly more extreme; HH+HL bull / LH+LL bear"""
    def __init__(s): s.ext=[]; s.side=0
    def ready(s):
        return sum(1 for e in s.ext if e[0]==1)>=2 and sum(1 for e in s.ext if e[0]==-1)>=2
    def offer(s,side,level,t,known):
        if s.ext and t<=s.ext[-1][2]: return None
        if s.ext and s.ext[-1][0]==side:
            if not (side*(level-s.ext[-1][1])>0): return None
            s.ext[-1]=(side,level,t,known)
        else: s.ext.append((side,level,t,known))
        hs=[e[1] for e in s.ext if e[0]==1][-2:]; ls=[e[1] for e in s.ext if e[0]==-1][-2:]
        s.side = sgn(hs[1]-hs[0]) if len(hs)==2 and len(ls)==2 and sgn(hs[1]-hs[0])==sgn(ls[1]-ls[0]) else 0
        return (side,level,t,known)
GW=[math.exp(-0.5*(d/1.5)**2) for d in range(-12,13)]
class S2(Swings):
    def __init__(s): super().__init__(); s.w=[]
    def push(s,bar,t):
        s.w.append((bar,t)); s.w=s.w[-13:]
        if len(s.w)<13: return None
        cl=[x[0][3] for x in s.w]
        def sm(j):
            ws=[GW[i-j+12] for i in range(13)]; return sum(a*b for a,b in zip(cl,ws))/sum(ws)
        L,C,R=sm(8),sm(9),sm(10)
        if C>L and C>R: side=1
        elif C<L and C<R: side=-1
        else: return None
        cands=s.w[8:11]
        best=cands[0]
        for x in cands[1:]:
            if side==1 and x[0][1]>best[0][1]: best=x
            if side==-1 and x[0][2]<best[0][2]: best=x
        return s.offer(side, best[0][1] if side==1 else best[0][2], best[1], t)
class S3(Swings):
    def __init__(s): super().__init__(); s.prev=None; s.trs=[]; s.anchor=None; s.leg=0
    def push(s,bar,t):
        out=None
        if s.prev is not None and len(s.trs)>=14:
            th=1.5*sum(s.trs[-14:])/14
            if s.anchor is None: s.anchor=s.prev
            c=bar[3]; ac=s.anchor[0][3]
            if s.leg==0:
                if abs(c-ac)>=th: s.leg=sgn(c-ac); s.anchor=(bar,t)
            elif s.leg*(c-ac)>0: s.anchor=(bar,t)
            elif s.leg*(ac-c)>=th:
                out=s.offer(s.leg, ac, s.anchor[1], t); s.leg=-s.leg; s.anchor=(bar,t)
        if s.prev is not None:
            pc=s.prev[0][3]; s.trs.append(max(bar[1]-bar[2], abs(bar[1]-pc), abs(bar[2]-pc)))
        s.prev=(bar,t)
        return out
DET={'S1':S1,'S2':S2,'S3':S3}
class Track:
    def __init__(s,m): s.m=m; s.d=DET[m](); s.retained=None; s.lastside=None
    def reset(s):
        # record what the detector said just before reset (directional or not)
        if s.lastside is not None: s.retained=s.lastside if s.lastside!=0 else s.retained
        s.lastside=None; s.d=DET[s.m]()
    def push(s,bar,t):
        e=s.d.push(bar,t)
        if e: s.lastside=s.d.side
        return e
    def snap(s,allow):
        side=s.d.side if allow else 0
        if side: st='directional'
        elif not allow: st='warming'
        elif s.m!='S1' and s.d.ready(): st='neutral'
        elif s.retained: st='stale'
        else: st='warming'
        return side,st
def stamp(ds,i): return (dt.datetime.combine(dt.date.fromisoformat(ds),dt.time(9,30),ET)+dt.timedelta(minutes=i)).isoformat()
def run(raw):
    cal=sched(); wk=collections.defaultdict(list)
    mon=lambda s:(dt.date.fromisoformat(s)-dt.timedelta(dt.date.fromisoformat(s).weekday())).isoformat()
    for s,_ in cal: wk[mon(s)].append(s)
    T={m:{f:Track(m) for f in 'WDH'} for m in DET}
    k=0; prev=None; pinst=None; wcount=0; wbars=[]; wok=True
    days=[]; weeks=[]; rolls=[]; gaps=[]; events=[]; ctx={}; cands=[]
    Q=None; 
    def snap():
        return {m:{f:T[m][f].snap((f!='W' or wcount>=26) and (f=='H' or k is not None)) for f in 'WDH'} for m in DET}
    def reset(f):
        for m in DET: T[m][f].reset()
    def push(f,bar,t,inst):
        for m in DET:
            e=T[m][f].push(bar,t)
            if e: events.append((m,f,t,inst))
    Q=S1()
    for ds,inst in cal:
        if pinst and inst!=pinst:
            a=raw.get((prev,pinst),{}).get(375); b=raw.get((prev,inst),{}).get(375)
            if a and b and k is not None: rolls.append((ds,stamp(prev,375),pinst,inst,a[3],b[3],a[3]-b[3],k+a[3]-b[3])); k=k+a[3]-b[3]
            else: k=None; reset('W'); reset('D'); rolls.append((ds,'BLOCKED'))
            reset('H'); Q=S1()
        prev=ds; pinst=inst
        op=snap(); got=[]; gap=None; pend=None; bm=raw.get((ds,inst),{})
        for i in range(1,391):
            bar=bm.get(i)
            if bar is None:
                gap=i; gaps.append((ds,stamp(ds,i))); reset('H'); Q=S1(); break
            got.append(bar); t=stamp(ds,i)
            if i%60==0 and i<=360: push('H',agg(got[-60:]),t,inst)
            if i%15==0:
                m15=agg(got[-15:]); c_now=snap()
                e=Q.push(m15,t)
                if e:
                    pend=dict(i=i//15,side=e[0],level=e[2],t=t,ctx=c_now); continue
                if not pend: continue
                sd,lv=pend['side'],pend['level']
                if i//15-pend['i']>4 or sd*(m15[3]-lv)<0: pend=None; continue
                if not (m15[2]<=lv<=m15[1] and sd*(m15[3]-lv)>0 and sd*(m15[3]-m15[0])>0): continue
                p=pend; pend=None
                if not ('10:30'<=t[11:16]<='15:00'): continue
                def q(z,m,strict):
                    w,d,h=(z[m][f][0] for f in 'WDH')
                    return h==sd and ((w==sd and d==sd) if strict else (w==sd or d==sd))
                warm = wcount>=26  # same day as break
                tags={m:{'strict':warm and q(p['ctx'],m,True) and q(c_now,m,True),'relaxed':warm and q(p['ctx'],m,False) and q(c_now,m,False)} for m in DET}
                cands.append(dict(date=ds,break_time=p['t'],retest=t,side=sd,level=lv,tags=tags))
        full = gap is None and k is not None
        days.append(dict(date=ds,week=mon(ds),inst=inst,valid=full,open=op,wcount=wcount))
        if full:
            d=agg(got); d=tuple(x+k for x in d); wbars.append(d); push('D',d,stamp(ds,390),inst)
        else:
            reset('D'); wok=False
        w=mon(ds)
        if ds==wk[w][-1]:
            m0=dt.date.fromisoformat(w); exp=[(m0+dt.timedelta(i)).isoformat() for i in range(5) if (m0+dt.timedelta(i)).isoformat() not in HOL]
            ok = wok and len(wbars)==len(wk[w]) and wk[w]==exp and len(exp)>=3
            if ok: wcount+=1; push('W',agg(wbars),stamp(ds,390),inst)
            else: reset('W')
            weeks.append(dict(week=w,eligible=ok,known=stamp(ds,390),wcount=wcount,side={m:T[m]['W'].snap(wcount>=26) for m in DET}))
            wbars=[]; wok=True
    return dict(days=days,weeks=weeks,rolls=rolls,gaps=gaps,events=events,cands=cands)
if __name__=='__main__':
    raw=load(); r=run(raw)
    import pickle; pickle.dump(r,open(sys.argv[2],'wb'))
    print('rolls'); [print(' ',x) for x in r['rolls']]
    print('gaps',r['gaps'])
