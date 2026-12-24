"""Asia high/low sweep study on MES 5-minute ETH bars (NinjaTrader export via CrossTrade GetBars).

Sessions (ET, by bar OPEN time): Asia 18:00-02:00, London 02:00-08:00, NY window 09:30-11:00, RTH 09:30-16:00.
A day counts only if the 09:30 open is INSIDE the Asia range (otherwise there is nothing to "sweep").
High sweep: a 5-min bar in the NY window trades above the Asia high. Low sweep: mirror.
Depth: furthest point past the Asia extreme before the snap-back (or before 11:00).
Snap-back: first 5-min CLOSE back inside the Asia range after the sweep; bars counted from the sweep bar.
Outcome of the FIRST sweep of the day:
  reversal      = snapped back AND later reached the opposite Asia extreme by 16:00
  failed_only   = snapped back, did not reach the other side
  continuation  = no close back inside before 11:00
Commitment: max travel the other way after the snap-back close, to 16:00, in Asia-range units.
Usage: python asia_sweep_study.py <dir with MES_*.json> <out_dir>
"""
import json, glob, os, sys, datetime as dt, collections, csv
from zoneinfo import ZoneInfo
ET = ZoneInfo("America/New_York")
src, out = sys.argv[1], sys.argv[2]

# front-month ownership by ET trade date (same windows as the ORB C backtests)
FRONT = [("03-25", 20241212), ("06-25", 20250313), ("09-25", 20250612), ("12-25", 20250911),
         ("03-26", 20251211), ("06-26", 20260312), ("09-26", 20260611), ("12-26", 20260914), ("END", 20261217)]
def owner(ymd):
    for (c, a), (_, b) in zip(FRONT, FRONT[1:]):
        if a <= ymd < b: return c
    return None

bars = {}
for f in sorted(glob.glob(os.path.join(src, "MES_*.json"))):
    c = os.path.basename(f)[4:9]
    for x in json.load(open(f))["bars"]:
        close = dt.datetime.fromisoformat(x["time"][:19]).replace(tzinfo=dt.timezone.utc).astimezone(ET)
        op = close - dt.timedelta(minutes=5)
        td = (op + dt.timedelta(hours=6)).date()          # 18:00 ET belongs to next trade date
        ymd = td.year * 10000 + td.month * 100 + td.day
        if owner(ymd) != c: continue
        bars[(ymd, op)] = (op, x["open"], x["high"], x["low"], x["close"], x["volume"])
days = collections.defaultdict(list)
for (ymd, _), b in bars.items(): days[ymd].append(b)
for k in days: days[k].sort()
ymds = sorted(days)

def hm(t): return t.hour * 100 + t.minute
def seg(bs, a, b, overnight=False):
    if overnight: return [x for x in bs if hm(x[0]) >= a or hm(x[0]) < b]
    return [x for x in bs if a <= hm(x[0]) < b]

# daily session closes (17:00 ET) -> EMA20; prior RTH high/low
closes, ema, prev = [], None, {}
for y in ymds:
    bs = days[y]; rth = seg(bs, 930, 1600)
    prev[y] = dict(ema=ema, close=closes[-1] if closes else None)
    c = bs[-1][4]; closes.append(c)
    ema = c if ema is None else ema + (c - ema) * 2 / 21
