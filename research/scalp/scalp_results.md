# Scalp backtest: Second Chance and ABC (research only, 2026-12-24)

MNQ 1-min RTH, 493 sessions (2024-12-16 → 2026-12-23), 1 MNQ ($2/pt). Rules as written in scalp_bt.py (my reading of the SMB video).
Base costs 0.25 pt slippage + $1.50; stress 0.50 pt + $3.00. Entries 09:45–15:30, max 3 per setup per day.

| Setup | Target | Trades | Win % | Net | PF | Max DD | Stress net | Y1 | Y2 |
|---|---|---|---|---|---|---|---|---|---|
| Second Chance | 1R | 1,469 | 41.5 | −5,903.00 | 0.72 | 6,174.50 | −9,270.50 | −3,166 | −2,737 |
| Second Chance | 1.5R | 1,469 | 34.2 | −5,680.00 | 0.77 | 5,700.00 | −9,264.50 | −2,313.50 | −3,366.50 |
| Second Chance | 2R | 1,468 | 29.6 | −4,624.00 | 0.82 | 5,351.00 | −8,135.50 | −1,698 | −2,926 |
| ABC | 1R | 1,401 | 43.5 | −8,993.50 | 0.79 | 9,236.00 | −12,033.50 | −5,251 | −3,742.50 |
| ABC | 1.5R | 1,397 | 35.9 | −8,622.00 | 0.82 | 8,825.00 | −12,925.50 | −4,728 | −3,894 |
| ABC | 2R | 1,384 | 28.5 | −13,837.50 | 0.75 | 13,867.00 | −17,600.50 | −6,525.50 | −7,312 |

With zero costs: Second Chance 2R −1,581 (PF 0.93), ABC 1R −5,531.50 (PF 0.86). No edge before costs; costs then make it worse.
Every version loses in both years, long and short, before and after 11:00. Average risk: Second Chance 12 pts, ABC 27 pts.

Verdict: REJECTED as mechanical rules. A discretionary trader may add judgment (level quality, tape) that these rules
can't capture; that would need its own written rules and test. Trade lists: out/*.csv.

## One trade per day (first signal only), Jay 2026-12-24

| Setup | Target | Trades | Win % | Net | PF | Max DD | Stress net | Zero-cost net | Y1 | Y2 |
|---|---|---|---|---|---|---|---|---|---|---|
| Second Chance | 1R | 493 | 39.1 | −2,662.50 | 0.68 | 2,810.00 | −3,790.50 | −1,618.00 | −1,643 | −1,019.50 |
| Second Chance | 1.5R | 493 | 33.5 | −2,141.50 | 0.77 | 2,381.00 | −3,261.00 | −1,185.50 | −1,211 | −930.50 |
| Second Chance | 2R | 493 | 29.2 | −1,811.50 | 0.82 | 2,561.50 | −3,116.00 | −718.00 | −1,346.50 | −465 |
| ABC | 1R | 490 | 44.1 | −3,615.50 | 0.79 | 4,154.00 | −4,680.50 | −2,328.50 | −1,823 | −1,792.50 |
| ABC | 1.5R | 490 | 35.7 | −3,647.50 | 0.82 | 4,880.00 | −5,421.00 | −2,368.00 | −1,624.50 | −2,023 |
| ABC | 2R | 490 | 28.4 | −6,238.00 | 0.73 | 6,995.50 | −7,532.00 | −4,761.00 | −2,439 | −3,799 |

Smaller losses only because there are fewer trades; the first signal of the day is no better (SC 1R wins 39.1% vs 41.5%).
Still rejected. Trade lists: out/*_1perday_trades.csv.
