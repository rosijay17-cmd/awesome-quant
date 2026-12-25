import json, sys, datetime as dt, collections, random
from zoneinfo import ZoneInfo
Z=sys.argv[1]; ET=ZoneInfo('America/New_York')
r=json.load(open(Z+'/results.json'))
mins=collections.defaultdict(dict)
for line in open(Z+'/input_rth.jsonl'):
    if not line.strip(): continue
    inst,e,o,h,l,c,v=json.loads(line); t=dt.datetime.fromtimestamp(e/1000,dt.timezone.utc).astimezone(ET)
    mins[(t.date().isoformat(),inst)][t.hour*60+t.minute]=tuple(round(x*4) for x in (o,h,l,c))
def replay(t,slip):
    d=t['date']; bs=mins[(d,t['instrument'])]; side=t['side']
    rt=dt.datetime.fromisoformat(t['retest']); rm=rt.hour*60+rt.minute
    # 15m retest bar check from minutes
    q=[bs[m] for m in range(rm-14,rm+1)]; o,h,l,c=q[0][0],max(x[1] for x in q),min(x[2] for x in q),q[-1][3]
    assert l<=t['level']<=h and side*(c-t['level'])>0 and side*(c-o)>0, 'retest'
    stop=(l-1) if side==1 else (h+1); assert stop==t['stop'],'stop'
    em=rm+1; entry=bs[em][0]+side*slip; risk=side*(entry-stop); tgt=entry+side*risk
    for m in range(em,961):
        o2,h2,l2,c2=bs[m]
        if (l2<=stop if side==1 else h2>=stop): fill=(min(o2,stop) if side==1 else max(o2,stop))-side*slip; why='stop'; break
        if (h2>=tgt+1 if side==1 else l2<=tgt-1): fill=tgt; why='target'; break
    else: fill=bs[960][3]-side*slip; why='session'
    return entry,fill,why,side*(fill-entry)*0.5
tr=[t for t in r['trades'] if t['model'] in ('H','DH')]
random.seed(6); sample=random.sample([t for t in tr if t['scenario']=='base'],10)+random.sample([t for t in tr if t['scenario']=='stress'],4)
bad=0
for t in sample:
    slip=1 if t['scenario']=='base' else 2
    e,f,w,g=replay(t,slip)
    okk=(e,f,w,g)==(t['entry'],t['exit'],t['exit_reason'],t['gross'])
    bad+=not okk
    print(t['date'],t['model'],t['scenario'],'long' if t['side']==1 else 'short',t['retest'][11:16],'entry',e/4,'exit',f/4,w,'gross',g,'net',round(g-t['fee'],2),'MATCH' if okk else ('MISMATCH',t['entry'],t['exit'],t['exit_reason'],t['gross']))
print('sampled',len(sample),'mismatches',bad,'sides',collections.Counter(t['side'] for t in sample))
# all trades replay
allbad=sum(replay(t,1 if t['scenario']=='base' else 2)!=(t['entry'],t['exit'],t['exit_reason'],t['gross']) for t in r['trades'])
print('full replay of',len(r['trades']),'trades, mismatches',allbad)
# aggregate arithmetic H/DH base & stress
for m in ('H','DH'):
    for sc,fee in (('base',1.5),('stress',2.5)):
        ts=[t for t in r['trades'] if t['model']==m and t['scenario']==sc]
        net=[t['gross']-fee for t in ts]; gp=sum(x for x in net if x>0); gl=-sum(x for x in net if x<0)
        cum=pk=dd=0
        for x in net: cum+=x; pk=max(pk,cum); dd=max(dd,pk-cum)
        print(m,sc,'n',len(ts),'fees',len(ts)*fee,'net',round(sum(net),2),'PF',round(gp/gl,3) if gl else None,'maxDD',dd)
