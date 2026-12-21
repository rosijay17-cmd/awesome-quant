# Playbook setup: ODR — Opening-Drive Retrace Rejection

Status: **PARKED 2026-12-21** (Jay: "Stay focused on ORB for now"). One-year backtest did not support the short thesis (see ODR_backtest_2026.md); long-mirror 2025 test not run. Draft created 2026-12-21 after Jay's MNQ short.
Not a strategy. Nothing automated trades this. Trade count starts at 1 (the example below).
Before it can become a coded strategy it must pass the validation plan at the bottom.

## The idea in one line

After a hard opening drive, price usually retraces part of the move. Sell the first
failed retrace into a zone where three different reasons to be a seller overlap, with the
stop beyond the zone and the target just in front of the drive's extreme.

Analogy: a ball thrown at the floor bounces up, but each bounce is lower. We wait for the
bounce to stall under the ceiling (the zone), and only act once it has clearly started back down.

## Rules (short version; mirror everything for longs after an opening drive up)

1. **Opening drive.** Between 09:30 and 10:30 ET price drives down from the opening high to
   a low. Size: at least ~0.8% of price (MNQ) — *threshold to be tested*.
   Drive high H = highest high from 09:30 to the low; drive low L.
2. **Retrace zone.** 50% to 61.8% of the drive, measured from L:
   `Z50 = L + 0.5*(H-L)`, `Z618 = L + 0.618*(H-L)`.
3. **Confluence (at least one, ideally two) inside or just above the zone:**
   - a broken pre-open level (overnight range low that became resistance);
   - the falling 15-minute **SMA(14)** (matched to Jay's NT chart: 28,143.98 and 28,145.20 reproduced within 0.02);
   - a round number (e.g. 28,200).
4. **Trigger (5-minute bars).** Price reaches at least the 38.2% level, makes a high, then
   the first bar that makes a **lower high and closes red** is the signal bar.
   Entry: sell stop **1 tick below the signal bar's low**.
   (A bearish engulfing bar at the zone is the strongest version of this.)
   No trigger after 12:00 ET.
5. **Stop.** Just beyond the 61.8% level, kept *below/above* the nearest round number so
   round-number wicks don't take it out. Never wider than the zone top + a few ticks.
6. **Target.** Just in front of the drive low: `L + 6–8 ticks` (front-run the buyers who
   defend the low). Skip the trade if reward/risk < 1.8.
7. **Size.** 1 micro. Manual only, Jay's own accounts.
8. **Invalidation (early warning).** A 15-minute close back above the zone / above the
   falling 15m SMA means the rejection failed — consider getting out before the hard stop.

## Example #1 — MNQ 03-27, Mon 2026-12-21 (NinjaTrader 5-min data)

| Item | Value |
|---|---|
| Drive | high 28,333.0 (09:30 bar) → low 27,970.5 (10:10 bar) = 362.5 pts, 1.28% |
| Zone | 50% 28,151.75 · 61.8% 28,194.5 (38.2% 28,109.0) |
| Confluence | 15m SMA falling ~28,145–28,200; pre-open lows 28,187–28,213 (old support); round 28,200 |
| Retrace high | 28,159.5 in the 11:00 bar = **52% retrace**, stalled right at the 50% level and the SMA |
| Signal bar | 11:05 bar: lower high 28,149.25, red close 28,132.0, low 28,122.5 |
| Entry | **short 1 @ 28,122.25** = 1 tick under the signal bar low ✔ |
| Stop | 28,197.25 (above 61.8%, under 28,200) → 75 pts = $150 risk |
| Target | 27,972.25 (low + 7 ticks) → 150 pts = $300, **R/R 2.0** |
| Result | open at time of writing (+$148 at 11:18 ET) |

Lesson from #1: price never reached Jay's original POI (28,187). It stalled at the **50%**
level plus the falling SMA. That is why the zone starts at 50%, and why the trigger is the
lower-high bar rather than a resting limit order at the POI (a limit would have missed).

## Validation plan (Jay's rule: "add it if it helps; don't fix it unless it's broken")

1. **Manual log** — every ODR trade Jay takes goes in `odr_manual_log.csv` (date, side,
   drive H/L, retrace %, confluence, signal bar, entry, stop, target, exit, R result).
   Kept separate from the strategy logs; manual trades are never counted as strategy trades.
2. **Backtest (approved by Jay 2026-12-21: "Let's code it")** — `OdrV1.cs` in this folder codes the rules above as a *new*, backtest-only
   NinjaScript file (my own file, nothing existing is modified) and run it only on NT8's
   isolated Backtest account, MNQ and MES, both years. Accept only if positive in both years
   and stable when the thresholds (drive size, zone, R/R minimum) move a little.
3. **Shadow** — if the backtest passes, freeze the settings under a version name and
   paper-track it like the others before any live use.
