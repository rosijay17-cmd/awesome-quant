# MES ORB — volume pressure, delta and market efficiency filters (v4)

Research only. No orders, no shadow-rule changes.

Script: `orb_mes_research_v4_flow.pine`. CME_MINI:MES1!, 5m, regular session, 1 contract,
$0.62/side commission, 1 tick slippage, process orders on close. Windows:
Y1 = 2024-12-15 → 2025-12-15, Y2 = 2025-12-15 → 2026-12-15.

## Filters (thresholds fixed before running, not tuned)

- **RVOL (volume pressure):** breakout-bar volume ≥ 1.5 × the average of the same 5-min slot over the last 20 days (needs ≥ 10 samples).
- **Delta (estimated):** close-location-weighted volume, `vol × ((C−L) − (H−C)) / (H−L)`. Both the session's cumulative delta since 9:30 and the breakout bar's delta must agree with the trade direction. This is an OHLCV estimate, not true bid/ask footprint delta.
- **ER (market efficiency):** Kaufman efficiency ratio since 9:30 = |close − session open| / Σ|bar-to-bar change| ≥ 0.30.

With a filter on, the entry is the first breakout bar (10:00–11:55) that also passes the filter.
Stop = OR mid, target = 2R, flat at 15:45, one trade a day, daily EMA20 trend filter.

## Results (per contract)

| Setup | Y1 trades / net / PF / DD | Y2 trades / net / PF / DD | 2-yr net |
|---|---|---|---|
| ORB (no filter) | 110 / −$960 / 0.81 / $1,385 | 113 / +$1,181 / 1.20 / $1,485 | +$221 |
| ORB + RVOL | 45 / −$260 / 0.90 / $848 | 48 / +$784 / 1.25 / $1,222 | +$524 |
| ORB + delta | 107 / −$1,023 / 0.80 / $1,542 | 110 / +$1,610 / 1.27 / $1,308 | +$587 |
| ORB + ER | 74 / −$453 / 0.88 / $845 | 77 / +$1,508 / 1.36 / $1,157 | +$1,055 |
| ORB+PD (v3 mode 3) | 55 / −$191 / 0.92 / $632 | 59 / +$1,448 / 1.54 / $723 | +$1,257 |
| ORB+PD + RVOL | 22 / −$216 / 0.85 / $424 | 23 / +$1,375 / 2.10 / $522 | +$1,159 |
| ORB+PD + delta | 54 / −$337 / 0.87 / $632 | 59 / +$1,492 / 1.55 / $594 | +$1,155 |
| **ORB+PD + ER** | **41 / +$105 / 1.06 / $609** | **47 / +$1,474 / 1.65 / $839** | **+$1,579** |

ORB+PD base row is from `orb_mes_research_v3_levels.pine` mode 3; v4 with no filter reproduces v3 mode 0 exactly (113 trades, +$1,181.13 in Y2).

## Read

- **Efficiency ratio is the only filter that helped in both years on both bases.** ORB+PD+ER is the only setup with a positive Y1 (barely: +$105, PF 1.06) and the best 2-year total.
- **RVOL** cuts trades by more than half and lowers drawdown, but it removes winners as well as losers. On ORB+PD it gave the best PF in Y2 (2.10) on only 23 trades — too few to trust.
- **Estimated delta** is inconsistent: it helped in Y2 and hurt in Y1 on both bases. On a 5-min bar, close location mostly repeats what the breakout close already tells you, so it adds little.
- Y1 shorts remain the weak spot in every PD variant (PF 0.51–0.61).

## Caveats

- Two years only; Y1 improvement for ORB+PD+ER is small (+$105) and within noise.
- Delta is estimated from OHLCV, not real order flow.
- ER ≥ 0.30 and RVOL ≥ 1.5 were fixed in advance; no sweep was run, so no optimisation bias from tuning, but also no evidence these are the best thresholds.
