# ORB on MES: higher-timeframe (HTF) alignment test (v6)

Research only, no live orders. Script: `orb_mes_research_v6_htf.pine` (v5 plus three new inputs).
Same setup as before: CME_MINI:MES1!, 5m, RTH session, Deep Backtesting, $0.62/side commission, 1 tick slippage, 1 contract.
Y1 = 2024-12-15 to 2025-12-15, Y2 = 2025-12-15 to 2026-12-15.

## Question

Jay (2026-12-17): on days like today the weekly, daily, 4H and 15m candles are bullish while our
daily filter (yesterday's close vs EMA20) still says "shorts only". Should the plan require the
higher timeframes to agree?

## Filters tested (all known at the time of the signal, no lookahead)

- **4H EMA** (`htfMode 1`): last completed 4H close on the trade side of the 4H EMA20.
- **W+D candles** (`htfMode 2`): current weekly candle and current daily candle point the trade's way
  (live price above both opens for longs, below both for shorts).
- **Full alignment** (`htfMode 3`): both of the above.
- **Gap filter**: skip shorts when the 9:30 open is above yesterday's high (longs when below yesterday's low).
- **HTF-only bias** (`biasSrc 1`): drop the daily-EMA rule; trade whichever way the HTF alignment points
  (this is the "go long on days like today" version).

## Results

| Setup | Y1 trades / net / PF | Y2 trades / net / PF | 2-yr net | Both years better? |
|---|---|---|---|---|
| B: plain ORB (baseline) | 110 / -$960 / 0.81 | 113 / +$1,181 / 1.20 | +$221 | - |
| B + 4H EMA | 97 / -$1,034 / 0.77 | not run | - | no (Y1 worse) |
| B + W+D candles | 73 / -$308 / 0.91 | 70 / +$873 / 1.23 | +$565 | no (Y2 lower) |
| **B + full alignment** | **66 / -$451 / 0.85** | **61 / +$1,281 / 1.39** | **+$830** | **yes** |
| B + gap filter | 92 / -$1,313 / 0.70 | 95 / +$1,938 / 1.41 | +$626 | no (Y1 worse) |
| B, HTF-only bias (longs allowed today) | 79 / -$923 / 0.77 | 75 / +$765 / 1.20 | -$158 | no |
| C: ORB+PD+ER+BE (baseline, v5) | 41 / +$593 / 1.47 | 47 / +$1,419 / 1.68 | +$2,012 | - |
| C + W+D candles | 35 / +$134 / 1.11 | 43 / +$573 / 1.27 | +$707 | no |
| C + full alignment | 31 / +$97 / 1.10 | 37 / +$800 / 1.44 | +$897 | no |

Max drawdown: B + full alignment $998 / $898 (B baseline Y1 $1,385); C baseline $374 / $644.

## Takeaways

1. **For plain ORB (B), full HTF alignment helps in both years**: about 40% fewer trades, losses cut in the bad year,
   profit up in the good year, drawdown down. 2-yr net +$221 → +$830. It is still a loser in Y1.
2. **4H EMA alone and the gap filter are not robust**: each helps one year and hurts the other.
3. **Letting the HTF override the daily trend (going long on days like today) loses money** (-$158 over 2 years).
   The bigger lesson: when the timeframes disagree, standing aside beats picking a side.
4. **For C, adding the HTF filter makes it worse** (+$2,012 → under +$900). C already demands a close beyond
   yesterday's high/low plus a clean (efficient) move, which is its own form of alignment. The trades the
   extra filter removes were mostly winners: breaks of yesterday's level that went against the weekly or daily
   candle often marked the turn.
5. **C (ORB+PD+ER+BE) is still the best version overall.** Suggested use of HTF alignment: as a dashboard
   read for discretion and as a filter on B, not on C.

Caveats: two years, one instrument, about 30 to 110 trades per test, so the differences between the better
variants are within noise. Nothing here is a recommendation to trade.
