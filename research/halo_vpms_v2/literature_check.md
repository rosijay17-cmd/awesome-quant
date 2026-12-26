# HALO VP-MS V2 (2026 one year) vs the literature — Claude check (2026-12-26)

Integrity: SHA256SUMS.txt 508/508, v2 SHA256SUMS 93/93, protocol and engine hashes OK. Results read from year/results.json (not re-scored).

Literature read: Chutka (2021, SHS Web of Conf 129, 03004): POC = equilibrium; when imbalance comes from price alone,
price oscillates around and returns to equilibrium (balance, trendless range); when a non-price factor moves the market,
a new equilibrium forms at new levels (trend). VAH = surplus, VAL = deficit. Salov (Futures, June 2011): tick-level price
and volume distributions, POC as point of control; descriptive, no trading-rule test. Neither paper shows profitability.

## Where V2 mechanics differ from the literature
1. Balance definition. migrate() calls a pair BALANCED only if the POC change or value-midpoint change is exactly zero (in ticks).
   Result: 2 BALANCED days, 125 UP/DOWN, 5 MIXED (113 UNKNOWN). Of the 90 UP/DOWN days with both profiles available,
   32 had overlapping value areas and 12 overlapped by >= 50% (e.g. 2026-02-11 labelled UP with 100% overlap).
   Literature defines balance by overlapping value / rotation, not an exact-zero shift.
2. POC bounce is allowed only in an UP/DOWN regime. In the literature the POC is the magnet in balance; in a trend the prior POC is left behind. Reversed.
3. Return to value (80%-rule style) is allowed only on BALANCED days (2 days), so 22 B candidates were rejected; target is POC, not the far value edge.
4. No value-edge fade (sell VAH / buy VAL in balance), the core responsive trade in the literature.
5. Breakout/acceptance in trend regime matches the literature.

## What the results can and cannot say
- 3 B trades (-$319) and 0 C trades: too few to support or reject volume profile either way.
- They test HALO's adaptation, not the literature's balance/imbalance logic.
- My Dec 25 ORB C filter test also does not test it: ORB C trades beyond PDH/PDL (outside prior value), where the literature expects initiative moves.

## Next (proposal, not run)
Register a V3 with literature definitions before running: balance = value-area overlap; balance trades = fade VAH/VAL to POC
and 80% rule (open outside value, 2 x 30-min inside, target far edge); imbalance trades = acceptance outside value with migration.
Test on dates not used in V1/V2. No tuning on 2026.
