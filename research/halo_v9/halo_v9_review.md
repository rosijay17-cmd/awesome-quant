# HALO V9-D daily direction — Claude review (2026-12-25)

Offline, read-only. No NinjaTrader query, account, order, P&L or strategy change. No directional outcome computed. Not a blind holdout.

## 1. Integrity
- SHA256SUMS 45/45, code_freeze 3/3, inputs 28/28 OK. registration.sha256 lists path vp9/protocol.txt (fails `-c` by path only); its hash 231097db...3a0c equals protocol.txt. Registered 2026-12-25T22:57:56Z, local only.
- `python HALO_V9_Daily.py` reproduces results.json byte-identical (5cc48b7c...bb4c). test_v9.py 30 passed.
- ORB source excerpt hash covers connector-returned text only, not the compiled assembly or the 12-24 deployed build. V7/V8 integrity logs are HALO's; V8 package matches what I reviewed earlier (no new comparison possible for V7).

## 2-3. Independent rebuild (indep9.py, own code from the protocol) — all match HALO
- 133 scheduled (65 warmup + 68 eval, 14 weeks). Native Day bar present on 133. Native label = trading-day field at 00:00 UTC; bar epoch = 00:00 ET.
- 5m end-stamps (sessionEnd = epoch, sessionBegin = epoch - 5 min) on every bar. Bars after 18:00 ET map to the next trading day; 17:05-18:00 excluded.
- Eval: every day has 78 RTH / 81 PD-window / 276 ETH bars. Warmup gaps: Jun 11 10:40 (1 bar); Jun 19 36 bars from 13:05 (Juneteenth early close not in the holiday list; outside eval).
- Rolls: Sep 9 15:45 7648.25 vs 7714.25 (-66.00); Dec 9 7223.25 vs 7290.00 (-66.75, cumulative -132.75).
- Native vs built, eval 68: RTH O/H/L/C/V exact 0/35/29/6/0, all-5 0/68. ETH O/H/L/C/V 67/68/67/1/47; ETH O/H/L/V exact 47/68 (all 21 misses differ on volume; Nov 9 also O +6.50 pts, L +16.75 pts, vol -5,533).
  Native close equals 16:00 mark 6/68, 16:15 0/68, 17:00 1/68; median |diff| 3.5 / 12.5 / 24 ticks. Whole sample ETH OHLV 103/130.
- Endpoint screen: eval flags Sep 22 (37 vs median 11.5 ticks), Sep 30 (57/18.5), Nov 30 (123/33), Dec 14 (93/28), Dec 17 (70/23). 63/68 valid.
  Also flagged in warmup: Jun 26 (210/37), Jun 30, Jul 31, Aug 5; Jun 19 missing. 9 flags in 132 closes (~7%).
- Direction: B/M5/M20/C directional 27/27/27/21 (long 3/5/2/1, short 24/22/25/20); paired viable 25/25/25/19 over 7/7/7/6 weeks. Directional only Sep 14-Sep 22 and Oct 30-Nov 30 (reset after each flag, 21-close warm-up).
- Prior-day levels 67/68 (Dec 10 roll day unavailable).
- My mutation tests on HALO engine: 6 random cutoffs (incl. overnight ETH times), forecasts through the cutoff day unchanged. Contract shifts (MES 09-26 -321, MES 12-26 +555 ticks): models unchanged.
- Thresholds in code equal the protocol (3x median of 20 prior ranges, 21 closes, alpha 2/21, 75%/50/12-week gates).

## Findings
1. Native daily was requested with the ETH trading-hours template; ORB V5 adds its Day series with "CME US Index Futures RTH". So the native comparison does not describe ORB's actual daily series.
2. Native close is NOT the RTH 16:00 close (6/68) and not a 5m mark. Close to 16:00 (median 3.5 ticks) is consistent with a settlement-style value but proves nothing. I could not verify the NinjaTrader or CME docs from here (NT doc host not reachable, CME page 503). Settlement semantics: BLOCKED.
3. The 3x screen flags ~7% of closes including big ones in warmup. MOC/closing activity makes the 16:00 bar routinely larger than mid-afternoon bars, so this likely flags real closes. Combined with a full EMA reset, it is the main reason for the 27/68 coverage. Not tuned (correct); a design weakness for V10.
4. ORB excerpt: Closes[1][0] and EMA(BarsArray[1],20)[0] are read inside BarsInProgress 0. In historical OnBarClose processing that should be the last completed daily bar, but the excerpt does not prove it (multi-series ordering, Calculate mode and live vs historical are not shown).

## Why this does not reject ORB C's EMA20
ORB uses NT's native RTH Day series, loaded 300 bars, no close screen, no reset, so its EMA20 has a direction almost every day. V9 uses minute-built 16:00 closes, a strict screen and a full reset at each flag. Different inputs and availability rules; V9 coverage says nothing about ORB's coverage or value.

## Gates
| Gate | Verdict |
|---|---|
| Hashes, reproducibility, 30 tests | PASS |
| Independent rebuild of all counts | PASS (exact) |
| Rolls 2/2 | PASS |
| Causality / mutation / contract shift | PASS (historical) |
| RTH completeness 68/68 | PASS |
| Endpoint integrity 63/68 (< 95%) | FAIL |
| Directional coverage (< 75% all models) | FAIL |
| Native daily certification (47/68 OHLV, close meaning unknown) | BLOCKED |
| ORB source known-at proof | PARTIAL |
| Directional outcomes | HELD (not computed) |
| Any change to ORB V5 / MTF V4 | NONE |

## Recommendations (no live touch)
- Prove the native close: on a separate offline machine or later approved isolated setup, pull the same dates' Day bars with the RTH template and compare to CME published MES/ES settlements (public settlement files) and to the 16:00 5m close.
- Known-at: log, in a NEW read-only indicator on a non-trading chart (not ORB V5), the value of Closes[1][0] and its timestamp at 09:35 each day for a few weeks; compare to the prior session's native close. Do not touch the live strategy.
- Closing anomalies: compare the 5 flagged eval closes with ES at the same minute and the settlement; replace the 3x rule only in a new registered version on new dates.
