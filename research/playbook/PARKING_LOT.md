# Parking lot (trading)

Ideas wait here until Jay picks one as "the one thing" at a Friday review. Only one is active at a time.

## Active now
- **ORB C live on the four Lucid evals.**
  - 0012, 0013 and 0014 run OrbMesLiveV4 at 3 MES.
  - 0016 runs OrbMesLiveV3 at 1 MES (replaced 0015, which failed on 2026-12-22).
  - Settings are frozen: let it run and change nothing.

## Waiting on a condition
- **MTF V4 (BlackoutSet 2):** stays SHADOW until about 30 forward trades, then gets a fresh review. Any live use only on its own account.
- **Move 0016 up to 3 MES:** only after its room above the floor allows it.

## Parked (not started)
- ODR, opening drive retrace (research/playbook/ODR_opening_drive_retrace.md). Parked on 2026-12-21: "Stay focused on ORB for now".
- Backtest of Jay's bearish thesis: displacement from the POI plus a bearish engulfing candle.
- MACD anti-strategy research (MacdAntiV1).
- **Asia sweep study** (Jay, 2026-12-23; queued next, after the 1H and pullback studies prove the NT data pipe). Measured on 2 years of MES:
  - How often the NY open (9:30–11:00) takes out the Asia high (18:00–02:00 ET), the Asia low, both, or neither, and how often it then reverses vs keeps going.
  - Correlates that might predict a sweep before NY picks its real direction:
    - Asia range size and Asia trend (close vs open);
    - whether London (02:00–08:00) already took one side;
    - where 9:30 opens inside the Asia range;
    - gap vs PDH/PDL;
    - daily EMA side;
    - 8:30 news day;
    - day of week.
  - Tie-in: do ORB C signals that follow a sweep of the opposite Asia extreme win more or less?
  - Sweep measures, done the same way for high sweeps and low sweeps (Jay, 2026-12-23):
    - depth: how far past the Asia extreme it went, in points and as a % of the Asia range (a poke vs a flush);
    - snap-back: whether a 5-min bar closes back inside the Asia range, and how many bars that takes;
    - then the "true commitment" move: how far price travels the other way afterward (in Asia-range units and in R), and whether it reaches the opposite Asia extreme.
  - Trust a pattern only if it holds in both years separately and has a decent sample (15+ days per bucket).

- Scalp setups from an SMB Capital video (Jay, 2026-12-24). Both get tested as written rules on MES/MNQ 1-min bars with real costs before anything else:
  - Second Chance Scalp: price ranges, breaks the range floor, rallies back up to the broken floor from below, and gets rejected there. Short on the rejection, stop just above the level. Mirror version for longs at a broken ceiling.
  - ABC Scalp: a sharp leg down (A), a V-bottom that reclaims the fast EMA (B), a higher-low pullback that holds (C), then long on the break of B. Overlaps with V3C (an EMA/VWAP reclaim after the day's low), so compare against V3C-AM rather than adding a near-copy.
  - Cost check first: on a small target, costs (MES $1.24 + about 0.5 pt slippage) are a big share of the win.

## How an idea gets in
- Jay says it.
- Claude writes one line here.
- Nothing gets built until it is picked at a Friday review.
