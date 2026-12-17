# MES ORB: optimisation pass (Dec 17, 2026)

Research only, paper only. These are TradingView Deep Backtests on CME_MINI:MES1!, 5m chart, regular session, 1 contract, $0.62/side commission, 1 tick slippage.
- Y1 = 2024-12-15 to 2025-12-15
- Y2 = 2025-12-15 to 2026-12-15

Script: `orb_mes_research_v7_tf.pine`, version 3.0 on TradingView (USER;d179c1f84cb341c9b6fe5aca3d980509). It adds `wMin`/`wMax` inputs for the opening-range width bounds.

**Jay's principle:** "Add it if it helps. Don't fix it unless it's broken."
- Working strategies (C) are left alone.
- A change is added only when the evidence shows it helps.

**Adoption rule:** a change is kept only if it improves net profit in *both* years on its own. With only two years of data, this guards against fitting noise.

## Candidates tested

| Change | Strategy | Y1 | Y2 | Verdict |
|---|---|---|---|---|
| (baseline) | C | 41 tr, +$593, PF 1.47 | 47 tr, +$1,419, PF 1.68 | — |
| OR width cap 0.80% → 1.20% | C | 45 tr, +$473 | 48 tr, +$1,357 | worse both years: **rejected** |
| (baseline) | B + HTF full alignment | 66 tr, −$451, PF 0.85 | 61 tr, +$1,281, PF 1.39 | — |
| + skip 10:30–10:59 breakouts | B + HTF | 64 tr, −$463 | 61 tr, +$458 | worse both years: **rejected** |
| + breakeven at 1R | B + HTF | 66 tr, **−$161**, PF 0.93, DD $874 | 61 tr, **+$1,843**, PF 1.69, DD $693 | better both years: **adopted** |

Earlier results that still apply:
- `orb_mes_results_timeframes.md`: C stays on 5m (15m loses about 60% of its profit); the 10:30 skip was rejected for plain B.
- `orb_mes_results_htf.md`: the HTF filter hurts C, so it applies to B only.

## Optimised rule sets

### B-opt (plain ORB, upgraded)
1. Daily bias: yesterday's close vs EMA20 (longs only above, shorts only below).
2. **HTF alignment must agree**:
   - longs need the last 4H close > 4H EMA20, price above this week's open and above today's open;
   - shorts need the mirror of all three.
3. Opening range 9:30–9:55, width 0.15–0.80%.
4. Entry on the first 5m close beyond the OR, 10:00–11:55.
5. Stop at the OR mid, target 2R.
6. **Breakeven at 1R**: once a bar closes having reached +1R, the stop moves to entry from the next bar.
7. Time exit 15:45. One trade per day.

2-year net: **+$1,682** (baseline B +$221; B + HTF +$830).

### C (unchanged; already the best performer)
The ORB plus: a close beyond the previous day's high/low, efficiency ratio ≥ 0.30, and breakeven at 1R. Width 0.15–0.80%, 5m chart, no HTF filter, no time skip.

2-year net: **+$2,012**, PF 1.60.

## Why breakeven works for B
In the time-window study, entries between 10:00 and 10:30 produced nearly all of B's full-target winners and most of its full stops. Breakeven turns many of those stops into scratches (−$3.74 after costs). The trades that run to 2R are untouched. Y1 losses drop from −$451 to −$161.

## Caveats
- B-opt is still slightly negative in Y1. C remains the stronger strategy.
- Two years of data and 60–90 trades per year: these are research results, not a guarantee.
- Next step is forward paper tracking alongside C before any discussion of live use.
