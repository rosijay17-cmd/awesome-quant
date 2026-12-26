# HALO V9.1 daily close / settlement certification — Claude review (2026-12-26)

Offline, read-only. No NinjaTrader, account, order, P&L or strategy change. No directional outcome computed.

## Integrity
- SHA256SUMS 63/63, code_input_freeze 51/51, registration 1/1 OK. Protocol c189cbef...681f, registered 2026-12-26T00:33:00Z (local only).
- Embedded HALO_V9_Frozen_Baseline.zip is identical, file for file, to the V9 package I reviewed (results 5cc48b7c...bb4c, engine 0ede755a...ad73).
- `python HALO_V91.py` reproduces results.json byte-identical (3c04ff33...b03fb661). test_v91.py: 24 tests OK.

## B. Nine flagged closes (indep91.py, own code from the supplied 1-minute bars)
| Date | Split | MES 5m chg | ES 5m chg | |diff| | 1m same sign | sync |
|---|---|---|---|---|---|---|
| Jun 26 | warmup | -210 | -182 | 28 | 4/5 | yes |
| Jun 30 | warmup | -48 | -61 | 13 | 5/5 | yes |
| Jul 31 | warmup | -70 | -71 | 1 | 4/5 | yes |
| Aug 5 | warmup | -70 | -73 | 3 | 5/5 | yes |
| Sep 22 | eval | -37 | -37 | 0 | 4/5 | yes |
| Sep 30 | eval | -57 | -56 | 1 | 5/5 | yes |
| Nov 30 | eval | -123 | -120 | 3 | 5/5 | yes |
| Dec 14 | eval | -93 | -96 | 3 | 5/5 | yes |
| Dec 17 | eval | +70 | +72 | 2 | 5/5 | yes |
9/9 synchronized (5 eval, 4 warmup); 42/45 minute pairs same sign. MES final and previous 5m OHLCV rebuilt from 1m equal V9 5m bars 9/9.
Jun 26: the final minute alone is -220 MES vs -192 ES ticks (biggest gap, 7 points); keep unresolved. Conclusion: the flags were real closing moves seen in both ES and MES, not single bad MES prints (same provider, so not exchange proof).

## A. Native daily and EMA20
- Rows: no-merge 129 / 129 / 71 (09-26 from Mar 13, 12-26 from Jun 12, 03-27 from Sep 11); mergeBackAdjust 331 / 396 / 403 (from Jun 2 2025).
- vs frozen V9 native on the 133 scheduled pairs: no-merge closes 133/133, OHLCV 132/133 (Dec 15 MES 03-27 volume +31). Merged closes 130/133 (Jun 11, Sep 10, Dec 10 = roll days), OHLCV 128/133.
- EMA20 (alpha 2/21, first-close seed, <=300 prior labels, >=22): no-merge 68/68 directional (19 long / 49 short, history 64-128 bars); merged 68/68 (300 bars), same signs on all 68.
- Unfiltered RTH 16:00 closes (Jun 19 skipped, no jump reset): 68/68, 20 long / 48 short. Only Nov 12 differs from native (native close 7640.50 vs EMA 7640.52 = -1; RTH 7575.25 vs 7574.53 = +1).
- Near-ties: Nov 12 margin 0.02 pt and Oct 28 0.29 pt (both under 2 ticks); the sign on those days is essentially a coin toss on data source.

## C. Settlement
- CME settlement and FAQ pages returned 503 for me (twice). I could not verify any CME number, including HALO's Dec 18 MAR 27 = 7372.00. Native no-merge Dec 18 close is 7372.00. Flagged-date settlements 0/5: BLOCKED.
- CME's public page only lists the last ~5 trade dates; older settlements need DataMine access.

## D. Timing / docs (NinjaTrader help, read successfully)
- Bar Types: "Daily and higher charts work differently. For these charts, the provider that records the data sets the Trading Hours. For the NinjaTrader Historical Data Servers, daily bars use the ETH ... definitions ... For providers that support access to the official settlement value, NinjaTrader uses this value as the daily bar close."
  => ORB V5's "CME US Index Futures RTH" on its Day series does not make the daily bar RTH; the daily close is the provider's (likely settlement-type) close.
- Multi-time frame: "Bars are not considered closed until the first tick of the following bar comes in", and a session's final bar referenced later can show next-session data. With OnBarClose this implies Closes[1][0] is the last closed daily bar, but the docs do not state it for Day series. Runtime proof: BLOCKED.

## Findings
1. The V9 coverage failure (27/68) came from the 3x jump screen plus resets, not from missing data: without them, both native and RTH give 68/68.
2. Native EMA20 and unfiltered RTH EMA20 agree 67/68; the one miss is a near-tie. ORB C's daily direction is robust to the source choice on these dates except near ties.
3. Merged vs no-merge differ only on roll days; the merged series is back-adjusted after the fact (not point-in-time).
4. No-merge history starts while each contract was a back month (e.g. 12-26 from Jun 12); NinjaTrader's live merge policy for ORB is unknown.

## Gates
| Gate | Verdict |
|---|---|
| Hashes, reproducibility, 24 tests, V9 embed | PASS |
| 1m -> 5m rebuild 9/9 | PASS |
| ES/MES closing corroboration 9/9 | PASS (same provider) |
| Native no-merge repeatability 133/133 closes | PASS (OHLCV 132/133) |
| Native / RTH EMA20 coverage 68/68, agreement 67/68 | PASS (diagnostic) |
| Docs: daily hours/settlement | PASS (NinjaTrader read); CME BLOCKED (503) |
| Flagged-date settlements 0/5 | BLOCKED |
| Runtime ORB parity / known-at | BLOCKED |
| Directional outcomes | HELD |
| Deployment / changes | NONE |

## Next (no live touch)
- Going forward: each trading day, record the CME MES front-month settle from the public page (it keeps ~5 days) next to NinjaTrader's Day close. About 20 days gives a real settlement-match rate without paid data.
- Stop adding daily-direction filters; ORB C's EMA20 stays as is.
