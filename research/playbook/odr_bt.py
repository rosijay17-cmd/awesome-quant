"""Python replica of OdrV1 (research/playbook/OdrV1.cs) on NT8 5-minute bars (bar-close timestamps).
Fills: entry stop fills on the next bar if its range reaches the stop price (gap: at the open), +1 tick slippage.
Stop/target checked bar by bar; a bar that touches both counts as a stop. Time exit at the 15:45 bar close.
"""
import csv, sys, math, json
from datetime import datetime, timezone, timedelta, date
from zoneinfo import ZoneInfo
from collections import defaultdict

ET = ZoneInfo('America/New_York')
D = '/tmp/claude-0/s/369941300819/scratchpad/odr/'
WINDOWS = {  # front-month ET date ranges (inclusive)
    '03-26': (date(2025, 12, 11), date(2026, 3, 11)),
    '06-26': (date(2026, 3, 12), date(2026, 6, 10)),
    '09-26': (date(2026, 6, 11), date(2026, 9, 10)),
    '12-26': (date(2026, 9, 11), date(2026, 12, 10)),
    '03-27': (date(2026, 12, 11), date(2026, 12, 21)),
}
TICK, PV, FEE = 0.25, 2.0, 1.24

DEF = dict(DriveMinPct=0.8, DriveEndHm=1030, MinRetraceFib=0.5, StopFib=0.618, StopBufTicks=8, TgtBufTicks=7,
           MinRR=1.8, WinStartHm=1015, WinEndHm=1155, UseSma=1, SmaPeriod=14, BeR=0.0, AllowLong=1, AllowShort=1,
           Slip=1)


def load(c):
    out = []
    for r in csv.reader(open(D + f'bars_{c}.csv')):
        ep = int(r[0]); o, h, l, cl = map(float, r[1:5])
        tc = datetime.fromtimestamp(ep / 1000, timezone.utc).astimezone(ET)
        out.append((tc, o, h, l, cl))
    return out


