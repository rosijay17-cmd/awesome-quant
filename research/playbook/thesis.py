# Raw thesis check, no trigger: after an opening drive (09:30-10:30), when price first retraces into the
# 50% level (before 12:00) without having exceeded 61.8%+2pts, does it return to the drive extreme before the stop?
from odr_bt import load, WINDOWS, TICK
from datetime import timedelta
from collections import defaultdict
res=defaultdict(lambda: [0,0,0,0.0])
for c,(d0,d1) in WINDOWS.items():
    by=defaultdict(list)
    for b in load(c):
        ts=b[0]-timedelta(minutes=5); hm=ts.hour*100+ts.minute
        if 930<=hm<=1555 and d0<=ts.date()<=d1 and str(ts.date())!='2026-12-21': by[ts.date()].append((hm,)+b)
    for day,B in by.items():
        drive=[x for x in B if x[0]<=1025]
        for side in ('S','L'):
            if side=='S':
                li=min(range(len(drive)),key=lambda k:drive[k][4]); L=drive[li][4]; H=max(x[3] for x in drive[:li+1])
                size=H-L; pct=size/H*100
            else:
                hi_=max(range(len(drive)),key=lambda k:drive[k][3]); H=drive[hi_][3]; L=min(x[4] for x in drive[:hi_+1])
                size=H-L; pct=size/L*100; li=hi_
            for th in (0.4,0.6,0.8):
                if pct<th: continue
                if side=='S': z=L+0.5*size; stp=L+0.618*size+2; tgt=L+7*TICK
                else: z=H-0.5*size; stp=H-0.618*size-2; tgt=H-7*TICK
                ent=None; out=None
                for (hm,tc,o,h,l,cc) in B[li+1:]:
                    if ent is None:
                        if hm>1155: break
                        if side=='S':
                            if h>=stp: break
                            if h>=z: ent=z; 
                        else:
                            if l<=stp: break
                            if l<=z: ent=z
                        if ent is None: continue
                    # in trade (same bar: if stop also touched count stop)
                    if side=='S':
                        if h>=stp: out=-(stp-ent); break
                        if l<=tgt: out=ent-tgt; break
                    else:
                        if l<=stp: out=-(ent-stp); break
                        if h>=tgt: out=tgt-ent; break
                    if hm==1545: out=(ent-cc) if side=='S' else (cc-ent); break
                if ent is not None and out is not None:
                    r=res[(side,th)]; r[0]+=1; r[1]+= out>0; r[3]+=out*2-1.24
                    r[2]+= (out>= (0.5*size-7*TICK)*0.99)
for k in sorted(res): n,w,t,usd=res[k]; print(k,'trades',n,'winners',w,'hit target',t,'net $',round(usd,2))
