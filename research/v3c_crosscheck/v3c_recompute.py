"""Independent re-computation of HALO's frozen V3CForwardPaperResearch (NT8 indicator, read 2026-12-24) from
NinjaTrader 1-minute MNQ bars exported by CrossTrade GetBars (timestamps = bar CLOSE, UTC).
Mirrors the indicator line by line: long-only, first qualifying EMA(5-ish, alpha .2)/VWAP cross only, ER(20) < 0.30 gate,
target = entry + unit, stop = entry - unit/3, base slip 0.25 pt + $1.50 fee, stress slip 0.50 pt + $3.00 fee.
Usage: python v3c_recompute.py <bars.json> <YYYY-MM-DD> [out.csv] [--last-entry HH:MM]
--last-entry 11:00 = V3C-AM (research only, Jay 2026-12-24): only entries that open before 11:00 ET; a later first cross = NO_SETUP.
"""
import json, sys, math, datetime as dt
from zoneinfo import ZoneInfo
ET = ZoneInfo("America/New_York"); TICK, PV = 0.25, 2.0
args = sys.argv[1:]; CUT = 360
if "--last-entry" in args:
    i = args.index("--last-entry"); hh, mm = map(int, args[i+1].split(":")); CUT = hh*60 + mm - 570; del args[i:i+2]
src, day = args[0], dt.date.fromisoformat(args[1]); out = args[2] if len(args) > 2 else None
raw = json.load(open(src)); raw = raw.get("bars", raw)
bars = []
for x in raw:
    t = dt.datetime.fromisoformat(x["time"][:19]).replace(tzinfo=dt.timezone.utc).astimezone(ET)
    m = t.hour * 60 + t.minute
    if t.date() == day and 570 < m <= 960: bars.append((t, x["open"], x["high"], x["low"], x["close"], x["volume"]))
bars.sort()
def ft(v): return math.floor((v + 1e-9) / TICK) * TICK
def rec(**k): return k
ok = len(bars) == 390 and all(b[0].hour * 60 + b[0].minute == 571 + i and b[5] > 0 for i, b in enumerate(bars))
if not ok:
    r = rec(date=str(day), status="SKIP", reason=f"incomplete_RTH_{len(bars)}_bars")
else:
    ema = pv = vol = 0.0; low = float("inf"); li = -1; es = [0] * 390; vs = [0] * 390; sig = -1; unit = er = float("nan")
    for j, (t, o, h, l, c, v) in enumerate(bars):
        if l < low: low, li = l, j
        vol += v; pv += v * (h + l + c) / 3; vw = pv / vol
        ema = c if j == 0 else 0.2 * c + 0.8 * ema; es[j], vs[j] = ema, vw
        if j < 8 or j + 1 >= CUT: continue
        if not (li <= j - 3 and ema > vw and es[j-1] <= vs[j-1] and es[j-2] <= vs[j-2] and es[j-3] <= vs[j-3]
                and ema > es[j-1] > es[j-2] > es[j-3] and c > vw): continue
        unit = vw - low
        if unit < 0.75: continue
        sig = j
        if j >= 20:
            path = sum(abs(bars[k][4] - bars[k-1][4]) for k in range(j - 19, j + 1))
            er = 0 if path == 0 else abs(c - bars[j-20][4]) / path
        break
    def sim(slip, fee):
        e = sig + 1; entry = bars[e][1] + slip; tgt = ft(entry + unit); stp = ft(entry - unit / 3)
        for i in range(e, 390):
            t, o, h, l, c, v = bars[i]
            if l <= stp: ex, why = min(stp, o) - slip, "stop"
            elif h >= tgt + TICK: ex, why = tgt, "target"
            elif i == 389: ex, why = c - slip, "session_close"
            else: continue
            g = (ex - entry) * PV
            return dict(entry_et=(bars[e][0] - dt.timedelta(minutes=1)).strftime("%H:%M"), entry=entry, stop=stp, target=tgt,
                        exit_et=t.strftime("%H:%M"), exit=ex, why=why, hold=i - e + 1, risk=(entry - stp) * PV, gross=g, net=g - fee)
    if sig < 0: r = rec(date=str(day), status="NO_SETUP", reason="no_qualifying_baseline_cross")
    elif sig < 20: r = rec(date=str(day), status="STAND_DOWN", reason="insufficient_ER_history", signal_et=bars[sig][0].strftime("%H:%M"))
    elif er >= 0.30: r = rec(date=str(day), status="STAND_DOWN", reason="ER_at_or_above_0.30", signal_et=bars[sig][0].strftime("%H:%M"), er=round(er, 4), unit=round(unit, 4))
    else:
        b, s = sim(0.25, 1.50), sim(0.50, 3.00)
        r = rec(date=str(day), status="VIRTUAL_TRADE", reason="first_cross_ER_below_0.30", signal_et=bars[sig][0].strftime("%H:%M"),
                er=round(er, 4), unit=round(unit, 4), **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in b.items()},
                stress_net=round(s["net"], 2), stress_why=s["why"])
print(json.dumps(r))
if out:
    import csv, os
    keys = ["date","status","reason","signal_et","er","unit","entry_et","entry","stop","target","exit_et","exit","why","hold","risk","gross","net","stress_net","stress_why"]
    new = not os.path.exists(out)
    with open(out, "a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        if new: w.writeheader()
        w.writerow({k: r.get(k, "") for k in keys})
