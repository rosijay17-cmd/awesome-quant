# ORB MES vs previous-day and 4H levels (research only)
Script: orb_mes_research_v3_levels.pine (trigMode input). Per 1 contract, $0.62/side, 1 tick slippage, 5m RTH.
All setups keep: EMA20 trend side, OR width 0.15-0.80%, entries 10:00-11:55 ET, one trade a day, 2R target, 15:45 time exit.
Levels: previous-day high/low = prior full futures session (TradingView daily bar);
previous 4H high/low = last completed 4H bar of the full session (06:00-10:00 ET during the entry window).
Stops: setups 0, 3, 4 = OR midpoint; setups 1, 2 = same distance as ORB (half the OR width) from the entry.
Note: v3 has no ADX warm-up, so it starts trading ~2 weeks earlier than v1; compare within this table.

| Setup | Dec24-Dec25 trades / net / PF / max DD | Dec25-Dec26 trades / net / PF / max DD | Two-year net |
|---|---|---|---|
| 0 ORB (current rules) | 110 / -$960 / 0.81 / $1,385 | 113 / +$1,181 / 1.20 / $1,485 | +$221 |
| 1 Break of previous-day H/L | 43 / -$208 / 0.87 / $536 | 47 / +$127 / 1.07 / $723 | -$81 |
| 2 Break of previous 4H H/L | 92 / -$168 / 0.95 / $839 | 90 / -$747 / 0.83 / $1,180 | -$915 |
| 3 ORB + also beyond previous-day H/L | 55 / -$191 / 0.92 / $632 | 59 / +$1,448 / 1.54 / $723 | +$1,257 |
| 4 ORB + also beyond previous 4H H/L | 92 / -$922 / 0.80 / $1,221 | 90 / +$1,128 / 1.22 / $1,541 | +$206 |

Setup 3 detail: Dec24-Dec25 longs 46 / +$337 / PF 1.22, shorts 9 / -$527 / PF 0.47;
Dec25-Dec26 longs 42 / +$768 / PF 1.53, shorts 17 / +$680 / PF 1.57; win rate 51% in Dec25-Dec26.
