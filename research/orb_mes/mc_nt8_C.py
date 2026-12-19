import csv, numpy as np
rows=list(csv.DictReader(open('trades.csv')))
net=np.array([float(r['gross'])-1.24 for r in rows])
y2=np.array([r['date']>='2025-12-11' for r in rows])
print(f"trades {len(net)}  net ${net.sum():,.0f}  Y1 ${net[~y2].sum():,.0f} ({(~y2).sum()})  Y2 ${net[y2].sum():,.0f} ({y2.sum()})")
gp=net[net>0].sum(); gl=-net[net<0].sum(); print(f"net PF {gp/gl:.2f}  win% {np.mean(net>0)*100:.0f}  avg ${net.mean():.1f}")
# historical maxDD
e=np.cumsum(net); print(f"historical maxDD ${(np.maximum.accumulate(np.maximum(e,0))-e).max():,.0f}")
NDAYS=502; Y=251; N=20000; rng=np.random.default_rng(7)
def run(arr_tr,label):
    arr=np.concatenate([arr_tr,np.zeros(NDAYS-len(arr_tr))])
    p=rng.choice(arr,(N,Y)); eq=np.cumsum(p,1)
    mdd=(np.maximum.accumulate(np.maximum(eq,0),1)-eq).max(1); fin=eq[:,-1]
    ls=[]
    for row in rng.choice(arr_tr,(5000,len(arr_tr)//2)):
        m=c=0
        for x in row:
            c=c+1 if x<0 else 0; m=max(m,c)
        ls.append(m)
    print(f"\n== {label}")
    print(f" 1-yr P&L: 5th ${np.percentile(fin,5):,.0f} | median ${np.median(fin):,.0f} | 95th ${np.percentile(fin,95):,.0f} | P(losing yr) {np.mean(fin<0)*100:.1f}%")
    print(f" maxDD: median ${np.median(mdd):,.0f} | 95th ${np.percentile(mdd,95):,.0f} | 99th ${np.percentile(mdd,99):,.0f}")
    print("  "+"  ".join(f"P(DD>=${L}) {np.mean(mdd>=L)*100:.1f}%" for L in [500,750,1000,1500,2000]))
    print(f" losing streak: median {np.median(ls):.0f}, 95th {np.percentile(ls,95):.0f}")
run(net,"C current (NT8, all 99 trades)")
idx=np.argsort(net)[::-1][:3]; print("\ntop 3 days removed:",[rows[i]['date'] for i in idx], net[idx].round())
run(np.delete(net,idx),"C stress: best 3 trades deleted")
run(net[~y2],"C Year-1 only (weaker year) as if it repeats")
