# ORB MES — survival under current risk policy (paper research)

Policy: 1 MES per trade, stop at OR mid, 2R target, breakeven at 1R (B-opt, C), one trade/day.
Method: day-level bootstrap of the 2-year backtest (Dec 2024 – Dec 2026, 5m), 20,000 one-year paths.
Script: `orb_mes_risk_montecarlo.py`.

| Strategy | Median 1-yr P&L | P(losing year) | Median max DD | 95th pct DD | P(DD ≥ $1,000) | P(DD ≥ $1,500) | P(DD ≥ $2,000) |
|---|---|---|---|---|---|---|---|
| B (plain ORB) | +$91 | 47% | $1,251 | $2,519 | 69% | 35% | 15% |
| B-opt | +$777 | 23% | $741 | $1,522 | 25% | 5.4% | 0.8% |
| C | +$980 | 13% | $506 | $1,062 | 6.6% | 0.6% | 0.0% |
| B-opt + C combined | +$1,748 | 14% | $1,056 | $2,193 | 55% | 22% | 7.7% |
| B + B-opt + C combined | +$1,870 | 25% | $2,074 | $4,226 | 97% | 79% | 53% |

Losing streaks (count includes breakeven scratches of about −$4): expect 5–9 in a row in a typical year, with 13–14 at the 95th percentile.

Caveats: these figures assume the next year looks like the last two. Trades are resampled independently, so regime clustering is understated. Treat the 95th-percentile figure as a planning number, not a worst case.
