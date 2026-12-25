# HALO VP Fidelity V2 — Claude review (2026-12-25)

Archive: HALO_VP_Fidelity_V2_Audit.zip. Research only; nothing was run in NinjaTrader and no account was touched.

## Reproduced
- SHA256SUMS.txt: 67/67 files OK.
- All 14 run receipts name account Backtest only (no other account appears).
- compare_minutes.py: 2,333/2,340 minutes exact; the 7 mismatches and their sizes match the report
  (MES 11-19 13:10 high +16.00, vol +31,163; MES 11-20 15:59 high +21.00 close +22.25; MNQ 11-13 15:59 low -86.00 close -108.25;
  MNQ 11-18 10:03 vol +4,419; MNQ 11-20 15:59 high +118.25 close +127.50; two -1 volume minutes).
- The three 15:59:59.98x final 1-lot prints match the report (MNQ 27927.50 after 28035.75; MNQ 25288.25 after 25160.75; MES 6966.50 after 6944.25).
  They are records in NT's tick history, not proof of exchange truth. They look like outlier prints: each moves the daily close by 0.3-0.5% on 1 contract.
- compare_native.py / summarize_native.py: native developing [0] POC exact 87/104; equals the NEXT 15-min prefix POC 100/100 -> one bar of look-ahead. Static Poc/VAH/VAL are constant all day = full-session values (look-ahead).
- compare_index.py: developing [1] POC exact 100/100; VAH 36/100, VAL 35/100, all three 22/100, all within 1 tick 58/100; max VAH 19 ticks, VAL 29 ticks; native VA covers 68.004-70.216% of prefix volume.
- test_naked_poc_tracker.py: 9/9 pass.

## Extra findings
1. Index semantics proven only in Strategy Analyzer historical runs. In real time (OnBarClose) [0] vs [1] may behave differently; a strategy built on [1] could be one bar stale live, or one built on [0] could peek in backtests. Needs a Playback/real-time parity test before any use.
2. Outlier prints contaminate more than volume: they change the daily close/high/low that any PDH/PDL, close-vs-EMA or migration rule reads.
3. Tracker failure case beyond the fixtures: a single 1-lot outlier print at the POC price counts as a "visit" (reproduced: x1 at 27866 marks the reference VISITED). Needs a pre-registered minimum-volume or outlier rule.
4. Tracker trusts the caller's `certified=True`; it cannot check that the period was complete. Rollover censors every reference (no carry); overnight touches are ignored by design.
5. Native vs custom value area differ by up to 29 ticks and native overshoots 68% (to 70.2%), consistent with chunked expansion. Pick one definition and freeze it; do not tune on these 4 sessions.
6. Our own test (vp_results.md) already showed prior-day POC/VA cannot filter ORB C (C enters beyond PDH/PDL).

## Gates
| Gate | Verdict |
|---|---|
| Data fidelity | PARTIAL (recent parity exact; Nov anomalies unexplained) |
| Causal native POC | PARTIAL (POC via [1] causal 100/100, historical mode only; first bar missing; static props unusable) |
| Value area | PARTIAL (68% coverage holds, boundaries differ) |
| Weekly / hourly certification | BLOCKED (not run) |
| Naked POC tracker | PARTIAL (mechanics pass; outlier-print false visits) |
| Ready for A/B/C holdout | BLOCKED |

V3 design is reasonable as research. Before it: real-time/Playback index test, outlier-print rule, one frozen VA definition, weekly certification. No effect on ORB V5 or any frozen strategy.
