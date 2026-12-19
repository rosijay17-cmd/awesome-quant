# ORB MES — NinjaTrader 8 cross-check (research only)

Strategy `OrbMesDomV1.cs` (NT8 Strategy Analyzer, isolated Backtest account).
Contract MES 12-26, 5m bars, "CME US Index Futures RTH" trading hours, 1 tick slippage.
Trades span Sep 15 – Dec 10 2026 after a 1-month indicator warm-up. Net = gross − $1.24 per trade.

| Strategy | NT8 trades | NT8 net | NT8 PF | NT8 max DD | TradingView, same window |
|---|---|---|---|---|---|
| B | 27 | +$503 | 1.41 | $585 | 27 trades, +$473 |
| B-opt | 20 | +$1,236 | 3.36 | $338 | 12 trades, +$921 |
| C | 10 | +$1,333 | 5.41 | $246 | 12 trades, +$1,289 |

How the two compare:
- B matches TradingView on 23 of 27 trades. The 4 that differ fall on days when the daily trend bias was right at the EMA20 line. NT8 builds its daily bar from regular trading hours (RTH) only, while TradingView's futures daily bar covers the full session.
- B-opt differs the most, mainly in the 4H/weekly alignment filter, because NT8 builds its 4H bars from RTH sessions. Direction and conclusion are the same.
- All three strategies are profitable on both platforms over this window. The ranking matches (C and B-opt ahead of B).

Order-flow (SuperDOM) confirmation with Tick Replay: the first attempt over 4 months timed out at 10 minutes while downloading historical ticks. Pending.

## Order-flow (SuperDOM) confirmation: B, Tick Replay, Sep 15 – Dec 10 2026

The trade-by-trade delta from Tick Replay tags each trade as buyers lifting the ask or sellers hitting the bid. These are the same numbers as the SuperDOM buy/sell volume columns.

| Variant | Trades | Net (after $1.24/trade) | PF | Max DD |
|---|---|---|---|---|
| B, no filter (Tick Replay) | 27 | +$698 | 1.52 | $523 |
| B + breakout-bar delta agrees | 27 (identical) | +$698 | 1.52 | $523 |
| B + bar delta ≥ 15% of volume + session cum delta agrees | 2 | +$93 | 1.92 | $104 |

- The basic filter rejected nothing. Every breakout bar already had delta in the trade direction, because a 5m close beyond the opening range is itself a net-aggression bar. The filter only repeats what the breakout already says.
- The strict filter cut 25 of 27 trades, including the four big November trend-day winners (+$1,341). It removes the edge along with the noise.
- Verdict (Jay's rule, "add it if it helps"): order-flow confirmation does not help this ORB, so it is not adopted. Book imbalance (live depth) could not be backtested; it is available on Sim only.
- Tick Replay vs standard bars: on standard bars B made +$503; with Tick Replay, +$698. Three trades differ because of intrabar ordering and fills, which is useful for judging how sensitive fills are.
