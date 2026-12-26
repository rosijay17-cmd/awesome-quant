# VP-LIT V2 — timeframe grid (registered before any run, 2026-12-26)

Same data, setups, entries, exits, costs and halves as VP-LIT V1 (PROTOCOL.md, sha256 8604e455...73af). Only two things vary:

Profile window N (sessions of history in the levels):
- N=1  yesterday only (V1 baseline)
- N=2  composite of the last 2 sessions
- N=5  composite of the last 5 sessions (weekly)
Composite = all RTH 5-min bars of sessions D-N..D-1 in the same contract, one profile (POC, 70% VA).
Regime for window N: composite POC of D-N..D-1 vs composite VA of D-2N..D-N-1 (BALANCED inside, UP above, DOWN below).

Bracket length B for S2 (80% rule) and S3 (acceptance): 15, 30, 60 minutes from 09:30; two consecutive closes; signal must complete by 15:00.
S1 (fade) does not use brackets, so it runs once per N.

Grid: S1 x 3 N + S2 x 9 (N,B) + S3 x 9 (N,B) = 21 variants. All reported, none dropped.
Pass bar per variant (same as V1): >= 60 trades, stress net > 0 in both halves, base PF > 1.2.
Extra rule because 21 variants are tried: a passing variant must also have both neighbours on the B axis (or the N axis for S1) net positive at stress cost; otherwise it is labelled LUCKY.
Expected by chance: with 21 tries, 1 or 2 variants can look good with no real edge.
A variant that passes both rules is only a CANDIDATE for a registered forward test on new dates. Nothing is deployed.
