import sys,json,hashlib,pathlib
Z=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(Z))
import ATR_EMA_Scalper_V1 as A
m=json.load(open(Z/'manifest.json'));bad=[k for k,h in m['inputs'].items() if hashlib.sha256((Z/k).read_bytes()).hexdigest()!=h]
print('hash mismatches:',bad, 'runner ok:',hashlib.sha256((Z/'ATR_EMA_Scalper_V1.py').read_bytes()).hexdigest()==m['runner'])
days,q,con,coh=A.load()
orig=A.evaluate_exit
def opt(b,i,pos,t,s,pen,slip,mode):   # OPTIMISTIC BOUND: allow target on L entry bar if stop not touched
    return orig(b,i,pos,t,s,pen,slip,'M' if mode=='L' else mode)
for cohort in ('dev','holdout'):
    ds=[d for d in days if coh[d]==cohort];sets={d:A.plans_for(days[d]) for d in ds}
    for name,fn in (('as-registered',orig),('optimistic entry-bar target',opt)):
        A.evaluate_exit=fn
        for pen,slip,fee,lab in ((1,1,5.0,'base'),(0,0,0.0,'zero-friction touch')):
            tr,ct,daily=A.simulate_days(days,sets,con,ds,'L',2,11,pen,slip,fee)
            n=len(tr);w=sum(x['net']>0 for x in tr);net=sum(x['net'] for x in tr)
            print(cohort,name,lab,'n',n,'win%',round(100*w/n,1),'net',round(net),'per trade',round(net/n,2))
    A.evaluate_exit=orig
