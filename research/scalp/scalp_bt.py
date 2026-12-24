"""Backtest of two scalp setups from an SMB Capital video (Jay, 2026-12-24), written as mechanical rules.
Data: MNQ 1-min RTH bars (CrossTrade GetBars dumps, bar-close UTC, front month by NT roll dates), 2024-12-16..2026-12-23.
Costs (per trade, 1 MNQ, $2/pt): base = 0.25 pt slippage on entry and on stop/time exits + $1.50; stress = 0.50 pt + $3.00.
Fills: stop-first on an ambiguous bar; a target needs one tick through. Entries 09:45-15:30 ET, flat at the 16:00 close,
one position at a time, max 3 trades per setup per day.

SECOND CHANCE (SC), short (mirror for long):
  range = the prior 30 bars (high H, low L). It counts as a consolidation if (H-L) <= 8 x the average bar range of those bars.
  break: a bar closes below L (one tick or more). Level = L.
  retest within 15 bars of the break: a bar's high comes within 2 ticks of the level (or above it) and the bar CLOSES back below the level.
  invalid if any bar closes above the level after the break (the breakdown failed).
  entry: short at the next bar open. stop = retest bar high + 1 tick. target = entry - k x risk.
ABC, long (mirror for short):
  A: the bar's low is the lowest of the prior 30 bars and the drop from the 30-bar high is >= 6 x the average bar range (a sharp leg).
  B: after A, a bar closes above EMA(9). B high = the highest high from then on until the pullback starts.
  C: the first bar whose high is below B high starts the pullback. C low = the lowest low of the pullback; if it reaches A's low, reset.
  entry: buy stop 1 tick above B high (open if it gaps through), after at least 1 pullback bar. stop = C low - 1 tick. target = k x risk.
  timeout: reset if there is no entry within 30 bars of A.
Usage: python scalp_bt.py <dump_dir> <out_dir>
"""
import json, sys, glob, math, csv, datetime as dt, collections
from zoneinfo import ZoneInfo
ET = ZoneInfo("America/New_York"); TICK, PV = 0.25, 2.0
ROLLS = [("2025-03-13","MNQ 03-25"),("2025-06-12","MNQ 06-25"),("2025-09-11","MNQ 09-25"),("2025-12-11","MNQ 12-25"),
         ("2026-03-12","MNQ 03-26"),("2026-06-11","MNQ 06-26"),("2026-09-10","MNQ 09-26"),("2026-12-10","MNQ 12-26"),("2099-01-01","MNQ 03-27")]
def front(d):
    for r, c in ROLLS:
        if d.isoformat() < r: return c
src, outd = sys.argv[1], sys.argv[2]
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
dates = [d for d in sorted(days) if len(days[d]) == 390 and all(k in days[d] for k in range(571, 961))]
FIRST, LAST = 15, 360   # entry bar index window: opens 09:45 .. before 15:30

def exit_sim(b, e, side, entry_px, stp, tgt, slip):
    """side +1 long / -1 short. Returns (exit_px, why, exit_idx)."""
    for i in range(e, 390):
        t, o, h, l, c, v = b[i]
        if side > 0:
            if l <= stp: return min(stp, o) - slip, "stop", i
            if h >= tgt + TICK: return tgt, "target", i
        else:
            if h >= stp: return max(stp, o) + slip, "stop", i
            if l <= tgt - TICK: return tgt, "target", i
        if i == 389: return c - side*slip, "close", i

def signals_sc(b, side):
    """Second Chance signals: list of (entry_idx, stop) ; entry at bar open."""
    out = []; i = 30
    while i < 389:
        win = b[i-30:i]; H = max(x[2] for x in win); L = min(x[3] for x in win)
        avg = sum(x[2]-x[3] for x in win)/30
        lvl = L if side < 0 else H
        brk = (b[i][4] < L - 1e-9) if side < 0 else (b[i][4] > H + 1e-9)
        if avg > 0 and (H-L) <= 8*avg and brk:
            j = i
            for j in range(i+1, min(i+16, 389)):
                t, o, h, l, c, v = b[j]
                if side < 0:
                    if c > lvl: break
                    if h >= lvl - 2*TICK and c < lvl: out.append((j+1, h + TICK)); break
                else:
                    if c < lvl: break
                    if l <= lvl + 2*TICK and c > lvl: out.append((j+1, l - TICK)); break
            i = max(j, i) + 1
            continue
        i += 1
    return out

