# ORB MES: the "middle zone" check across two years (research only)
Per 1 contract, $0.62/side commission, 1 tick slippage, 5m RTH. "Middle" = previous day's daily ADX(14) from 20 to 30.
Year A = 2024-12-15 to 2025-12-14. Year B = 2025-12-15 to 2026-12-14.

## Split by trend strength the day before (orb_mes_research.pine)
| Day before | Year A trades / net / PF | Year B trades / net / PF |
|---|---|---|
| All (current rules) | 108 / -$841 / 0.83 | 107 / +$1,421 / 1.25 |
| Weak (ADX < 20) | 43 / -$540 / 0.73 | 41 / +$482 / 1.23 |
| Middle (20-30) | 38 / -$522 / 0.71 | 46 / -$20 / 0.99 |
| - middle, shorts only | 7 / -$490 / 0.30 | 11 / -$614 / 0.49 |
| Strong (ADX >= 30) | 27 / +$220 / 1.17 | 20 / +$959 / 2.05 |

## What to do on middle days (orb_mes_research_v2.pine, run at 2 contracts, shown per contract)
| Option | Year A net / PF / max DD | Year B net / PF / max DD | Two-year net |
|---|---|---|---|
| Trade normally | -$841 / 0.83 / $1,385 | +$1,421 / 1.25 / $1,485 | +$580 |
| Skip middle days | -$319 / 0.90 / $1,028 | +$1,441 / 1.49 / $1,165 | +$1,121 |
| Half size on middle days* | -$580 | +$1,431 | +$851 |
| Stop at far side of range on middle days | -$264 / 0.95 / $1,110 | +$1,345 / 1.22 / $1,833 | +$1,081 |

*Half size computed from the split (others at full size + half of the middle result).
The v2 script at 2 contracts with normal mode reproduced exactly 2x the v1 baseline (+$2,842.14), as a check.
Caveats: two years only; the 20/30 cut-offs were chosen on Year B; TradingView's same-bar fill model.
