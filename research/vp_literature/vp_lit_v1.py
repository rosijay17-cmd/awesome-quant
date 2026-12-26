"""VP-LIT V1 engine. Implements PROTOCOL.md exactly (sha256 8604e455...73af). Offline research only."""
import sys, collections
sys.path.insert(0, '/home/user/awesome-quant/research/volume_profile')
import vp_common as v
T = v.TICK; PT = v.PT; BASE = 3.74; STRESS = BASE + 2.50
sess = v.load(); fm = v.front_map(sess); dates = sorted(fm)

def regime(p1, p2):
    poc1 = p1[0]; vah2, val2 = p2[1], p2[2]
    return 'BALANCED' if val2 <= poc1 <= vah2 else 'UP' if poc1 > vah2 else 'DOWN'

def sim(bm, start, side, stop, target):
    """enter at open of bar `start`; walk bars to the 15:50 bar close."""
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

def brackets(bm):
    out = []
    for s in range(570, 960, 30):
        bs = [bm.get(m) for m in range(s, s + 30, 5)]
        if None in bs: break
        out.append((s + 30, max(b[2] for b in bs), min(b[3] for b in bs), bs[-1][4]))
    return out  # (close_minute, high, low, close)

trades = collections.defaultdict(list); regimes = collections.Counter()
for idx, d in enumerate(dates):
    c = fm[d]; own = sorted(sess[c]); k = own.index(d)
    if k < 2: continue
    p1 = v.profile(sess[c][own[k - 1]]); p2 = v.profile(sess[c][own[k - 2]])
    poc, vah, val = p1; reg = regime(p1, p2); regimes[reg] += 1
    bars = sess[c][d]; bm = {b[0]: b for b in bars}
    if 570 not in bm: continue
    op = bm[570][1]; br = brackets(bm); half = 'Y1' if idx < 250 else 'Y2'
    def add(name, sig_close, side, stop, target, gate):
        if sig_close + 5 > 955 or sig_close not in bm: return
        r = sim(bm, sig_close, side, stop, target)
        if r is None: return
        en, ex, why = r
        if gate and target is not None and side * (target - en) < side * (en - stop): return 'gated'
        if side * (en - stop) <= 0: return 'gated'
        trades[name].append(dict(date=d, half=half, reg=reg, side=side, entry=en, exit=ex, why=why, t=sig_close, gross=round(side * (ex - en) * PT, 2)))
        return 'ok'
    # S1 fade
    if reg == 'BALANCED' and val <= op <= vah:
        for b in bars:
            close_t = b[0] + 5
            if not 600 <= close_t <= 900: continue
            if b[2] >= vah and b[4] < vah:
                res = add('S1_fade', close_t, -1, b[2] + T, poc, True); break
            if b[3] <= val and b[4] > val:
                res = add('S1_fade', close_t, 1, b[3] - T, poc, True); break
    # S2 80% rule
    if op > vah or op < val:
        side = -1 if op > vah else 1
        for i in range(1, len(br)):
            a, b2 = br[i - 1], br[i]
            if b2[0] > 900: break
            if val < a[3] < vah and val < b2[3] < vah:
                stop = (max(a[1], b2[1]) + T) if side == -1 else (min(a[2], b2[2]) - T)
                add('S2_80pct', b2[0], side, stop, val if side == -1 else vah, True); break
    # S3 acceptance
    if reg in ('UP', 'DOWN'):
        side = 1 if reg == 'UP' else -1
        for i in range(1, len(br)):
            a, b2 = br[i - 1], br[i]
            if b2[0] > 900: break
            if (side == 1 and a[3] > vah and b2[3] > vah) or (side == -1 and a[3] < val and b2[3] < val):
                add('S3_accept', b2[0], side, (vah - T) if side == 1 else (val + T), None, False); break
# combined = first entry of the day
byday = collections.defaultdict(list)
for n in ('S1_fade', 'S2_80pct', 'S3_accept'):
    for t in trades[n]: byday[t['date']].append(t)
trades['COMBINED'] = [min(ts, key=lambda t: t['t']) for d, ts in sorted(byday.items())]
orb = [dict(date=t['date'], half='Y1' if dates.index(t['date']) < 250 else 'Y2', gross=t['gross'], side=t['side'], why=t['why']) for t in v.orb_c(sess, fm) if t['date'] in fm]
trades['ORB_C_ref'] = orb

def stats(ts, cost):
    net = [t['gross'] - cost for t in ts]
    if not net: return '0 trades'
    w = sum(x > 0 for x in net); gp = sum(x for x in net if x > 0); gl = -sum(x for x in net if x < 0)
    cum = pk = dd = 0
    for x in net: cum += x; pk = max(pk, cum); dd = max(dd, pk - cum)
    return f"{len(net):3d} tr  win {100*w/len(net):5.1f}%  net {sum(net):9.2f}  PF {gp/gl if gl else float('inf'):5.2f}  maxDD {dd:8.2f}  $/tr {sum(net)/len(net):7.2f}"
print('regimes', dict(regimes))
for n in ('S1_fade', 'S2_80pct', 'S3_accept', 'COMBINED', 'ORB_C_ref'):
    ts = trades[n]
    print(f'== {n}  exits {dict(collections.Counter(t["why"] for t in ts))}  long/short {sum(t["side"]==1 for t in ts)}/{sum(t["side"]==-1 for t in ts)}')
    for lab, cost in (('base', BASE), ('stress', STRESS)):
        print(f'  {lab:6s} ALL', stats(ts, cost))
        for h in ('Y1', 'Y2'): print(f'  {lab:6s} {h} ', stats([t for t in ts if t['half'] == h], cost))
import json; json.dump({k: v_ for k, v_ in trades.items()}, open('vp_lit_v1_trades.json', 'w'), indent=1)
