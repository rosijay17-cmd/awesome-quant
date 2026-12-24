"""V3C entry-cutoff sweep (research only, V3C-AM idea; HALO V3C unchanged). Usage: python v3c_am_cutoff_sweep.py <dump_dir> <out.pkl>
2-year backtest of HALO's frozen V3C (1-min, exact rules) and a 15-min variant (V3C-15, research only).
Input: directory of CrossTrade GetBars JSON dumps (MNQ 1-min, ETH, bar-close UTC). Front month chosen by NT roll dates.
Usage: python v3c_backtest_2y.py <dump_dir> <out_dir>
V3C-15 choices (not HALO's; a new version): 15-min bars built from the 1-min bars (26 per RTH session), same EMA(alpha .2)
/session VWAP cross, low >= 3 bars back, 3 prior bars at/below VWAP, rising EMA, close > VWAP; ER over the last 20
15-min bars incl. the prior session (20 bars don't fit in one day); first signal only; no entry at/after 15:30;
same target = unit, stop = unit/3, slip/fees, stop-first fills.
"""
import json, sys, glob, math, csv, datetime as dt, collections
from zoneinfo import ZoneInfo
ET = ZoneInfo("America/New_York"); TICK, PV = 0.25, 2.0
ROLLS = [("2025-03-13","MNQ 03-25"),("2025-06-12","MNQ 06-25"),("2025-09-11","MNQ 09-25"),("2025-12-11","MNQ 12-25"),
         ("2026-03-12","MNQ 03-26"),("2026-06-11","MNQ 06-26"),("2026-09-10","MNQ 09-26"),("2026-12-10","MNQ 12-26"),("2099-01-01","MNQ 03-27")]
def front(d):
    for r, c in ROLLS:
        if d.isoformat() < r: return c
src = sys.argv[1]
days = collections.defaultdict(dict)
for f in glob.glob(src + "/*GetBars*.txt"):
    try: d = json.load(open(f))
    except Exception: continue
    if not str(d.get("instrument","")).startswith("MNQ") or d.get("period") != 1: continue
    for x in d["bars"]:
        t = dt.datetime.fromisoformat(x["time"][:19]).replace(tzinfo=dt.timezone.utc).astimezone(ET)
        m = t.hour*60 + t.minute
        if 570 < m <= 960 and front(t.date()) == d["instrument"]:
            days[t.date()][m] = (t, x["open"], x["high"], x["low"], x["close"], x["volume"])
ft = lambda v: math.floor((v + 1e-9)/TICK)*TICK
def sim(bars, sig, unit, slip, fee, step):
    e = sig+1; entry = bars[e][1]+slip; tgt = ft(entry+unit); stp = ft(entry-unit/3)
    for i in range(e, len(bars)):
        t,o,h,l,c,v = bars[i]
        if l <= stp: ex, why = min(stp,o)-slip, "stop"
        elif h >= tgt+TICK: ex, why = tgt, "target"
        elif i == len(bars)-1: ex, why = c-slip, "close"
        else: continue
        return dict(entry=entry, stop=stp, target=tgt, exit=ex, why=why, entry_et=(bars[e][0]-dt.timedelta(minutes=step)).strftime("%H:%M"),
                    exit_et=t.strftime("%H:%M"), net=(ex-entry)*PV-fee)
def run(bars, warm, cutoff, erhist, step):
    """bars: RTH bars for the day; erhist: closes before today (for 15m ER); returns record dict."""
    n = len(bars); ema=pv=vol=0.0; low=float("inf"); li=-1; es=[0]*n; vs=[0]*n
    closes = erhist + [b[4] for b in bars]; off = len(erhist)
    for j,(t,o,h,l,c,v) in enumerate(bars):
        if l < low: low, li = l, j
        vol += v; pv += v*(h+l+c)/3; vw = pv/vol
        ema = c if j == 0 else 0.2*c+0.8*ema; es[j], vs[j] = ema, vw
        if j < warm or j+1 >= cutoff: continue
        if not (li <= j-3 and ema > vw and es[j-1] <= vs[j-1] and es[j-2] <= vs[j-2] and es[j-3] <= vs[j-3]
                and ema > es[j-1] > es[j-2] > es[j-3] and c > vw): continue
        unit = vw-low
        if unit < 0.75: continue
        k = off+j
        if k < 20: return dict(status="STAND_DOWN", why="er_hist", sig=t.strftime("%H:%M"))
        path = sum(abs(closes[i]-closes[i-1]) for i in range(k-19, k+1))
        er = 0 if path == 0 else abs(c-closes[k-20])/path
        if er >= 0.30: return dict(status="STAND_DOWN", why="er", er=round(er,3), sig=t.strftime("%H:%M"))
        b = sim(bars, j, unit, 0.25, 1.50, step); s = sim(bars, j, unit, 0.50, 3.00, step)
        return dict(status="TRADE", sig=t.strftime("%H:%M"), er=round(er,3), unit=round(unit,2), stress=round(s["net"],2), **b)
    return dict(status="NO_SETUP")

import os
res={}
CUTS=[(60,"10:30"),(75,"10:45"),(90,"11:00"),(105,"11:15"),(120,"11:30"),(150,"12:00"),(360,"15:30 (V3C)")]
dates=[]
for d in sorted(days):
    m=days[d]
    if len(m)!=390 or any(k not in m for k in range(571,961)) or any(m[k][5]<=0 for k in m): continue
    dates.append(d)
for cut,lab in CUTS:
    rs=[]
    for d in dates:
        b1=[days[d][k] for k in range(571,961)]
        r=run(b1,8,cut,[],1); r["date"]=d.isoformat(); rs.append(r)
    res[lab]=rs

import pickle; pickle.dump(res,open(sys.argv[2],"wb"))
