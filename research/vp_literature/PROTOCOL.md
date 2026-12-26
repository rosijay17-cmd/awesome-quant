# VP-LIT V1 — literature-faithful volume profile entries on MES 5-min (registered before any run)

Registered 2026-12-26 by Claude at Jay's request. Research only: offline, no NinjaTrader, no orders, no account.
Sources: Chutka 2021 (POC = equilibrium; balance -> price returns to POC; imbalance -> new equilibrium), Steidlmayer/Dalton 70% value area and 80% rule.
Data: NT MES 5-min ETH dumps (scratchpad/asia), front contract per date (vp_common.front_map), RTH 09:30-16:00 bars, 500 sessions 2024-12-11..2026-12-16.
Profile: APPROXIMATE. Each 5-min bar's volume spread evenly over its tick range; POC = max volume tick; 70% VA by 2-tick expansion (vp_common.profile). Not true volume-at-price.
Prior sessions D-1, D-2 = previous two RTH sessions in the SAME contract's data (no roll adjustment needed).

Regime (from D-1 POC vs D-2 value area):
- BALANCED: VAL2 <= POC1 <= VAH2
- UP: POC1 > VAH2;  DOWN: POC1 < VAL2

Levels for day D = D-1 profile (POC, VAH, VAL). Signals on 5-min bar closes 10:00-15:00 ET; entry = next bar open; one trade per setup per day.
Exits: stop (fill at stop, or at bar open if it gaps through), target (touch), else close of the 15:50 bar. Stop checked first if both touched in a bar.
Risk gate (S1, S2): skip if reward to target < risk to stop at entry.
S1 FADE (BALANCED only, day opens inside VA): short when a bar's high >= VAH and close < VAH; stop = that bar's high + 1 tick; target POC. Long mirror at VAL.
S2 80% RULE (any regime): day opens outside VA; two consecutive 30-min brackets (from 09:30) close inside VA (VAL < close < VAH); trade toward far edge;
   stop = extreme of the two brackets + 1 tick beyond; target = far VA edge. Signal must complete by 15:00.
S3 ACCEPTANCE (UP regime long / DOWN regime short): two consecutive 30-min brackets close beyond VAH (UP) or VAL (DOWN); stop = VAH - 1 tick (VAL + 1 tick); no target, time exit.
COMBINED: first S1/S2/S3 entry of the day.
Costs: base $3.74 per round trip (same as ORB C research); stress base + $2.50 (2 extra ticks).
Report per setup and combined: trades, win %, net, PF, max closed drawdown, $/trade, split Y1 (first 250 sessions) / Y2 (last 250), plus ORB C on the same dates.
Pass bar for "worth a forward test": >= 60 trades, net > 0 in BOTH halves under stress costs, PF > 1.2 base. Otherwise rejected. No rule changes after seeing results; any change = new version on new dates.
