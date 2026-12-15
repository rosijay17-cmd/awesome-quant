# ORB MES 1-year backtest — regime and chop-filter results (research only)
Data: CME_MINI:MES1!, 5m, RTH, 2025-12-15 to 2026-12-14 (first trade 2026-02-02). 1 contract,
$0.62/side commission, 1 tick slippage. Script: orb_mes_research.pine (shadow rules).

| Variant | Trades | Win % | Net $ | PF | Max DD $ | Long net / PF | Short net / PF |
|---|---|---|---|---|---|---|---|
| Baseline (shadow rules) | 107 | 43.9 | +1,421 | 1.25 | 1,485 | +841 / 1.30 | +580 / 1.20 |
| Prev-day ADX < 20 | 41 | 41.5 | +482 | 1.23 | 1,165 | -361 / 0.67 | +843 / 1.88 |
| Prev-day ADX 20-30 | 46 | 39.1 | -20 | 0.99 | 1,023 | +594 / 1.40 | -614 / 0.49 |
| Prev-day ADX >= 30 | 20 | 60.0 | +959 | 2.05 | 349 | +608 / 4.83 | +351 / 1.47 |
| Breakout buffer 10% of OR | 96 | 46.9 | +1,545 | 1.29 | 1,629 | +701 / 1.29 | +844 / 1.29 |
| VWAP side required | 107 | identical to baseline (filter never bit) |
| EMA20 trend filter OFF | 188 | 44.1 | +2,354 | 1.25 | 1,381 | +234 / 1.05 | +2,121 / 1.47 |

The ADX buckets add up exactly to the baseline (107 trades, +$1,421).
Caveats: one year; small buckets (20-46 trades); TradingView's same-bar stop/target fill model; no out-of-sample test.
