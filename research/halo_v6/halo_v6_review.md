# HALO V6 structural trend validation — Claude review (2026-12-25)

Research only. No account, connection, order, NinjaTrader script or ORB V5 was touched. V6 results are NOT a blind holdout (reviewer saw them first).

## Integrity / provenance
- SHA256SUMS: 37/37 OK. protocol.txt b711a541...774f; engine 4fca0a44...a2fd9; input_rth.jsonl 3fae7f89...56f6.
- registration_time 2026-12-25T20:06:53Z. pre_fix manifest has the same protocol/input/prepare hashes and a different engine hash (7ac51c64...), consistent with exactly one code patch. The pre-fix engine is not in the archive, so the "only the duplicate stop keyword changed" claim cannot be diffed; nothing in the final engine contradicts the protocol.
- Original archive files for 2025 are not bundled (prepare.py needs them); only their hashes are. Provenance of 2025 minutes is therefore asserted, not checkable here.

## Reproduction
- `python HALO_V6_Structure.py` rewrote results.json byte-identical (SHA-256 ae6a6e16...8466). `test_v6.py`: 22 passed.
- Independent rebuild (indep.py, own loader + own 2L/2R swing code): 291 scheduled, 288 complete (missing 2025-04-04, 06-12, 10-13); 55/62 eligible weeks
  (per contract 9/11/12/11/12); weekly events = 1 (bull INIT, week of Feb 10 2025, known Fri Feb 14 close); weekly-neutral at open 271/288 (17 non-neutral);
  daily events 26 (7 INIT, 9 BOS, 10 CHOCH). All match HALO.
- Trades (trades.py): 14 sampled H/DH trades (10 base, 4 stress; 10 short, 4 long) rebuilt from raw minutes: retest bar, stop = extreme +/- 1 tick,
  entry next-minute open +/- slip, 1R target with 1-tick penetration, stop-first, gap fill at worse open, 16:00 exit. 0 mismatches.
  Full replay of all 132 trade records: 0 mismatches.
- Aggregates: H base 51 trades, fees $76.50, net $179.50, PF 1.120, maxDD $537; H stress fees $127.50, net $116.50, PF 1.076, DD $563;
  DH base 15, net -$520.00, PF 0.206, DD $554; DH stress -$542.50, PF 0.196, DD $576. All match.
- Future-price mutation (mut.py, 6 random cutoffs, eligibility held fixed): candidates, entries and open states before each cutoff unchanged in all 6.

## Discrepancies / design findings
1. Why A = 0: mechanical, not a code bug. Weekly 2L/2R needs 5 weekly bars before the first pivot, then a close beyond it; each contract gives only 9-12
   eligible weeks and the state resets at every roll and at missing days (Apr 4 and Oct 13 cut two contracts in half). Result: 1 weekly break in 15 months.
2. The 10:30 retest start is unreachable: the 15m structure resets each day, so the first pivot confirms at the 10:45 close at the earliest, the first break
   at 11:00, the first retest at 11:15. Observed retests: 0 before 11:00 (11h:5, 12h:20, 13h:28, 14h:24, 15h:8). Not a code error; a protocol consequence.
3. Missing-minute days are excluded whole, retroactively. A live system would not know at 09:31 that 15:59 will be missing; the full-day gate is not causal.
4. Risk varies a lot (mean $65, max $213.50 per MNQ), so $ results and R results disagree (H base +$179.50 but mean net R +0.001; later-test H +$88 but -0.293 R).
5. Report wording "1 weekly break (bull INIT Feb14)" is correct as known-time; the weekly bar is the week of Feb 10.

## Gates
| Gate | Verdict |
|---|---|
| Hashes / reproducibility | PASS |
| Price-bar completeness | PARTIAL (288/291; 2025 source files not bundled; no independent tick provenance) |
| Causality of engine (historical) | PASS (22 tests + 6 independent mutation cutoffs) |
| Fill arithmetic | PASS (132/132 replayed) |
| Primary A | FAIL (0 trades; untestable, not break-even) |
| H / DH diagnostics | no edge (H PF 1.08-1.12 on 51 trades; DH negative); not promoted |
| Volume profile B/C, Playback | BLOCKED |
| Go / no-go | NO-GO for any trading or deployment. V7 research design only. |

## V7 design (proposal, not run)
- Higher-timeframe context from a continuous series: at each roll use the overlap day both contracts traded, compute the old/new close difference known
  at that close, and shift only history that was already known (no future back-adjustment); never count the roll gap as a break.
- At least 26 weeks of weekly warm-up before the first scored date; measure how many sessions have a non-neutral weekly state BEFORE any P&L.
- Execution stays on raw dated-contract minutes exactly as V6.
- Compare W/D as soft context (report results split by state) vs hard gate, on new dates chosen and frozen before retrieval; no V6 dates.
- Fix the 15m warm-up so the registered window is reachable (e.g. carry 15m structure from the prior session or start the window at 11:15) — decide before data.
- Missing-data rule must be causal: invalidate from the missing minute forward, not the whole day.
- Volume profile B/C stays blocked until provenance/Playback is settled.
