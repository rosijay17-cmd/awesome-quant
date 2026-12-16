# MES ORB — why the losses happen, and a breakeven stop test (v5)

Research only. No orders, no shadow-rule changes.

## Loss attribution (plain ORB, `orb_mes_research_v4_flow.pine` mode 0, all 223 trades)

| How the trade lost | Trades | $ lost |
|---|---|---|
| Price came back inside the range to the OR-mid stop | 128 | −$10,913 |
| Drifted, closed at 15:45 at a small loss | 5 | −$200 |

Stop-outs split by how far the trade first went in our favour (MFE, in R = entry-to-stop distance):

| Type | 2024–25 | 2025–26 |
|---|---|---|
| Fake-out (MFE < 0.25R) | 19 / −$1,326 | 20 / −$1,914 |
| Some follow-through then fade (0.25–1R) | 38 / −$2,943 | 32 / −$3,072 |
| Reached ≥ 1R then fell back to the stop | 9 / −$820 | 10 / −$837 |

- Median stop-out takes 9–12 bars (45–60 min): slow fades, not instant fake-outs.
- The bad year did not have more failures (66 vs 62 stop-outs); it had fewer target hits (23 vs 35).
- Winners also dip: median winner heat 0.39–0.48R; 8/23 and 16/35 winners went > 0.5R against first. A tighter stop at the OR edge would cut many winners.

## Breakeven stop test

Script: `orb_mes_research_v5_breakeven.pine` (v4 plus input `beR`). Once the bar closes with the
high (long) or low (short) at least 1R from entry, the stop moves to the entry price from the next
bar on. The 2R target is unchanged. Checked at bar close, so a bar that tags 1R and reverses inside
the same bar is not protected (conservative).

| Setup | 2024–25 | 2025–26 | 2-yr net |
|---|---|---|---|
| ORB, original stop | 110 / −$960 / PF 0.81 / DD $1,385 | 113 / +$1,181 / PF 1.20 / DD $1,485 | +$221 |
| ORB, breakeven at 1R | 110 / −$908 / PF 0.78 / DD $1,142 | 113 / +$1,577 / PF 1.32 / DD $1,251 | +$670 |
| ORB+PD+ER, original stop | 41 / +$105 / PF 1.06 / DD $609 | 47 / +$1,474 / PF 1.65 / DD $839 | +$1,579 |
| **ORB+PD+ER, breakeven at 1R** | **41 / +$593 / PF 1.47 / DD $374** | **47 / +$1,419 / PF 1.68 / DD $644** | **+$2,012** |

## Read

- Breakeven at 1R lowered max drawdown in all four runs (by 16–39%).
- On ORB+PD+ER it turned the weak year from break-even (+$105) into a clear profit (+$593, PF 1.47) and cost only $55 in the good year.
- On the plain ORB it helped the good year (+$396) but barely changed the bad year: plain ORB's bad-year problem is fake-outs and fades that never reach 1R, which breakeven cannot touch.

## Caveats

- Two years only; 1R trigger was picked from the loss analysis on the same data, so it is in-sample.
- Bar-close check; real intrabar stop management could behave differently either way.
