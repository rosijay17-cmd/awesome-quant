import json,pickle,sys,collections
r=json.load(open(sys.argv[1]+'/results.json')); me=pickle.load(open(sys.argv[2],'rb'))
M=('S1','S2','S3')
# open states
sd=st=0; ex=[]
for a,b in zip(r['days'],me['days']):
    assert a['date']==b['date']
    for m in M:
        for f in 'WDH':
            if a['open'][m][f]['side']!=b['open'][m][f][0]: sd+=1; ex.append((a['date'],m,f,'side',a['open'][m][f]['side'],b['open'][m][f][0]))
            if a['open'][m][f]['status']!=b['open'][m][f][1]: st+=1; ex.append((a['date'],m,f,'status',a['open'][m][f]['status'],b['open'][m][f][1]))
print('days',len(r['days']),len(me['days']),'side mismatches',sd,'status mismatches',st); print(ex[:15])
# summaries
for lab,b0,b1 in [('development','2026-03-09','2026-06-26'),('expansion','2026-06-29','2026-09-04')]:
    dd=[d for d in me['days'] if b0<=d['date']<=b1]; ww=[w for w in me['weeks'] if b0<=w['week']<=b1]; cc=[c for c in me['cands'] if b0<=c['date']<=b1]
    print(lab,'sched',len(dd),'complete',sum(d['valid'] for d in dd),'weeks',len(ww),'eligible',sum(w['eligible'] for w in ww),'cands',len(cc))
    for m in M:
        cov={f:sum(d['open'][m][f][0]!=0 for d in dd) for f in 'WDH'}
        stc={f:dict(collections.Counter(d['open'][m][f][1] for d in dd)) for f in 'WDH'}
        tg={z:sum(c['tags'][m][z] for c in cc) for z in ('strict','relaxed')}
        ev=collections.Counter(e[1] for e in me['events'] if e[0]==m and b0<=e[2][:10]<=b1)
        print(' ',m,'cov',cov,'tags',tg,'events',dict(ev)); print('    status',stc)
# candidates exact
A=[(c['date'],c['break_time'],c['retest'],c['side'],{m:c['tags'][m] for m in M}) for c in r['candidates'] if c['date']>='2026-03-09']
B=[(c['date'],c['break_time'],c['retest'],c['side'],c['tags']) for c in me['cands'] if c['date']>='2026-03-09']
print('candidates since dev: halo',len(A),'mine',len(B),'identical' if A==B else 'DIFF')
if A!=B:
    for x,y in zip(A,B):
        if x!=y: print(' H',x,'\n M',y); break
# all-history candidates
print('all candidates halo',len(r['candidates']),'mine',len(me['cands']), 'times equal',[(c['break_time'],c['retest']) for c in r['candidates']]==[(c['break_time'],c['retest']) for c in me['cands']])
# events
EA=sorted((e['model'],e['frame'],e['known']) for e in r['events']); EB=sorted((m,f,t) for m,f,t,_ in me['events'])
print('events halo',len(EA),'mine',len(EB),'identical' if EA==EB else 'DIFF', set(EA)^set(EB) and list(set(EA)^set(EB))[:6])
for c in [c for c in me['cands'] if c['date']>='2026-06-29']:
    rel=[m for m in M if c['tags'][m]['relaxed']]
    print('  ',c['retest'][:16],'long' if c['side']==1 else 'short','relaxed:',rel or '-')
