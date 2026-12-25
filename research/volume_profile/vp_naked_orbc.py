"""Follow-up, defined after the prior-day filter turned out to be empty for ORB C (C enters beyond PDH/PDL,
so yesterday's POC/value area is always behind the entry). Naked POC = POC of one of the last 10 RTH sessions
that no later session traded through before today. F_NAKED: skip the trade if a naked POC sits strictly
between entry and target. Control: same count of random levels per trade, drawn uniformly from the
10-session high-low range. Costs $3.74/trade."""
import sys, random, statistics as st; sys.path.insert(0, '.')
from vp_common import *
COST = 3.74; N = 10
sess = load(); fm = front_map(sess); tr = orb_c(sess, fm)
for t in tr:
    days = sess[t['contract']]; ds = sorted(days); i = ds.index(t['date'])
    prior = ds[max(0, i - N):i]; naked = []
    for j, d in enumerate(prior):
        poc = profile(days[d])[0]
        later = [b for dd in prior[j + 1:] for b in days[dd]] + [b for b in days[t['date']] if b[0] <= t['entry_min']]
        if not any(b[3] <= poc <= b[2] for b in later): naked.append(poc)
    t['naked'] = naked; t['lo'] = min(b[3] for d in prior for b in days[d]); t['hi'] = max(b[2] for d in prior for b in days[d])
    t['net'] = t['gross'] - COST
def between(p, a, b): return min(a, b) < p < max(a, b)
def show(xs, lab):
    n = len(xs); net = sum(t['net'] for t in xs); w = sum(t['net'] > 0 for t in xs)
    y1 = sum(t['net'] for t in xs if t['date'] < '2025-12-11')
    print(f"{lab:28s} n={n:3d} net=${net:7.0f} Y1=${y1:6.0f} Y2=${net-y1:6.0f} win={100*w/max(n,1):3.0f}% $/tr={net/max(n,1):6.1f}")
f = lambda t: any(between(p, t['entry'], t['target']) for p in t['naked'])
show(tr, 'ORB C all'); kept = [t for t in tr if not f(t)]; cut = [t for t in tr if f(t)]
show(kept, 'F_NAKED kept'); show(cut, 'F_NAKED skipped')
print('trades with any naked POC in last 10 days:', sum(bool(t['naked']) for t in tr))
rng = random.Random(25); res = []
for _ in range(1000):
    k = [t for t in tr if not any(between(rng.uniform(t['lo'], t['hi']), t['entry'], t['target']) for _ in t['naked'])]
    res.append(sum(t['net'] for t in k))
real = sum(t['net'] for t in kept); res.sort()
print(f"Random control: real kept ${real:.0f}; random median ${st.median(res):.0f}, 5-95% [${res[50]:.0f}, ${res[949]:.0f}]; random >= real {sum(r >= real for r in res)/10:.1f}%")