def signals_abc(b, side):
    """ABC signals: list of (entry_idx, entry_px_trigger, stop). entry is a stop order at the trigger."""
    out = []; ema = None; emas = []
    for x in b:
        ema = x[4] if ema is None else (2/10)*x[4] + (8/10)*ema; emas.append(ema)
    i = 30
    while i < 389:
        win = b[i-30:i]; avg = sum(x[2]-x[3] for x in win)/30
        if side > 0: isA = b[i][3] < min(x[3] for x in win) and max(x[2] for x in win) - b[i][3] >= 6*avg
        else:        isA = b[i][2] > max(x[2] for x in win) and b[i][2] - min(x[3] for x in win) >= 6*avg
        if not (avg > 0 and isA): i += 1; continue
        a_ext = b[i][3] if side > 0 else b[i][2]; state = "A"; bx = None; cx = None; pb = 0; done = False
        for j in range(i+1, min(i+31, 389)):
            t, o, h, l, c, v = b[j]
            if state == "A":
                if (side > 0 and l < a_ext) or (side < 0 and h > a_ext): a_ext = l if side > 0 else h   # leg still extending
                if (side > 0 and c > emas[j]) or (side < 0 and c < emas[j]): state = "B"; bx = h if side > 0 else l
            elif state == "B":
                if side > 0:
                    if h > bx: bx = h
                    else: state = "C"; cx = l; pb = 1
                else:
                    if l < bx: bx = l
                    else: state = "C"; cx = h; pb = 1
            else:  # C: waiting for the break of B
                trig = bx + TICK if side > 0 else bx - TICK
                if (side > 0 and h >= trig) or (side < 0 and l <= trig):
                    if pb >= 1:
                        out.append((j, trig, (cx - TICK) if side > 0 else (cx + TICK))); done = True
                    break
                if side > 0:
                    cx = min(cx, l)
                    if cx <= a_ext: break
                else:
                    cx = max(cx, h)
                    if cx >= a_ext: break
                pb += 1
        i = j + 1 if done else i + 1
    return out

def run(setup, k, slip, fee, maxn=3):
    trades = []
    for d in dates:
        b = [days[d][m] for m in range(571, 961)]
        cand = []
        for side in (+1, -1):
            if setup == "SC":
                for e, stp in signals_sc(b, side): cand.append((e, side, None, stp))
            else:
                for e, trig, stp in signals_abc(b, side): cand.append((e, side, trig, stp))
        cand.sort(); busy = -1; n = 0
        for e, side, trig, stp in cand:
            if e <= busy or e < FIRST or e >= LAST or n >= maxn: continue
            o = b[e][1]
            if trig is None: entry = o + side*slip
            else: entry = (max(trig, o) if side > 0 else min(trig, o)) + side*slip
            risk = (entry - stp)*side
            if risk < 2*TICK: continue
            tgt = entry + side*k*risk; tgt = math.floor(tgt/TICK + 1e-9)*TICK if side > 0 else math.ceil(tgt/TICK - 1e-9)*TICK
            ex, why, xi = exit_sim(b, e, side, entry, stp, tgt, slip)
            net = (ex - entry)*side*PV - fee
            trades.append(dict(date=d.isoformat(), setup=setup, side="long" if side > 0 else "short", entry_et=(b[e][0]-dt.timedelta(minutes=1)).strftime("%H:%M"),
                               entry=entry, stop=stp, target=tgt, exit=ex, why=why, exit_et=b[xi][0].strftime("%H:%M"), risk_pts=round(risk, 2), net=round(net, 2)))
            busy = xi; n += 1
    return trades

def stats(tr):
    p = [t["net"] for t in tr]; w = [x for x in p if x > 0]; l = [x for x in p if x <= 0]
    eq = pk = dd = 0
    for x in p: eq += x; pk = max(pk, eq); dd = max(dd, pk - eq)
    return dict(trades=len(p), win_pct=round(100*len(w)/max(1, len(p)), 1), net=round(sum(p), 2),
                pf=round(sum(w)/abs(sum(l)), 2) if l and sum(l) else None, avg=round(sum(p)/max(1, len(p)), 2), maxdd=round(dd, 2))

if __name__ == "__main__":
    res = {"sessions": len(dates), "first": str(dates[0]), "last": str(dates[-1])}
    for setup in ("SC", "ABC"):
        for k in (1.0, 1.5, 2.0):
            tb = run(setup, k, 0.25, 1.50); ts = run(setup, k, 0.50, 3.00)
            key = f"{setup}_{k}R"
            res[key] = dict(all=stats(tb), stress=stats(ts)["net"],
                            y1=stats([t for t in tb if t["date"] < "2025-12-24"]), y2=stats([t for t in tb if t["date"] >= "2025-12-24"]),
                            long=stats([t for t in tb if t["side"] == "long"]), short=stats([t for t in tb if t["side"] == "short"]),
                            am=stats([t for t in tb if t["entry_et"] < "11:00"]), pm=stats([t for t in tb if t["entry_et"] >= "11:00"]),
                            gross_per_trade=round(sum(t["net"] + 1.5 for t in tb)/max(1, len(tb)), 2),
                            avg_risk_pts=round(sum(t["risk_pts"] for t in tb)/max(1, len(tb)), 2))
            with open(f"{outd}/{key}_trades.csv", "w", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(tb[0].keys()) if tb else ["date"]); w.writeheader(); [w.writerow(t) for t in tb]
    json.dump(res, open(f"{outd}/scalp_summary.json", "w"), indent=1)
    print(json.dumps(res, indent=1))
