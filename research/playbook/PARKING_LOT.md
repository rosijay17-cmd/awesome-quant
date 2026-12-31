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

## 2026-12-25 — Volume profile setups (Wysetrade video "MASTER Volume Profile", Jay's screenshots)
Status: idea only. Pick at the Friday review. Swing-speed trades (not scalps), so costs are small next to the targets.
Data: profile built from NT MES 1-min bars (bar volume spread across its range, 1 tick bins), prior RTH session only, POC = top bin, value area = 70%.
Testable versions, all rules fixed before looking at results:
1. POC bounce: first touch of yesterday's POC after 10:00; enter on a 5-min close back away from it; stop beyond the POC; target 2R.
2. Return to value (the "80% rule"): open outside yesterday's value area, two 30-min closes back inside -> target the far edge.
3. Breakout / acceptance: two 30-min closes outside the value area -> trade in the breakout direction (overlaps ORB C, compare).
4. Naked POCs: untouched POCs from earlier days as targets or magnets; measure how often price returns within N days vs a random price level.
5. Profile shape (P / b / D): classify yesterday's shape mechanically; check whether P -> up day and b -> down day beat a coin flip.
6. Filter for ORB C: skip breakouts whose 2R target sits beyond a POC/value edge right in the way; compare ORB C with and without.
Each needs: 2 years MES, costs $1.24 + 1 tick, a held-back period, and a random-level control.

## 2026-12-30 — Run ORB V5 on more Lucid accounts (Jay)
Status: idea only. Pick at the Friday review. Nothing deployed.
- Jay asked to trade Lucid LDE05096807890018-0023 (all except 0024). Claude places no manual trades (Rule 3), so the only way is V5 itself.
- Before scaling: V5 needs some live trades on 0017 first (number to agree Friday); check Lucid's rules on running one strategy across many accounts; combined worst day = $250 x accounts.
- Separate question for Friday: keep LDE...0017 V5-only (Jay's manual +$189 on 12-29 put it over the 40% consistency rule).
- UPDATE 2026-12-30 ~22:56 ET: Jay: "From now on, the accounts on screenshot are the only ones to trade" = Tradovate TOF451496, TOF451497, TOF451498, TOF451499 (Tradovate demo environment = prop accounts; linked to CrossTrade 12-31 03:47Z; not yet in NinjaTrader). The Lucid 0018-0023 idea above is replaced. Open: does V5 move off LDE...0017? Needs Jay's calm yes; nothing changed.
- TOF rules (Top One Futures $50k Elite Access, Jay's screenshots 12-30):
  - Eval: target $3,000; min 1 day; max DD $2,000 EOD; no daily loss limit; no consistency; reset $35; activation $189; max 3 minis / 30 micros; max 20 accounts.
  - Funded: payout every 5 days; consistency 40%; max DD $2,000 EOD; daily loss limit $1,000; split 90/10; reset $499.
  - V5's own stops (-$250/day, $1,000 total) sit inside these, so no parameter change is needed.
- 12-30 ~23:00 ET: V5 stopped on LDE...0017 at Jay's request (dep_a1c8e3df61d3 removed; 0 strategies on any account). Waiting on: TOF connection in NinjaTrader (brother), and how many TOF accounts.
- TOF eval has a 30-day limit (Jay, 12-30). At 1 MES, V5 cannot reach $3,000 in ~21 trading days. Friday question: run it as a cheap forward test, or size up (needs a pass/fail simulation from the 2-year backtest first). The deadline must not push size.
