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
