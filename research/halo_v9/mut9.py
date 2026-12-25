import sys,random
sys.path.insert(0,sys.argv[1]); import HALO_V9_Daily as V
from dataclasses import replace
raw,nat,err,meta=V.load(); base=V.run(raw,nat,err)
rng=random.Random(99); days=[d for d,_ in V.schedule()]
for n in range(6):
    ds=rng.choice(days[25:]); i=rng.randrange(-300,1020,5); cut=V.stamp(ds,i); sh=rng.choice([-900,-13,17,1200])
    ch={k:{j:(replace(b,o=b.o+sh,h=b.h+sh,l=b.l+sh,c=b.c+sh) if b and b.t>cut else b) for j,b in bs.items()} for k,bs in raw.items()}
    x=V.run(ch,nat,err)
    same=[d['forecast'] for d in x['days'] if d['date']<=ds]==[d['forecast'] for d in base['days'] if d['date']<=ds]
    print('cutoff',V.iso(cut),'shift',sh,'forecasts up to and incl. that day identical',same)
for inst,sh in (('MES 09-26',-321),('MES 12-26',555)):
    ch={k:{j:(replace(b,o=b.o+sh,h=b.h+sh,l=b.l+sh,c=b.c+sh) if b and k[1]==inst else b) for j,b in bs.items()} for k,bs in raw.items()}
    x=V.run(ch,nat,err)
    print('contract shift',inst,sh,'models identical',[d['forecast']['models'] for d in x['days']]==[d['forecast']['models'] for d in base['days']])
