# MES ORB: 5-minute vs 15-minute charts, and when winners vs losers enter

Research only. These are backtests (TradingView Deep Backtesting) on CME_MINI:MES1!, regular session, 1 contract, $0.62/side commission, 1 tick slippage.
- Y1 = 2024-12-15 to 2025-12-15
- Y2 = 2025-12-15 to 2026-12-15

Script: `orb_mes_research_v7_tf.pine` (TradingView USER;d179c1f84cb341c9b6fe5aca3d980509). It is v6 with two changes:
- The opening range is complete on the bar that closes at 10:00, so the same rules work on any timeframe.
- New `skipLull` input: skip breakouts on bars that start between 10:30 and 10:59 ET.

Strategy B is the plain ORB. Strategy C is ORB + a close beyond the previous day's high/low + efficiency ratio ≥ 0.30 + breakeven at 1R.

## 1. Timeframe

| Strategy | Chart | Y1 | Y2 | 2-yr net | 2-yr PF |
|---|---|---|---|---|---|
| B | 5m | 110 tr, −$960, PF 0.81 | 113 tr, +$1,181, PF 1.20 | +$221 | 1.02 |
| B | 15m | 105 tr, −$930, PF 0.83 | 100 tr, +$1,242, PF 1.23 | +$312 | 1.03 |
| **C** | **5m** | **41 tr, +$593, PF 1.47, DD $374** | **47 tr, +$1,419, PF 1.68, DD $644** | **+$2,012** | **1.60** |
| C | 15m | 51 tr, −$526, PF 0.78, DD $813 | 54 tr, +$1,282, PF 1.50, DD $758 | +$756 | 1.15 |

- B is about break-even on either chart, so the chart timeframe does not change it.
- C needs the 5m chart. On 15m it loses Y1, and its 2-year profit drops by almost two-thirds.
  - Why: a 15m bar has to close beyond the levels. By then price has often travelled further from the stop (OR mid), so risk is wider and entries come later. On 15m, C took 10 more trades a year, and the extra ones were mostly losers.

## 2. Entry time: which windows win and which lose (both years pooled)

Times are the start of the bar where the breakout closed, in ET.

### 30-minute windows

| Window | B 5m | B 15m | C 5m | C 15m |
|---|---|---|---|---|
| 10:00–10:30 | 158 tr, 38% win, −$357, PF 0.96 | 130, 41%, −$37, PF 0.99 | 54, 44%, **+$769**, PF 1.32 | 55, 38%, **+$746**, PF 1.29 |
| 10:30–11:00 | 31, 35%, **−$547**, PF 0.62 | 41, 34%, **−$1,105**, PF 0.48 | 16, 25%, +$224, PF 1.37 | 26, 23%, −$365, PF 0.73 |
| 11:00–11:30 | 24, 46%, +$334, PF 1.31 | 24, 50%, +$753, PF 1.76 | 8, 62%, +$598, PF 2.96 | 11, 55%, −$291, PF 0.59 |
| 11:30–12:00 | 10, 80%, +$791, PF 4.81 | 10, 60%, +$701, PF 3.72 | 10, 80%, +$421, PF 8.66 | 13, 85%, +$666, PF 3.09 |

### Minute of the hour (10:xx and 11:xx combined)

| Quarter | B 5m | B 15m | C 5m | C 15m |
|---|---|---|---|---|
| :00–:15 | 125, 40%, −$43 | 101, 39%, +$11 | 44, 48%, +$1,468 | 42, 40%, +$778 |
| :15–:30 | 57, 37%, +$19 | 53, 49%, +$704 | 18, 44%, −$101 | 24, 42%, −$324 |
| :30–:45 | 22, 41%, +$289 | 25, 32%, −$208 | 17, 47%, +$488 | 22, 45%, −$62 |
| :45–:60 | 19, 53%, −$45 | 26, 46%, −$195 | 9, 44%, +$158 | 17, 41%, +$364 |

Exit mix, which explains the late "wins":
- Entries 11:30 or later almost never reach the 2R target. In C, 23 of 23 exited at the 15:45 time stop.
- So they win often, but small: price drifts in your favour into the close.
- Entries between 10:00 and 10:30 carry nearly all the full-target winners, and also most of the full stops.

## 3. Does skipping 10:30–11:00 help? (proper re-run, not just deleting trades)

With the skip on, a day whose break came at 10:30–10:59 can still trade a later break. So this re-run tests the real rule.

| B with skip | Y1 | Y2 | 2-yr | vs no skip |
|---|---|---|---|---|
| 5m | 107 tr, −$961, PF 0.81 | 112 tr, +$917, PF 1.15 | −$44 | **worse** (was +$221) |
| 15m | 103 tr, −$858, PF 0.84 | 96 tr, +$1,365, PF 1.26 | +$507 | better (was +$312) |

- It helps on 15m and hurts on 5m. That is not a robust edge.
- The trades it removes are mostly replaced by later entries on the same choppy days, which also lose.
- The window table above has a selection effect: a late breakout looks good partly *because* it is late. Its day was quiet, and it only has a few hours to drift.

## Takeaways

1. **Stay on 5m for C.** The 15m version gives up about 60% of the 2-year profit and loses Y1.
2. **B is break-even on either chart.** Timeframe is not the fix; the HTF-alignment filter (see `orb_mes_results_htf.md`) remains the best lever for B.
3. **10:00–10:30 is where C makes its money.** In C, the first half hour after the range is the only window with both full targets and positive net in both timeframes.
4. **10:30–11:00 is the weakest window for B on both charts.** Skipping it does not reliably fix that, so no time filter is adopted.
5. **Small samples.** The 11:00–12:00 buckets have 8–24 trades each. Treat those numbers as hints, not rules.
