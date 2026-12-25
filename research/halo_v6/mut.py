import sys, random, datetime as dt, dataclasses
sys.path.insert(0, sys.argv[1]); import HALO_V6_Structure as V
data,q=V.load(V.ROOT/'input_rth.jsonl'); base=V.run(data,q)
rng=random.Random(2026)
days=sorted(data)
def key(c): return (c['date'],c['retest'],c['side'],c['level'],c['stop'],tuple(sorted(c['gates'].items())))
for trial in range(6):
    d=rng.choice(days[20:]); m=rng.randrange(60,390); cut=data[d][m].t
    mdata={}
    for k,bs in data.items():
        out=[]
        for b in bs:
            if b.t>cut:
                s=rng.choice([-40,-8,8,40]); out.append(dataclasses.replace(b,o=b.o+s,h=b.h+s+rng.randrange(0,20),l=b.l+s-rng.randrange(0,20),c=b.c+s))
            else: out.append(b)
        mdata[k]=out
    res=V.run(mdata,q)
    A={key(c) for c in base['candidates'] if dt.datetime.fromisoformat(c['retest'])<=cut}
    B={key(c) for c in res['candidates'] if dt.datetime.fromisoformat(c['retest'])<=cut}
    ea={(t['model'],t['scenario'],t['date'],t['entry']) for t in base['trades'] if dt.datetime.fromisoformat(t['entry_time'])<cut}
    eb={(t['model'],t['scenario'],t['date'],t['entry']) for t in res['trades'] if dt.datetime.fromisoformat(t['entry_time'])<cut}
    da=[(x['date'],x['weekly_open'],x['daily_open']) for x in base['daily'] if x['date']<=d]; db=[(x['date'],x['weekly_open'],x['daily_open']) for x in res['daily'] if x['date']<=d]
    print('cutoff',cut.isoformat(),'candidates before',len(A),'same' if A==B else 'DIFF','entries before',len(ea),'same' if ea==eb else 'DIFF','open states same' if da==db else 'DIFF')
