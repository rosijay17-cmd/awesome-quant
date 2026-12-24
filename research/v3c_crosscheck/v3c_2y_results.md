# V3C 2-year backtest (MNQ, 2024-12-16 → 2026-12-23) — research only

Data: NinjaTrader 1-min MNQ via CrossTrade GetBars, front month by NT roll dates, full 390-bar RTH sessions only
(493 sessions; 26 short or gappy days skipped, same as the indicator would). 1 contract. Base: 0.25 pt slip + $1.50;
stress: 0.50 pt + $3.00. Script: `v3c_backtest_2y.py`. Trades: `v3c_2y_trades_1m.csv`, `v3c_2y_trades_15m.csv`.

| Version | Trades | Win % | Net | PF | Max DD | Stress net |
|---|---|---|---|---|---|---|
| V3C 1-min (HALO's frozen rules) | 216 | 31.0% | +$2,139.50 | 1.23 | $1,163.50 | +$1,726.50 |
| — Year 1 (to 2025-12-23) | 113 | 28.3% | +$267.50 | 1.07 | $817.50 | |
| — Year 2 | 103 | 34.0% | +$1,872.00 | 1.35 | $673.00 | |
| V3C-15 (15-min variant, my build) | 87 | 29.9% | −$1,406.00 | 0.75 | $1,654.50 | −$1,581.00 |

Benchmark check: my replica's last 172 sessions (2026-04-13 → 2026-12-23) = 77 trades, +$2,324.00,
vs HALO's 79 trades, +$2,229.50. Close match, so the replica is faithful — and HALO's benchmark is the most recent stretch.
The 321 sessions before it: about −$185 net. Profit is concentrated: 2025-Q3 +$728.50, 2026-Q2 +$791, 2026-Q4 +$1,306.

1-min by quarter (trades, net): 24Q4 4/−198 · 25Q1 22/+60.5 · 25Q2 32/−97.5 · 25Q3 30/+728.5 · 25Q4 26/−265 ·
26Q1 24/−361 · 26Q2 27/+791 · 26Q3 27/+175 · 26Q4 24/+1,306.

V3C-15 is NOT HALO's strategy: same cross/VWAP/ER rules on 15-min bars; ER uses the last 20 15-min bars including
the prior session; no entries at/after 15:30. Losing in both years → rejected.
