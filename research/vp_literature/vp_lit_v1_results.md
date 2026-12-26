# VP-LIT V1 results (protocol 8604e455...73af, registered in commit 8f96a4c before running)

MES, 500 RTH sessions 2024-12-11..2026-12-16, approximate profiles from 5-min bars. 1 contract. Base cost $3.74/trade, stress $6.24.
Regimes: BALANCED 127, UP 195, DOWN 175.

| Setup | Trades | Win % | Net base | PF base | Max DD | Y1 net (stress) | Y2 net (stress) | Verdict |
|---|---|---|---|---|---|---|---|---|
| S1 fade VAH/VAL to POC (balance) | 18 | 16.7 | -$420 | 0.19 | $430 | -$155 | -$310 | REJECT |
| S2 80% rule | 40 | 37.5 | +$304 | 1.16 | $641 | -$335 | +$539 | REJECT (< 60 trades, Y1 negative) |
| S3 acceptance with migration | 184 | 40.2 | -$566 | 0.95 | $3,428 | -$2,834 | +$1,808 | REJECT (Y1 negative) |
| Combined (first of day) | 225 | 37.3 | -$1,160 | 0.91 | $4,086 | -$3,523 | +$1,800 | REJECT |
| ORB C (same dates, reference) | 92 | 46.7 | +$2,688 | 1.88 | $573 | +$660 | +$1,798 | (live) |

Pass bar (registered): >= 60 trades, stress net > 0 in both halves, base PF > 1.2. None pass.
Observations (not used to change rules): S2 and S3 lost in 2025 and made money in 2026; that flip is a regime effect, not a stable edge.
S1 balance fades were stopped 15 of 18 times. Spot checks of 3 trades against raw bars matched.
Limits: approximate profile (not true volume-at-price), one instrument, 2 years, my own rule translation of the literature.
