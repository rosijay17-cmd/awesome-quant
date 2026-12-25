"""Shared loader + ORB C replica on NT MES 5-min ETH dumps (bar-close stamps). RTH logic 09:30-16:00 ET."""
import json, glob, datetime as dt, collections
from zoneinfo import ZoneInfo
ET = ZoneInfo('America/New_York'); TICK = 0.25; PT = 5.0
SRC = '/tmp/claude-0/s/369941300819/scratchpad/asia'

def load():
    per = collections.defaultdict(dict)  # contract -> {epoch_start: bar}
    for f in sorted(glob.glob(SRC + '/MES_*.json')):
        c = f.split('MES_')[1][:5]
        for b in json.load(open(f))['bars']:
            per[c][b['startEpoch']] = b
    # RTH sessions per contract: date -> list of (open_label_minute, o,h,l,c,v)
    sess = {}
    for c, bars in per.items():
        days = collections.defaultdict(list)
        for s in sorted(bars):
            b = bars[s]; t = dt.datetime.fromtimestamp(s / 1000, dt.timezone.utc).astimezone(ET)
            m = t.hour * 60 + t.minute
            if t.weekday() < 5 and 570 <= m < 960:
                days[t.date().isoformat()].append((m, b['open'], b['high'], b['low'], b['close'], b['volume']))
        sess[c] = {d: v for d, v in days.items() if len(v) >= 70}
    return sess

def front_map(sess):
    """date -> contract: earliest-ending contract whose data covers the date."""
    ends = {c: max(d) for c, d in sess.items()}
    out = {}
    for c in sorted(sess, key=lambda c: ends[c]):
        for d in sess[c]:
            out.setdefault(d, c)
    return out

def ema(vals, n=20):
    e = None; out = []
    for v in vals:
        e = v if e is None else e + 2 / (n + 1) * (v - e); out.append(e)
    return out

def orb_c(sess, fm, er_min=0.30):
    """Return list of trade dicts for ORB C on each front-month RTH date."""
    trades = []
    order = sorted(sess, key=lambda c: max(sess[c]))
    for ci, c in enumerate(order):
        days = sess[c]; own = sorted(days)
        # warm-up: prepend earlier contracts' RTH closes, back-adjusted at each overlap (NT loads same-contract history)
        hist = {d: days[d][-1][4] for d in own}; adj = 0.0; newer = c
        for older in reversed(order[:ci]):
            common = sorted(set(sess[older]) & set(sess[newer]))
            if not common: break
            adj += sess[newer][common[-1]][-1][4] - sess[older][common[-1]][-1][4]
            for d in sess[older]:
                if d not in hist: hist[d] = sess[older][d][-1][4] + adj
            newer = older
        hd = sorted(hist); em_all = dict(zip(hd, ema([hist[d] for d in hd])))
        dates = own
        for k, d in enumerate(dates):
            if fm.get(d) != c or k < 1: continue
            pk = hd[hd.index(d) - 1]
            if hd.index(d) < 20: continue
            bars = days[d]; bm = {b[0]: b for b in bars}
            orb = [bm.get(m) for m in range(570, 600, 5)]
            if None in orb: continue
            H = max(b[2] for b in orb); L = min(b[3] for b in orb); mid = (H + L) / 2
            last = orb[-1][4]; w = (H - L) / last * 100
            if not 0.15 <= w <= 0.80: continue
            side = 1 if hist[pk] > em_all[pk] else -1
            pdh = max(b[2] for b in days[dates[k - 1]]); pdl = min(b[3] for b in days[dates[k - 1]])
            o930 = orb[0][1]; den = abs(orb[0][4] - orb[0][1]); prev = orb[0][4]
            for b in bars:
                if 575 <= b[0] < 600: den += abs(b[4] - prev); prev = b[4]
            entry = None
            for b in bars:
                if b[0] < 600: continue
                den += abs(b[4] - prev); prev = b[4]
                if b[0] > 715: break
                er = abs(b[4] - o930) / den if den else 0
                if er < er_min: continue
                if (side == 1 and b[4] > H and b[4] > pdh) or (side == -1 and b[4] < L and b[4] < pdl):
                    entry = b; break
            if not entry: continue
            en = entry[4]; R = abs(en - mid); tgt = en + side * 2 * R; stop = mid; be = False; px = None; why = None
            for b in bars:
                if b[0] <= entry[0]: continue
                hi, lo = b[2], b[3]
                hs = lo <= stop if side == 1 else hi >= stop
                ht = hi >= tgt if side == 1 else lo <= tgt
                if hs: px, why = stop, ('be' if be else 'stop') + ('_amb' if ht else ''); break
                if ht: px, why = tgt, 'target'; break
                if b[0] >= 945: px, why = b[4], 'time'; break
                if (side == 1 and hi >= en + R) or (side == -1 and lo <= en - R): be = True; stop = en
            if px is None: px, why = bars[-1][4], 'eod'
            trades.append(dict(date=d, contract=c, side=side, entry=en, stop0=mid, target=tgt, R=R, exit=px, why=why,
                               gross=round((px - en) * side * PT, 2), entry_min=entry[0]))
    return sorted(trades, key=lambda t: t['date'])

def profile(bars, va=0.70):
    """Volume-at-price from 5-min bars: each bar's volume spread evenly over its tick range."""
    vol = collections.Counter()
    for _, o, h, l, c, v in bars:
        lo, hi = round(l / TICK), round(h / TICK); n = hi - lo + 1
        for p in range(lo, hi + 1): vol[p] += v / n
    poc = max(vol, key=lambda p: (vol[p], -abs(p)))
    tot = sum(vol.values()); inside = vol[poc]; a = b = poc
    while inside < va * tot:
        up = vol.get(b + 1, 0) + vol.get(b + 2, 0); dn = vol.get(a - 1, 0) + vol.get(a - 2, 0)
        if up >= dn: b += 2; inside += up
        else: a -= 2; inside += dn
    return poc * TICK, b * TICK, a * TICK  # POC, VAH, VAL
