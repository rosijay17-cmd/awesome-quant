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

## Two-year NinjaTrader backtest (Dec 2024 – Dec 2026)

Run 2026-12-19 with `OrbMesDomV2` (same logic as V1 plus a trade-from / trade-to date window).
Each quarterly MES contract (03-25 … 12-26) was run only over its front-month window, with about 45 days
of warm-up loaded beforehand so the trend filters are ready, and no overlap between contracts.
Standard 5-minute bars, CME US Index Futures RTH, 1 tick slippage, isolated Backtest account.
Net = NT gross minus $1.24 per round trip. Per-contract numbers: `orb_mes_nt8_2yr_by_contract.csv`.

| Strategy | Year 1 (Dec 24–Dec 25) | Year 2 (Dec 25–Dec 26) | 2 years | Gross PF (2 yr) | TradingView 2 yr (Y1 / Y2) |
|---|---|---|---|---|---|
| B | 124 trades, −$549 | 128 trades, +$1,495 | 252 trades, +$946 | 1.11 | −$960 / +$1,181 |
| B-opt | 97 trades, −$393 | 95 trades, +$2,546 | 192 trades, +$2,153 | 1.36 | −$161 / +$1,843 |
| C | 46 trades, +$585 | 53 trades, +$2,247 | 99 trades, +$2,832 | 1.88 | +$593 / +$1,419 |

Net by quarter (03-25 → 12-26):
- B: −257, +19, −256, −55, −336, +1,577, −740, +994
- B-opt: −1,117, +265, +10, +449, −437, +1,450, −22, +1,555
- C: −97, +386, +198, +99, −264, +1,048, −27, +1,490

Takeaways
- Same shape as TradingView: C is the only one profitable in both years; B and B-opt lose in year 1 and win in year 2.
- NinjaTrader is a bit more optimistic in every case (RTH-only daily/4H bars change some bias days).
  B-opt trades ~50% more often in NT because its 4H bars are built from RTH only.
- Most of the profit comes from two quarters (Mar–Jun 2026 and Sep–Dec 2026); the rest is roughly flat.
- Max drawdown is not reported here: the summary-only mode used for these 24 runs does not return it.
