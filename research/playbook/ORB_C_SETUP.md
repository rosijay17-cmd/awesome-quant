# ORB C — the setup on one page

![ORB C long setup](img/orb_c_setup.png)

*Drawn on the real 2026-12-23 opening range (7366.50–7413.75) and previous-day high (7431.50). The breakout after 10:00 is made up to show what a valid trade looks like; that day price never closed above the OR high. Chart script: `img/orb_c_setup_chart.py`.*

## Read it bottom to top

| Step | Rule | Example (long) |
|---|---|---|
| 0. Side | Yesterday's daily close vs 20-day EMA: above = longs only, below = shorts only | 7383.50 > 7309 → longs |
| 1. The box | High/low of the 09:30–09:55 5-minute bars. Skip the day if width < 0.15% or > 0.80% of price | 7366.50–7413.75 (0.64%) |
| 2. Stop | Middle of the box (50%). No 60% or 80% level | 7390.12 |
| 3. Two doors | A 5-minute bar (10:00–11:55) must **close** above the OR high **and** above yesterday's high, with ER ≥ 0.30 (a steady move, not chop) | close > 7413.75 and > 7431.50 |
| 4. Entry | At that bar's close. Risk (R) = entry − stop | 7435 → R ≈ 44.9 pts ≈ $224 on 1 MES |
| 5. Breakeven | After a bar closes having touched +1R, move the stop to the entry | 7479.88 |
| 6. Target | 2R | 7524.75 ≈ +$449 on 1 MES |
| 7. Time exit | Flat at the 15:45 bar if neither stop nor target hit | — |

Shorts are the mirror image: close below the OR low and below yesterday's low.

## On the Apex account (Rule 2)

- Take it at **1 MES**, bracket on, hands off. Move the stop only on the breakeven alert.
- Wide-box days make 1R large. In the example a full 2R win (~$449) is above the +$350 daily profit stop. **Open question for the Friday review:** accept that on a winner, or cap the target near $350.
- Feeling check before you trade.

## Top-down context: Daily → 1H → 5-min

![ORB C top-down](img/orb_c_mtf.png)

*Real NinjaTrader bars for Wed 2026-12-23. Chart script: `img/orb_c_mtf_chart.py`.*

Think of it as a drive: **Daily = which direction** (the side rule), **1H = is the road clear**, **5-min = the actual entry**.

| Timeframe | What to look at | Dec 23 |
|---|---|---|
| Daily | Yesterday's close vs 20-day EMA (the side rule); where PDH/PDL sit; inside day? | Long side. Inside day below Tue's 7431.50 high |
| 1H | Price vs 1H 20 EMA; higher highs or lower highs since PDH | Flat, just above the EMA; lower highs since PDH. Caution |
| 5-min | A close above OR high **and** PDH, 10:00–11:55, ER ≥ 0.30 | Never closed above the OR high. No entry |

**PDH = yesterday's full-session high** (6 PM ET → 5 PM ET), not the Asia high. The Asia session belongs to *today's* overnight.

The 1H read is **context only, not a rule**. A 1H filter would be a new version (ORB D) and must pass the
2-year backtest first (`research/orb_mes/OrbMesDomV3.cs`, HtfMode 4/5). Earlier HTF tests (4H EMA, weekly/daily candles) made C *worse*.
**Tested 2026-12-23: ORB D rejected.** The 1H filter was worse than plain C in both years (2-yr +$2,438 vs +$2,832). See `research/orb_mes/orb_mes_results_1h_filter.md`. Only the Daily must align.
