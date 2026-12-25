# HALO V8 market structure certification — Claude review (2026-12-25)

Offline, read-only. No NinjaTrader, account, connection, Playback, data pull or P&L. No parameter changed. Not a blind holdout (HALO results seen first).

## 1. Integrity
- SHA256SUMS 85/85 OK, code_freeze.sha256 4/4 OK, inputs.sha256 69/69 OK. protocol b4b1bc89...af02 (= registration.sha256), registered 2026-12-25T20:51:58Z (local receipt, not externally attested).
- input/v6_warmup.jsonl is byte-identical to the V6 package input (3fae7f89...56f6).
- Prior frozen V7 package is NOT available to me, so the copied V7 engine (734ac360...) is checked only internally: test "V7 complete frozen replay parity" passes against bundled v7_reference.json. Grade PARTIAL.
- `python HALO_V8_Structure.py` reproduces results.json byte-identical (b1b2c25e...e3df). test_v8.py: 26 passed.

## 2-4. Independent rebuild (indep8.py, own code from the protocol; compare8.py)
- Rolls: 6/6 anchors at 15:45 close identical (deltas -825, -907, -932, -1024, -871, -1108 ticks; final offset -5667).
- Gaps identical (7), incl. 2026-08-20 13:03 (minute 213) and whole-day 2026-04-23/24. Expansion RTH rows 19,109 of 19,110.
- Expansion: 49 scheduled / 48 complete / 10 weeks / 9 eligible. Development: 77 / 74 / 16 / 14.
- All 417 days: W/D/H opening side AND status equal for S1, S2, S3 (0 mismatches). Events 790/790 identical. Raw 15m candidates 156/156 identical times; since development 48/48 identical incl. tags.
- Coverage (expansion): S1 W 20, D 38, H 45; S2 W 0, D 28, H 30; S3 W 0, D 15, H 24 (of 49). Strict 0/0/0; relaxed 7/5/1. Development relaxed 6/0/0.
- S1 weekly: bearish INIT known Fri 2026-07-24 close, pivot = week of Jun 8 (bar stamped Jun 12), pivot confirmed Jun 26. Directional Jul 27-Aug 21 (20 days), invalidated at Aug 21 close (Aug 20 gap). 20 bearish / 29 stale.
- S2 weekly: one low (bar stamped Jul 31, known Aug 14). No HH/HL or LH/LL weekly regime in any model.
- Usable directional rows S1 = 18 (4 weeks: Jul 27, Aug 3, Aug 10, Aug 17); S2/S3 = 0. Outcome function never computes labels (gate HELD). Confirmed.
- My mutation tests on HALO's engine (6 random cutoffs Mar-Aug 2026, shifts -3000..+2500 ticks): all prefixes and same-day opening snapshots unchanged.
  Offset tests (MNQ 06-26 -777, MNQ 03-26 +1313): W/D snapshots, H sides, candidates and tags unchanged.
- S3 uses only prior-bar true ranges (threshold computed before the current bar's TR is appended): confirmed in code and by matching rebuild.

## Flaws / findings (no effect on sides or tags unless stated)
1. "Stale" status is misleading. The retained record is only overwritten when the pre-reset state was directional, so a later neutral reset keeps a months-old record.
   Expansion examples: S1 W 19 "stale" days point to a record known 2026-02-13 (invalidated Mar 13); S2 D 16 "stale" days point to the Mar 12 invalidation.
   S1 has no "neutral" state, so "stale" also covers "fresh structure, no break yet". Status counts are not interpretable as stale-direction counts. Side = 0 on all of them, so no direction leaks.
2. The 75% weekly gate was decided by the calendar, not by prices. After the Apr 20 week reset there were only 16 consecutive eligible weeks to Aug 14, then the Aug 21 reset.
   S2 needs 13 weekly bars before its first output plus 4 alternating extrema; S3 needs 15 bars before its first threshold plus a leg and 4 reversals. Neither can reach a weekly regime in that window.
   The constraint is causal and honest, but it means S2/S3 were never testable at W on these dates.
3. One missing minute (Aug 20 13:03) erased the weekly state for the last 2 weeks. Causal, but very costly at W scale.
4. Relaxed tags are clustered (e.g. Aug 6, Aug 7, Aug 11, Aug 18 x2, Aug 19 all short under one S1 weekly state): roughly 2-3 independent observations, not 7.
5. Kernel near the right edge is one-sided (3 bars right of centre); with h = 1.5 it is a short local smoother, unlike the paper's two-sided fit over the whole window.

## Paper (Lo, Mamaysky, Wang, NBER w7613 / J. Finance 2000)
Not bundled; reviewed from the published paper. II.B: Nadaraya-Watson Gaussian kernel, bandwidth from cross-validation x 0.3, local extrema of the smoothed curve mapped to actual price max/min within +/-1 day (V8's +/-1 mapping is faithful), rolling 38-day window with a 3-day recognition lag. III: patterns (head-and-shoulders, tops/bottoms, triangles, rectangles) and tests of whether the post-pattern return distribution differs from the unconditional one; finding is incremental information, not trading profit. V8 adds HH/HL trend regimes and weekly/futures use, which the paper does not cover; overlapping windows and shared weekly states make observations dependent.

## Gates
| Gate | Verdict |
|---|---|
| Hashes, reproducibility | PASS |
| V7 parity vs prior frozen package | PARTIAL (internal reference only) |
| Data completeness 48/49, weeks 9/10 | PASS (same-provider, not exchange-certified) |
| Rolls 6/6 | PASS |
| Causality (historical) | PASS (26 tests + 6 mutation + 2 offset checks) |
| Independent W/D/H, events, candidates | PASS (exact) |
| Status semantics | PARTIAL (stale label, finding 1) |
| Weekly coverage >= 75% | FAIL (S1 40.8%, S2/S3 0%) |
| Directional/economic performance | HELD (correctly) |
| Volume profile, Playback | BLOCKED |
| Deployment | NO-GO |

## Next (design only, not run)
- Price source check: compare minute-built RTH daily OHLC with native dated-contract daily bars (and a second source if free) on the same dates; final prints, roll seams, missing minutes. Register before pulling.
- Weekly baseline: sign of 4- and 12-week adjusted close change, plus efficiency = |net change| / sum of |weekly changes| over 8 weeks. Measure coverage first. Fixed future dates frozen before retrieval; no tuning, no volume proxies.
- Fix status semantics: store the last pre-reset state (including neutral) and its age; add an S1 "no break since reset" label.
