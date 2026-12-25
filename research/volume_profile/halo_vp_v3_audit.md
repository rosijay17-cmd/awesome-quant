# HALO VP V3 — Claude review (2026-12-25)

Research only. Nothing was run in NinjaTrader; no account, connection, strategy or source folder was touched. ORB V5 untouched.

## Reproduced (all five scripts run from the unpacked archive)
- SHA256SUMS.txt: 68/68 OK. Locked protocol SHA-256 56105aee...44ad matches the copy in deliverables and the hash quoted in the report.
  (The archive cannot by itself prove the protocol was written before the runs.)
- 11 Analyzer receipts: all account Backtest, TradesCount 0 (10 probe days + MNQ Dec 4 forensic rerun).
- validate.py: 3,899/3,900 minutes exact (MES 1,950/1,950; MNQ 1,949/1,950). Direct matches: 60 full hours, 10 daily, 10 tails, weekly hist exact for both.
  Eligible: quarters 130+129 = 259/260, hours 30+30 = 60/60, days 5+4 = 9/10, weeks 1+0 = 1/2.
- MNQ Dec 4 15:59 minute: tick low 26921.50 vs reference 26925.25 (-15 ticks = -3.75 pts); close 26921.50 vs 26933.50 (-48 ticks = -12.00 pts); volume 15,032 vs 15,031 (+1).
  Final two records share timestamp 15:59:59.972, both 1 lot: 26933.50 then 26921.50.
- diagnostic_final_prints.py: of the 4 known bad-close cases only MNQ Nov 13 is flagged (433 ticks vs threshold 360).
  Misses: MES Nov 20 (89 vs 260), MNQ Nov 20 (510 vs 996), MNQ Dec 4 (48 vs 448). Rule unchanged; no tuning, no source substitution.
- run_tracker.py: 6 confirmed visits (MES 3, MNQ 3), each with hundreds of contracts over 75-225 timestamps; MNQ 1 reference UNKNOWN (Dec 4 rejection).
- test_v3.py: 17/17 pass. real_prefix_test.py: 260/260 prefixes, 258 with future bars mutated (historical mode only).
- Custom VA is frozen and distinct from native: single-bin expansion, lower tick on ties, gaps count as zero.
  I re-implemented the C# observer's Profile() in Python and it matches V1 profile() on tie and gap cases.

## Concerns
1. Terminal-print rule is structurally weak at the close: for the last print of the session "no later print within 2 ticks" is always true,
   the 4 x prior-minute-range threshold is largest exactly when closes are fast, and the "jump" is measured against a print with the SAME
   timestamp, whose order is not guaranteed. Report's conclusion (rule insufficient) is correct.
2. Tracker never labels sample-end references CENSORED (protocol requires it); MES ends with 3 plain UNTOUCHED. Cosmetic but must be fixed before counting "naked" levels.
3. The confirmed channel is untested on real data in the sense that matters: raw and confirmed were identical for all 6 visits (no borderline cases occurred).
4. Playback observer (compiled only, never run):
   a. Late start fails open: if started after 09:30 the 09:45 PREFIX prints from partial ticks; preRTH is always False on an RTH template, so nothing flags it.
   b. 16:00 cutoff only prints when a tick at/after 16:00 arrives; on an RTH template there may be none, so the final snapshot can silently vanish.
   c. MISSING logic: once the first cutoff is missed, every later cutoff prints MISSING for the day (fail-closed, but undocumented).
   d. Primary-bar vs tick callback order at a boundary is logged (tick count, last tick) but not enforced; good for diagnosis.
   e. Safety: refuses any account but Playback101; no order methods found. Unused 1-minute series.

## New test cases to add before V4
- Observer started at 09:40 must emit BLOCKED, not a partial 09:45 PREFIX.
- Session ending exactly at 16:00 with no later tick must emit a 16:00 PREFIX or an explicit MISSING.
- Two 1-lot prints at the POC price on two timestamps (both outliers) currently CONFIRM a visit.
- Same-timestamp pair swapped in order must give the same outlier verdict (or be marked ambiguous).
- Sample-end UNTOUCHED -> CENSORED.

## Gates
| Gate | Verdict |
|---|---|
| Data / aggregation fidelity | PARTIAL (3,899/3,900; MNQ week rejected; same-provider reference) |
| Custom VA definition frozen | PASS |
| Causal prefix mechanics | PASS historical only (260/260) |
| Native real-time / Playback | BLOCKED (not run; observer has gaps 4a-4b) |
| Outlier detector | BLOCKED (catches 1/4) |
| Naked POC tracker | PARTIAL (mechanics pass; censor label missing; confirmation untested on borderline data) |
| A/B/C readiness | BLOCKED |
Playback stays BLOCKED: it is platform-wide and the only connection is the live LUCID one running ORB V5. It needs a separate PC/NT install with Jay's explicit OK.
