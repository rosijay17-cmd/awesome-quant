"""VP-LIT V2 timeframe grid. Implements PROTOCOL_V2_TIMEFRAMES.md (sha256 3786366b...6c17). Offline research only."""
import sys, collections, json
sys.path.insert(0, '/home/user/awesome-quant/research/volume_profile')
import vp_common as v
T = v.TICK; PT = v.PT; BASE = 3.74; STRESS = BASE + 2.50
sess = v.load(); fm = v.front_map(sess); dates = sorted(fm)

def sim(bm, start, side, stop, target):
    en = bm[start][1]
    for m in range(start, 955, 5):
        b = bm.get(m)
        if b is None: return None
        o, h, l, c = b[1:5]
        if side == 1:
            if l <= stop: return en, (o if o < stop else stop), 'stop'
            if target is not None and h >= target: return en, target, 'target'
        else:
            if h >= stop: return en, (o if o > stop else stop), 'stop'
            if target is not None and l <= target: return en, target, 'target'
        if m == 950: return en, c, 'time'
    return None

def brackets(bm, B):
    out = []
    for s in range(570, 960, B):
        bs = [bm.get(m) for m in range(s, s + B, 5)]
        if None in bs: break
        out.append((s + B, max(b[2] for b in bs), min(b[3] for b in bs), bs[-1][4]))
    return out

def profile(bars, va=0.70):
    # same as vp_common.profile, but skips empty price gaps (multi-session composites can have gaps)
    vol = collections.Counter()
    for _, o, h, l, c, vv in bars:
        lo, hi = round(l / T), round(h / T); n = hi - lo + 1
        for p in range(lo, hi + 1): vol[p] += vv / n
    poc = max(vol, key=lambda p: (vol[p], -abs(p)))
    tot = sum(vol.values()); inside = vol[poc]; a = b = poc; pmin, pmax = min(vol), max(vol)
    while inside < va * tot:
        up = vol.get(b + 1, 0) + vol.get(b + 2, 0) if b < pmax else -1
        dn = vol.get(a - 1, 0) + vol.get(a - 2, 0) if a > pmin else -1
        if up >= dn: b += 2; inside += max(up, 0)
        else: a -= 2; inside += max(dn, 0)
    return poc * T, b * T, a * T

prof_cache = {}
def comp(c, ds):
    key = (c, tuple(ds))
    if key not in prof_cache: prof_cache[key] = profile([b for d in ds for b in sess[c][d]])
    return prof_cache[key]

def run(N, B, setup):
    out = []
    for idx, d in enumerate(dates):
        c = fm[d]; own = sorted(sess[c]); k = own.index(d)
        if k < 2 * N: continue
        poc, vah, val = comp(c, own[k - N:k]); p2 = comp(c, own[k - 2 * N:k - N])
        reg = 'BALANCED' if p2[2] <= poc <= p2[1] else 'UP' if poc > p2[1] else 'DOWN'
        bars = sess[c][d]; bm = {b[0]: b for b in bars}
        if 570 not in bm: continue
        op = bm[570][1]; half = 'Y1' if idx < 250 else 'Y2'
        def add(t, side, stop, target, gate):
            if t not in bm: return
            r = sim(bm, t, side, stop, target)
            if r is None: return
            en, ex, why = r
            if side * (en - stop) <= 0: return
            if gate and side * (target - en) < side * (en - stop): return
            out.append(dict(date=d, half=half, side=side, why=why, gross=round(side * (ex - en) * PT, 2)))
        if setup == 'S1':
            if reg == 'BALANCED' and val <= op <= vah:
                for b in bars:
                    t = b[0] + 5
                    if not 600 <= t <= 900: continue
                    if b[2] >= vah and b[4] < vah: add(t, -1, b[2] + T, poc, True); break
                    if b[3] <= val and b[4] > val: add(t, 1, b[3] - T, poc, True); break
            continue
        br = brackets(bm, B)
        if setup == 'S2' and (op > vah or op < val):
            side = -1 if op > vah else 1
            for i in range(1, len(br)):
                a, b2 = br[i - 1], br[i]
                if b2[0] > 900: break
                if val < a[3] < vah and val < b2[3] < vah:
                    stop = (max(a[1], b2[1]) + T) if side == -1 else (min(a[2], b2[2]) - T)
                    add(b2[0], side, stop, val if side == -1 else vah, True); break
        if setup == 'S3' and reg in ('UP', 'DOWN'):
            side = 1 if reg == 'UP' else -1
            for i in range(1, len(br)):
                a, b2 = br[i - 1], br[i]
                if b2[0] > 900: break
                if (side == 1 and a[3] > vah and b2[3] > vah) or (side == -1 and a[3] < val and b2[3] < val):
                    add(b2[0], side, (vah - T) if side == 1 else (val + T), None, False); break
    return out

def st(ts, cost):
    net = [t['gross'] - cost for t in ts]
    if not net: return dict(n=0, net=0, pf=0, win=0, dd=0)
    gp = sum(x for x in net if x > 0); gl = -sum(x for x in net if x < 0)
    cum = pk = dd = 0
    for x in net: cum += x; pk = max(pk, cum); dd = max(dd, pk - cum)
    return dict(n=len(net), net=round(sum(net), 2), pf=round(gp / gl, 2) if gl else 99, win=round(100 * sum(x > 0 for x in net) / len(net), 1), dd=round(dd, 2))

grid = [('S1', N, 30) for N in (1, 2, 5)] + [(s, N, B) for s in ('S2', 'S3') for N in (1, 2, 5) for B in (15, 30, 60)]
R = {}
for s, N, B in grid:
    ts = run(N, B, s); base = st(ts, BASE); stall = st(ts, STRESS)
    y1 = st([t for t in ts if t['half'] == 'Y1'], STRESS); y2 = st([t for t in ts if t['half'] == 'Y2'], STRESS)
    ok = base['n'] >= 60 and y1['net'] > 0 and y2['net'] > 0 and base['pf'] > 1.2
    R[(s, N, B)] = dict(base=base, stress=stall, y1=y1, y2=y2, passbar=ok)
def nb(s, N, B):
    if s == 'S1': return [(s, n, 30) for n in (1, 2, 5) if abs((1, 2, 5).index(n) - (1, 2, 5).index(N)) == 1]
    i = (15, 30, 60).index(B); return [(s, N, b) for j, b in enumerate((15, 30, 60)) if abs(j - i) == 1]
print(f"{'variant':16s} {'tr':>4s} {'win%':>5s} {'net base':>9s} {'PF':>5s} {'maxDD':>8s} {'Y1 stress':>10s} {'Y2 stress':>10s}  verdict")
for k, r in R.items():
    s, N, B = k
    if r['passbar']:
        verdict = 'CANDIDATE' if all(R[x]['stress']['net'] > 0 for x in nb(*k)) else 'LUCKY'
    else: verdict = 'reject'
    r['verdict'] = verdict
    name = f"{s} N={N}" + ('' if s == 'S1' else f" B={B}")
    b = r['base']
    print(f"{name:16s} {b['n']:4d} {b['win']:5.1f} {b['net']:9.2f} {b['pf']:5.2f} {b['dd']:8.2f} {r['y1']['net']:10.2f} {r['y2']['net']:10.2f}  {verdict}")
json.dump({f"{k[0]}_N{k[1]}_B{k[2]}": r for k, r in R.items()}, open('vp_lit_v2_results.json', 'w'), indent=1)
