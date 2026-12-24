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
