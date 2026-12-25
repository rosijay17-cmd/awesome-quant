import sys,random,json
sys.path.insert(0,sys.argv[1]); import HALO_V8_Structure as V
from datetime import datetime
V.config(); raw,err=V.v7.load(); base=V.run(raw,err)
def prefix(x,cut):
    s=V.iso(cut)
    return ([d for d in x['days'] if V.stamp(d['date'],390)<=cut],[w for w in x['weeks'] if w['known']<=s],[e for e in x['events'] if e['known']<=s],[c for c in x['candidates'] if c['retest']<=s])
rng=random.Random(8613)
dates=sorted({d['date'] for d in base['days'] if d['date']>='2026-03-09'})
for n in range(6):
    ds=rng.choice(dates); i=rng.randrange(1,390); cut=V.stamp(ds,i); sh=rng.choice([-3000,-37,41,2500])
    ch={k:{j:(V.shifted(b,sh) if b and b.t>cut else b) for j,b in bs.items()} for k,bs in raw.items()}
    x=V.run(ch)
    same=prefix(x,cut)==prefix(base,cut)
    od=next(d for d in x['days'] if d['date']==ds)['open']==next(d for d in base['days'] if d['date']==ds)['open']
    print('cutoff',V.iso(cut),'shift',sh,'prefix identical',same,'same-day open identical',od)
# offset test on a different contract and amount
for inst,sh in [('MNQ 06-26',-777),('MNQ 03-26',1313)]:
    ch={k:{j:(V.shifted(b,sh) if b and k[1]==inst else b) for j,b in bs.items()} for k,bs in raw.items()}
    x=V.run(ch)
    wd=all(a['open'][m][f]==b['open'][m][f] for a,b in zip(base['days'],x['days']) for m in V.MODELS for f in 'WD')
    hh=all(a['open'][m]['H']['side']==b['open'][m]['H']['side'] for a,b in zip(base['days'],x['days']) for m in V.MODELS)
    cc=[(c['retest'],c['tags']) for c in x['candidates']]==[(c['retest'],c['tags']) for c in base['candidates']]
    print('offset',inst,sh,'W/D snapshots identical',wd,'H sides identical',hh,'candidates+tags identical',cc)
