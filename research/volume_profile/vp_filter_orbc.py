"""ORB C x prior-day volume profile filter. Rules fixed before results (2026-12-25):
F_POC (primary): skip the trade if yesterday's RTH POC sits strictly between entry and the 2R target.
F_ANY: skip if POC, VAH or VAL sits strictly between entry and target.
F_1R : skip if POC sits between entry and entry+1R (the nearest part of the path).
Control: replace POC with a random price inside yesterday's RTH range (1000 draws) and apply F_POC.
Costs: $1.24 commission + 1 tick slippage each side ($2.50) = $3.74 per trade. Y1 = before 2025-12-11."""
import sys, random, statistics as st; sys.path.insert(0, '.')
from vp_common import *
COST = 3.74
sess = load(); fm = front_map(sess); tr = orb_c(sess, fm)
for t in tr:
    days = sess[t['contract']]; ds = sorted(days); y = days[ds[ds.index(t['date']) - 1]]
    t['poc'], t['vah'], t['val'] = profile(y); t['ylo'] = min(b[3] for b in y); t['yhi'] = max(b[2] for b in y)
    t['net'] = t['gross'] - COST
def between(p, a, b): return min(a, b) < p < max(a, b)
def stats(xs, label):
    n = len(xs); net = sum(t['net'] for t in xs); w = [t['net'] for t in xs if t['net'] > 0]; l = [-t['net'] for t in xs if t['net'] < 0]
    y1 = sum(t['net'] for t in xs if t['date'] < '2025-12-11'); y2 = net - y1
    eq = pk = dd = 0
    for t in xs: eq += t['net']; pk = max(pk, eq); dd = max(dd, pk - eq)
    print(f"{label:34s} n={n:3d} net=${net:8.0f} Y1=${y1:7.0f} Y2=${y2:7.0f} win={100*len(w)/max(n,1):4.0f}% PF={sum(w)/max(sum(l),1e-9):4.2f} $/tr={net/max(n,1):6.1f} maxDD=${dd:5.0f}")
    return net
base = stats(tr, 'ORB C (all)')
rules = {'F_POC': lambda t: between(t['poc'], t['entry'], t['target']),
         'F_ANY': lambda t: any(between(p, t['entry'], t['target']) for p in (t['poc'], t['vah'], t['val'])),
         'F_1R': lambda t: between(t['poc'], t['entry'], t['entry'] + t['side'] * t['R'])}
for k, f in rules.items():
    kept = [t for t in tr if not f(t)]; cut = [t for t in tr if f(t)]
    stats(kept, f'{k} kept'); stats(cut, f'{k} skipped (what it removes)')
rng = random.Random(25); res = []
for _ in range(1000):
    kept = []
    for t in tr:
        p = round(rng.uniform(t['ylo'], t['yhi']) / TICK) * TICK
        if not between(p, t['entry'], t['target']): kept.append(t)
    res.append(sum(t['net'] for t in kept))
real = sum(t['net'] for t in tr if not rules['F_POC'](t))
res.sort(); print(f"\nRandom-level control for F_POC: real kept net ${real:.0f}; random median ${st.median(res):.0f}, 5-95% [${res[50]:.0f}, ${res[949]:.0f}]; share of random >= real {sum(r >= real for r in res)/10:.1f}%")
