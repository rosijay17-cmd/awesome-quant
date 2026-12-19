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
