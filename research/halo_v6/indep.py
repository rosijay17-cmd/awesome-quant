# Independent reconstruction (written from the protocol, not importing HALO code)
import json, sys, datetime as dt, collections, random
from zoneinfo import ZoneInfo
Z = sys.argv[1]; ET = ZoneInfo('America/New_York')
HOL = set('2025-01-01 2025-01-09 2025-01-20 2025-02-17 2025-04-18 2025-05-26 2025-06-19 2025-07-03 2025-07-04 2025-09-01 2025-11-27 2025-11-28 2025-12-24 2025-12-25 2026-01-01 2026-01-19 2026-02-16'.split())
SEG = [('2025-01-02','2025-03-12','MNQ 03-25'),('2025-03-13','2025-06-11','MNQ 06-25'),('2025-06-12','2025-09-10','MNQ 09-25'),('2025-09-11','2025-12-10','MNQ 12-25'),('2025-12-11','2026-03-06','MNQ 03-26')]
def inst_for(d): return next(i for s,e,i in SEG if s<=d<=e)
rows = collections.defaultdict(dict); bad=set()
for line in open(Z+'/input_rth.jsonl'):
    if not line.strip(): continue
    inst,e,o,h,l,c,v = json.loads(line)
    t = dt.datetime.fromtimestamp(e/1000, dt.timezone.utc).astimezone(ET)
    m = t.hour*60+t.minute
    if not (571 <= m <= 960) or t.second: continue
    d = t.date().isoformat()
    if inst != inst_for(d) if d<= '2026-03-06' and d>='2025-01-02' else True: continue
    b = (round(o*4),round(h*4),round(l*4),round(c*4),int(v))
    if m in rows[d] and rows[d][m]!=b: bad.add(d)
    rows[d][m]=b
sched=[]; d=dt.date(2025,1,2)
while d<=dt.date(2026,3,6):
    s=d.isoformat()
    if d.weekday()<5 and s not in HOL: sched.append(s)
    d+=dt.timedelta(days=1)
ok = {s for s in sched if s not in bad and set(rows[s])==set(range(571,961))}
print('scheduled',len(sched),'complete',len(ok),'incomplete',sorted(set(sched)-ok))
def agg(bs): return (bs[0][0],max(b[1] for b in bs),min(b[2] for b in bs),bs[-1][3])
day = {s: agg([rows[s][m] for m in range(571,961)]) for s in ok}
# weeks
wk = collections.defaultdict(list)
for s in sched: wk[(dt.date.fromisoformat(s)-dt.timedelta(days=dt.date.fromisoformat(s).weekday())).isoformat()].append(s)
elig=[]
for w,ds in sorted(wk.items()):
    mon=dt.date.fromisoformat(w); exp=[(mon+dt.timedelta(i)).isoformat() for i in range(5) if (mon+dt.timedelta(i)).isoformat() not in HOL]
    if ds==exp and len(ds)>=3 and len({inst_for(x) for x in ds})==1 and all(x in ok for x in ds): elig.append((w,ds))
print('eligible weeks',len(elig),'of',len(wk))
class Swing:
    def __init__(s): s.b=[]; s.hp=None; s.lp=None; s.used=set(); s.dir=0
    def add(s,o,h,l,c):
        s.b.append((o,h,l,c)); n=len(s.b)
        if n>=5:
            j=n-3; nb=[s.b[k] for k in (j-2,j-1,j+1,j+2)]
            if all(s.b[j][1]>x[1] for x in nb): s.hp=(j,s.b[j][1])
            if all(s.b[j][2]<x[2] for x in nb): s.lp=(j,s.b[j][2])
        ev=None
        if s.hp and ('H',s.hp[0]) not in s.used and c>s.hp[1]: s.used.add(('H',s.hp[0])); ev=(1,'INIT' if s.dir==0 else 'BOS' if s.dir==1 else 'CHOCH')
        elif s.lp and ('L',s.lp[0]) not in s.used and c<s.lp[1]: s.used.add(('L',s.lp[0])); ev=(-1,'INIT' if s.dir==0 else 'BOS' if s.dir==-1 else 'CHOCH')
        if ev: s.dir=ev[0]
        return ev
# weekly/daily states with resets at roll and at missing days
W=Swing(); D=Swing(); last=None; wev=[]; dev=collections.Counter(); neutral=0; nonneutral=0
week_last = {ds[-1]:(w,ds) for w,ds in elig}
for s in sched:
    if inst_for(s)!=last: W=Swing(); D=Swing(); last=inst_for(s)
    if s not in ok: W=Swing(); D=Swing(); continue
    if W.dir==0: neutral+=1
    else: nonneutral+=1
    e=D.add(*day[s]);
    if e: dev[e[1]]+=1
    if s in week_last:
        w,ds=week_last[s]; wb=agg([day[x] for x in ds]); e=W.add(*wb)
        if e: wev.append((w,e))
print('weekly events',wev); print('sessions weekly-neutral at open',neutral,'non-neutral',nonneutral,'daily events',dict(dev))
# coverage per contract of eligible weeks
print('eligible weeks per contract',collections.Counter(inst_for(ds[0]) for w,ds in elig))