def sma15(bars, period):
    """returns list of (close_time, sma, prev_sma) for completed 15m bars built from 5m bars."""
    groups = {}
    for tc, o, h, l, c in bars:
        ts = tc - timedelta(minutes=5)
        k = ts.replace(minute=ts.minute // 15 * 15, second=0, microsecond=0)
        groups.setdefault(k, []).append((tc, c))
    keys = sorted(groups)
    closes, res = [], []
    for k in keys:
        g = groups[k]
        closes.append(g[-1][1])
        if len(closes) >= period + 1:
            s = sum(closes[-period:]) / period
            p = sum(closes[-period - 1:-1]) / period
            res.append((k + timedelta(minutes=15), s, p))
    return res


def run(P, contracts=None, log=False):
    trades = []
    for c, (d0, d1) in WINDOWS.items():
        if contracts and c not in contracts: continue
        bars = load(c)
        sm = sma15(bars, P['SmaPeriod'])
        si = 0
        byday = defaultdict(list)
        for b in bars:
            ts = b[0] - timedelta(minutes=5)
            hm = ts.hour * 100 + ts.minute
            if 930 <= hm <= 1555 and d0 <= ts.date() <= d1:
                byday[ts.date()].append((hm,) + b)
        smi = {t: (s, p) for t, s, p in sm}
        smt = sorted(smi)
        import bisect
        for day in sorted(byday):
            B = byday[day]
            tr = day_sim(B, P, smt, smi)
            if tr:
                tr['contract'] = c; tr['date'] = str(day)
                trades.append(tr)
    return trades


def sma_at(t, smt, smi):
    import bisect
    i = bisect.bisect_right(smt, t) - 1
    return smi[smt[i]] if i >= 0 else (None, None)


def day_sim(B, P, smt, smi):
    hi = lo = None
    dnH = dnL = upH = upL = None
    dnLi = upHi = -1
    rhDn = rlUp = None; rhDni = rlUpi = -1
    deadDn = deadUp = False
    pending = None
    for i, (hm, tc, o, h, l, c) in enumerate(B):
        # 1) pending stop order from previous bar
        if pending:
            side, ent, stp, tgt, risk, sig_hm = pending
            pending = None
            filled = (l <= ent) if side == 'S' else (h >= ent)
            if filled:
                px = min(ent, o) if side == 'S' else max(ent, o)
                px = px - P['Slip'] * TICK if side == 'S' else px + P['Slip'] * TICK
                return manage(B, i, side, px, stp, tgt, risk, P, sig_hm, hm)
        if i == 0:
            hi, lo = h, l
            dnH, dnL, dnLi = h, l, i
            upL, upH, upHi = l, h, i
            continue
        hi = max(hi, h); lo = min(lo, l)
        if hm <= P['DriveEndHm'] and l < dnL:
            dnL = l; dnH = max(dnH, hi); dnLi = i; rhDn = None; deadDn = False
        if hm <= P['DriveEndHm'] and h > upH:
            upH = h; upL = min(upL, lo); upHi = i; rlUp = None; deadUp = False
        inWin = P['WinStartHm'] <= hm <= P['WinEndHm']
        s, sp = sma_at(tc, smt, smi)
        # short
        dn = dnH - dnL
        if dn > 0 and dn / dnH * 100 >= P['DriveMinPct'] and i > dnLi and not deadDn:
            stp = round((dnL + P['StopFib'] * dn + P['StopBufTicks'] * TICK) / TICK) * TICK
            if h >= stp:
                deadDn = True
            else:
                prev = rhDn
                if rhDn is None or h > rhDn: rhDn, rhDni = h, i
                f = (rhDn - dnL) / dn
                lowerHigh = prev is not None and i > rhDni and h < rhDn
                smaOk = P['UseSma'] == 0 or (s is not None and c < s and s < sp)
                ent = l - TICK; tgt = dnL + P['TgtBufTicks'] * TICK
                risk = stp - ent; rew = ent - tgt
                if P['AllowShort'] and inWin and f >= P['MinRetraceFib'] and lowerHigh and c < o and smaOk \
                        and risk > 0 and rew / risk >= P['MinRR']:
                    pending = ('S', ent, stp, tgt, risk, hm)
                    continue
        up = upH - upL
        if up > 0 and up / upL * 100 >= P['DriveMinPct'] and i > upHi and not deadUp:
            stp = round((upH - P['StopFib'] * up - P['StopBufTicks'] * TICK) / TICK) * TICK
            if l <= stp:
                deadUp = True
            else:
                prev = rlUp
                if rlUp is None or l < rlUp: rlUp, rlUpi = l, i
                f = (upH - rlUp) / up
                higherLow = prev is not None and i > rlUpi and l > rlUp
                smaOk = P['UseSma'] == 0 or (s is not None and c > s and s > sp)
                ent = h + TICK; tgt = upH - P['TgtBufTicks'] * TICK
                risk = ent - stp; rew = tgt - ent
                if P['AllowLong'] and inWin and f >= P['MinRetraceFib'] and higherLow and c > o and smaOk \
                        and risk > 0 and rew / risk >= P['MinRR']:
                    pending = ('L', ent, stp, tgt, risk, hm)
    return None


def manage(B, i, side, px, stp, tgt, risk, P, sig_hm, fill_hm):
    sgn = -1 if side == 'S' else 1
    be = False
    for j in range(i, len(B)):
        hm, tc, o, h, l, c = B[j]
        hitS = (h >= stp) if side == 'S' else (l <= stp)
        hitT = (l <= tgt) if side == 'S' else (h >= tgt)
        if hitS:
            ex = max(stp, o) if side == 'S' and j > i else (min(stp, o) if j > i else stp)
            ex = ex + TICK * P['Slip'] if side == 'S' else ex - TICK * P['Slip']
            why = 'BE' if be else 'stop'
            break
        if hitT:
            ex, why = tgt, 'target'; break
        if hm == 1545:
            ex, why = c, 'time'; break
        if P['BeR'] > 0 and not be:
            if (side == 'S' and l <= px - P['BeR'] * risk) or (side == 'L' and h >= px + P['BeR'] * risk):
                stp, be = px, True
    else:
        ex, why = B[-1][5], 'eod'
    pts = (ex - px) * sgn
    return dict(side=side, sig=sig_hm, fill=fill_hm, entry=px, stop0=None, target=tgt, exit=ex, why=why,
                pts=pts, usd=pts * PV - FEE, risk_pts=risk)


def stats(T):
    if not T: return dict(n=0, net=0)
    pnl = [t['usd'] for t in T]
    eq = pk = dd = 0
    for p in pnl:
        eq += p; pk = max(pk, eq); dd = max(dd, pk - eq)
    w = [p for p in pnl if p > 0]; ls = [p for p in pnl if p <= 0]
    return dict(n=len(T), net=round(sum(pnl), 2), win=round(len(w) / len(T) * 100, 1),
                pf=round(sum(w) / -sum(ls), 2) if ls and sum(ls) < 0 else None,
                avg=round(sum(pnl) / len(T), 2), maxdd=round(dd, 2),
                shorts=sum(1 for t in T if t['side'] == 'S'), longs=sum(1 for t in T if t['side'] == 'L'))


if __name__ == '__main__':
    P = dict(DEF)
    for a in sys.argv[1:]:
        k, v = a.split('='); P[k] = type(DEF[k])(float(v)) if isinstance(DEF[k], int) else float(v)
    T = run(P)
    print(json.dumps(stats(T)))
    for t in T: print(t['date'], t['contract'], t['side'], t['sig'], t['fill'], round(t['entry'], 2), round(t['exit'], 2), t['why'], round(t['usd'], 2))