rows = []
for i, y in enumerate(ymds):
    if i == 0: continue
    bs = days[y]
    asia = [x for x in bs if hm(x[0]) >= 1800 or hm(x[0]) < 200]
    lon, pre, ny, rth = seg(bs, 200, 800), seg(bs, 800, 930), seg(bs, 930, 1100), seg(bs, 930, 1600)
    if len(asia) < 60 or len(rth) < 70 or not lon: continue      # skip holidays / short days
    AH, AL = max(x[2] for x in asia), min(x[3] for x in asia); AR = AH - AL
    if AR <= 0: continue
    o930 = rth[0][1]
    yp = ymds[i - 1]; ph, pl = (max(x[2] for x in seg(days[yp], 930, 1600)), min(x[3] for x in seg(days[yp], 930, 1600))) if seg(days[yp], 930, 1600) else (None, None)
    pos = (o930 - AL) / AR
    r = dict(date=y, dow=dt.date(y // 10000, y // 100 % 100, y % 100).strftime("%a"), year="Y1" if y < 20251211 else "Y2",
             asia_range=round(AR, 2), asia_trend="up" if asia[-1][4] > asia[0][1] else "down",
             london_took=("both" if max(x[2] for x in lon) > AH and min(x[3] for x in lon) < AL else
                          "high" if max(x[2] for x in lon) > AH else "low" if min(x[3] for x in lon) < AL else "none"),
             open_pos=round(pos, 3),
             gap=("above_PDH" if ph and o930 > ph else "below_PDL" if pl and o930 < pl else "inside_PD"),
             ema_side=("above" if prev[y]["ema"] and prev[y]["close"] > prev[y]["ema"] else "below"),
             news_proxy=0)
    b830 = [x for x in pre if hm(x[0]) == 830]; others = [x[2] - x[3] for x in pre if hm(x[0]) != 830]
    if b830 and others:
        others.sort(); med = others[len(others) // 2]
        r["news_proxy"] = int((b830[0][2] - b830[0][3]) > 2.5 * max(med, 0.25))
    if not (AL < o930 < AH):
        r["result"] = "open_outside_asia"
        up = o930 >= AH; lvl, opp, mid = (AH, AL, (AH + AL) / 2) if up else (AL, AH, (AH + AL) / 2)
        r["out_side"] = "above_asia" if up else "below_asia"
        r["out_dist_asia_units"] = round(((o930 - AH) if up else (AL - o930)) / AR, 2)
        touch = next((k for k, x in enumerate(ny) if (x[3] <= AH if up else x[2] >= AL)), None)
        rejoin = next((k for k, x in enumerate(ny) if (x[4] < AH if up else x[4] > AL)), None)
        if rejoin is not None:
            after = [x for x in rth if x[0] > ny[rejoin][0]]
            r["out_result"] = ("rejoin_full" if any((x[3] < AL) if up else (x[2] > AH) for x in after) else
                               "rejoin_mid" if any((x[3] <= mid) if up else (x[2] >= mid) for x in after) else "rejoin_shallow")
            r["out_rejoin_time"] = ny[rejoin][0].strftime("%H:%M")
        else:
            r["out_result"] = "retest_held" if touch is not None else "never_touched"
        away = max(((x[2] - o930) if up else (o930 - x[3])) for x in rth)
        r["out_run_away_asia_units"] = round(away / AR, 2)
        r["out_rth_close_dir"] = "away" if ((rth[-1][4] > o930) if up else (rth[-1][4] < o930)) else "back"
        rows.append(r); continue
    hi_i = next((k for k, x in enumerate(ny) if x[2] > AH), None)
    lo_i = next((k for k, x in enumerate(ny) if x[3] < AL), None)
    r["swept"] = "both" if hi_i is not None and lo_i is not None else "high" if hi_i is not None else "low" if lo_i is not None else "neither"
    if r["swept"] == "neither":
        r["result"] = "no_sweep"; rows.append(r); continue
    side = "high" if (lo_i is None or (hi_i is not None and hi_i <= lo_i)) else "low"
    k0 = hi_i if side == "high" else lo_i
    r["first_side"] = side; r["sweep_time"] = ny[k0][0].strftime("%H:%M")
    lvl, opp = (AH, AL) if side == "high" else (AL, AH)
    rest = [x for x in rth if x[0] >= ny[k0][0]]
    snap, ext = None, 0.0
    for k, x in enumerate(rest):
        ext = max(ext, (x[2] - AH) if side == "high" else (AL - x[3]))
        inside = x[4] < AH if side == "high" else x[4] > AL
        if inside and hm(x[0]) < 1100: snap = k; break
        if hm(x[0]) >= 1100: break
    r["depth_pts"] = round(ext, 2); r["depth_pct_asia"] = round(ext / AR * 100, 1)
    if snap is None:
        after = [x for x in rth if x[0] >= ny[k0][0]]
        run = max((x[2] - AH) if side == "high" else (AL - x[3]) for x in after)
        r.update(result="continuation", snap_bars="", commit_asia_units="", reached_opposite=0,
                 continuation_run_asia_units=round(run / AR, 2))
    else:
        sc = rest[snap][4]; after = rest[snap + 1:]
        travel = max([(sc - x[3]) if side == "high" else (x[2] - sc) for x in after] or [0])
        reached = int(any((x[3] < opp) if side == "high" else (x[2] > opp) for x in after))
        r.update(snap_bars=snap + 1, commit_asia_units=round(max(travel, 0) / AR, 2), reached_opposite=reached,
                 result="reversal" if reached else "failed_only", continuation_run_asia_units="")
    rows.append(r)

os.makedirs(out, exist_ok=True)
keys = ["date", "year", "dow", "asia_range", "asia_trend", "london_took", "open_pos", "gap", "ema_side", "news_proxy",
        "result", "swept", "first_side", "sweep_time", "depth_pts", "depth_pct_asia", "snap_bars", "commit_asia_units",
        "reached_opposite", "continuation_run_asia_units",
        "out_side", "out_dist_asia_units", "out_result", "out_rejoin_time", "out_run_away_asia_units", "out_rth_close_dir"]
with open(os.path.join(out, "asia_sweep_days.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=keys); w.writeheader()
    for r in rows: w.writerow({k: r.get(k, "") for k in keys})
print(len(ymds), "trade dates loaded;", len(rows), "days analysed ->", os.path.join(out, "asia_sweep_days.csv"))
