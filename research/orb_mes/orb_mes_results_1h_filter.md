# ORB C + 1H filter ("ORB D" candidate) — NT8 backtest, 2 years

Run 2026-12-23 on NT8 Strategy Analyzer, isolated Backtest account. Class `OrbMesDomV3`
(C settings: ModeBase 3, ER >= 0.30, BE at 1R, OR width 0.15-0.80%). 8 MES contract windows,
each traded only in its front-month dates (Dec 2024 -> Dec 2026). Sweep HtfMode 0-5.
Net = gross - $1.24 per trade (commission). 1 tick slippage. Raw per-window numbers: `orb_c_1h_filter_runs.csv`.

| HtfMode | Filter | Y1 trades | Y1 net | Y1 PF | Y2 trades | Y2 net | Y2 PF | 2-yr net | 2-yr PF |
|---|---|---|---|---|---|---|---|---|---|
| 0 | **C as frozen (no extra filter)** | 46 | **+$585** | 1.45 | 53 | **+$2,247** | 2.19 | **+$2,832** | 1.88 |
| 1 | 4H EMA20 side | 43 | +$510 | 1.45 | 49 | +$2,110 | 2.18 | +$2,621 | 1.88 |
| 2 | Weekly + daily candle | 46 | +$564 | 1.43 | 52 | +$2,217 | 2.24 | +$2,781 | 1.88 |
| 3 | 4H + W/D | 43 | +$510 | 1.45 | 48 | +$2,205 | 2.30 | +$2,716 | 1.94 |
| 4 | 1H close on trade side of 1H EMA20 | 46 | +$310 | 1.25 | 53 | +$2,128 | 2.04 | +$2,438 | 1.72 |
| 5 | 1H EMA20 side + slope | 44 | +$398 | 1.33 | 53 | +$2,024 | 1.99 | +$2,422 | 1.73 |

**Validation:** HtfMode 0 reproduces the earlier C baseline exactly (99 trades, +$2,832, PF 1.88; per-contract gross identical to nt2y.csv).

## Verdict: reject. ORB C stays as is.
- The 1H filter is worse than plain C in **both** years (Y1 -$275, Y2 -$119). Adoption rule was "must improve both years". It fails.
- It barely changes the trade count (99 -> 99 / 97). It doesn't remove bad trades; it swaps some for different ones.
  Reason: a C long already needs a close above the OR high **and** above yesterday's high, so price is almost always
  above the 1H EMA anyway. The filter mostly re-times entries, and the re-timed ones are worse.
- No filter beats C in both years. Mode 3 has the best Y2 PF but loses $75 in Y1: noise, not edge.
- Win % per mode is not reported: optimization sweeps return totals only.

Caveats: 1H/4H bars are built from RTH-only data in this test (an all-session 1H EMA could read differently);
~45-53 trades per year is a small sample.
