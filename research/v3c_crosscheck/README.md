# V3C forward cross-check (Claude side)

HALO's frozen `V3CForwardPaperResearch` (NT8 indicator, MNQ 1-min, long-only) writes one CSV per RTH session
to `Documents\NinjaTrader 8\V3C_Forward_Paper\`. Claude can't read that folder, so every weekday after the close
Claude re-computes the same virtual trade independently from NinjaTrader 1-minute MNQ bars with `v3c_recompute.py`
and logs it to `v3c_crosscheck_log.csv`. Matching Jay's CSV/Output line against this log checks both sides.

- Start: Fri 2026-12-26. Stop: 20 counted sessions (full 390-bar RTH only; early closes and holidays are SKIP).
- Benchmark claimed by HALO (not verified by Claude): 172 sessions, 79 trades, +$2,229.50 net, PF 1.56.
- Research only. No orders, no strategy starts or stops, HALO/Guardian untouched.

Dry run before the start (not counted): 12-15 stand down (ER 0.35), 12-16 stand down (ER 0.40), 12-17 no setup,
12-18 target +$240.00, 12-21 stop -$95.50, 12-22 stop -$58.50, 12-23 no setup.

## Change 2026-12-24: track V3C-AM only
Jay asked to track only entries that open before 11:00 ET. The daily task now runs
`v3c_recompute.py <bars> <date> v3c_am_log.csv --last-entry 11:00` from Fri Dec 26 (20 sessions).
Same V3C rules otherwise; a first cross at/after 11:00 = NO_SETUP. HALO's V3C indicator is untouched.
Backtest of the cutoff: v3c_am_results.md. Checked: 12-18/12-21/12-22 match V3C; 2026-11-13 (13:32 entry) → NO_SETUP.
