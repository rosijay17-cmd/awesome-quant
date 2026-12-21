# ODR backtest, first pass (2026-12-21)

Data: NinjaTrader MNQ 5-min bars (via CrossTrade GetBars, read-only), front contracts 03-26, 06-26, 09-26, 12-26
(2025-12-11 to 2026-12-10), about 75k bars, ~250 trading days. Engine: `odr_bt.py`, a Python replica of `OdrV1.cs`
(not run inside NT8 yet). Fills: stop entry +1 tick slippage, $1.24 fees, MNQ $2/pt, a bar touching stop and target = stop.
Sanity check: on 2026-12-21 the engine signals at the 11:05 bar and fills at 28,122 in the 11:10 bar,
the same as Jay's manual trade (28,122.25).

## Result 1: the rules as written (OdrV1 defaults, both sides)
5 trades in a year, all shorts, 0 winners, -$660 (today's trade excluded, still open in the data).

## Result 2: threshold sweep (drive 0.3-0.8%, retrace 38/50%, SMA on/off, R/R 1.0-1.8, breakeven on/off; 120 combos)
At most ~21 trades a year in any combination. **No combination was positive** (shorts, longs or both).

## Result 3: raw thesis without the candle trigger (`thesis.py`)
Sell at the 50% retrace after a down drive, stop 61.8% + 2 pts, target the drive low (and the mirror for longs).

| Setup | Drive | Trades | Win % | Net $ | 1st half | 2nd half |
|---|---|---|---|---|---|---|
| Short (bearish thesis) | >=0.6% | 64 | 19% | -782 | +222 | -1,004 |
| Short (bearish thesis) | >=0.8% | 42 | 24% | -152 | +580 | -731 |
| Long (mirror) | >=0.6% | 62 | 32% | +2,283 | +1,749 | +534 |
| Long (mirror) | >=0.8% | 33 | 30% | +1,275 | +1,296 | -21 |

Verdict for the bearish thesis: **not supported** over this year (MNQ rose strongly). Shorting the retrace after a down
open lost money in both forms; the long mirror (buying the pullback after an up drive) was positive but uneven across
halves and is in-sample only. Not adopted. Year 2 (2025 contracts) not yet tested.
