# ATR–EMA Scalper V1 — independent check (2026-12-25)

Package: ATR_EMA_Scalper_V1_Audit.zip (HALO). Source: Gutmann, Futures, Sep 2008.

- Integrity: all bar files and runner match manifest.json SHA-256. Protocol hash asserted by runner.
- Mechanics: spot-checked M2/11 dev gross = 1353 wins x $25 - 838 stops x $150 = -$91,875 (matches).
- Source math: 2-tick target / 11-tick stop breaks even at 11/13 = 84.6% wins, which is exactly a coin-flip market.
  The article's own base calc is negative (-0.0875 pt/trade); its positive result needed a 1.2x "one-minute gap" bar artifact.
  Live 5 weeks: strategy +$5,235, account -$110, fill rate ~80%.
- Key ambiguity: 94% of L2/11 fills (1587/1681 dev) had the target traded through on the fill bar. 1-minute bars cannot order the fill and the target.
- Optimistic bound (allow target on fill bar when stop untouched; not a substitute rule):

| cohort | case | trades | win% | net | $/trade |
|---|---|---|---|---|---|
| dev | as registered, base | 1681 | 57.7 | -90,805 | -54.02 |
| dev | optimistic, base | 2065 | 79.6 | -32,375 | -15.68 |
| dev | optimistic, zero friction | 2556 | 84.7 | +200 | +0.08 |
| holdout | as registered, base | 4446 | 62.1 | -205,255 | -46.17 |
| holdout | optimistic, base | 5428 | 83.1 | -51,328 | -9.46 |
| holdout | optimistic, zero friction | 6892 | 88.2 | +40,675 | +5.90 |

Verdict: REJECTED. Even the most generous fill assumption loses after 1 tick + $5. With zero costs it is ~breakeven (dev) to +$5.90/trade (holdout), far smaller than real friction (~$30/trade).
Ratings: source fidelity PARTIAL (lengths/multiplier not in article), data integrity PASS, mechanics PASS, selection PASS, fill provenance PARTIAL (bar-level, needs tick data), statistical validity PASS for the negative result.
A tick-data study could only settle the fill-bar ambiguity; the zero-friction ceiling says it cannot rescue the strategy. Not recommended.
