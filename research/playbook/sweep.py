import itertools, json
from odr_bt import run, stats, DEF
rows=[]
for dm, mr, us, rr, be in itertools.product([0.3,0.4,0.5,0.6,0.8],[0.382,0.5],[0,1],[1.0,1.5,1.8],[0,1]):
    P=dict(DEF, DriveMinPct=dm, MinRetraceFib=mr, UseSma=us, MinRR=rr, BeR=be)
    T=[t for t in run(P) if t['date']!='2026-12-21']
    for side in ('S','L','both'):
        TT=T if side=='both' else [t for t in T if t['side']==side]
        s=stats(TT); h1=stats([t for t in TT if t['date']<'2026-06-11']); h2=stats([t for t in TT if t['date']>='2026-06-11'])
        rows.append(dict(dm=dm,mr=mr,sma=us,rr=rr,be=be,side=side,**s,h1=h1['net'],h2=h2['net']))
json.dump(rows,open('sweep.json','w'))
import sys
for side in ('S','L','both'):
    R=sorted([r for r in rows if r['side']==side and r['n']>=15],key=lambda r:-r['net'])
    print(side, 'configs n>=15:',len(R), 'positive:',sum(r['net']>0 for r in R), 'positive both halves:',sum(r['h1']>0 and r['h2']>0 for r in R))
    for r in R[:6]: print('  ',r)
