# Live mandate — Lucid accounts (agreed with Jay 2026-12-22)

## Status
- LDE05096807890010 failed its trailing drawdown on 2026-12-21. The failure came from manual trades; ORB placed 0 trades there.
  OrbMesLiveV3 (dep_d323d9764d76) was stopped and removed from the registry on 2026-12-22. The account was flat with no orders before and after the stop.
- New accounts: Jay will link the accounts that passed their evaluation. None were visible in NT8 at the time of writing.
  The mandate applies only to account IDs that Jay names after they are linked.

## Jay's answers (2026-12-22)
| Question | Answer |
|---|---|
| Strategies allowed | ORB C + MTF V4 (frozen versions only) |
| Size and loss limits | "What u recommend" — see recommendation below |
| Manual trading on managed accounts | No: strategy-only accounts |
| Stopping a strategy | Claude may stop first and tell Jay afterwards. Deploying or restarting still needs Jay's yes |

## Recommended sizing
| Strategy | Size | Guards | Reason |
|---|---|---|---|
| ORB C (OrbMesLiveV3, frozen) | 1 MES | Built in: MaxDailyLossUsd 300, MaxDrawdownUsd 450. Account day stop -$500 | 2-year max DD $572; fits well inside the $2,000 trailing limit |
| MTF V4 + BlackoutSet 2 (frozen) | 1 MNQ, **only on its own account, and only after Jay re-confirms** | Account day stop -$500 | Max DD $1,742 actual. Monte Carlo DD median $2,643, p95 $4,699. The median is already above the $2,000 limit, so it has roughly a coin-flip chance of failing a 50K Flex account. Forward (shadow) record started only on 2026-12-21 |

- Never run both strategies on one account: their drawdowns would add up against the same $2,000.
- Any size change is a new version with its own trade count (frozen-settings rule).

## Operating rules
- Execution happens only through the NT8 strategies on Jay's desktop. No discretionary orders from Claude.
- Scheduled checks stay read-only.
  Exception: Claude may stop a strategy when an account is down $500 on the day, when the strategy is stuck or broken, or when the account fails.
  Each stop is reported to Jay at once.
- Never touch other accounts (Sim, APEX, LDF, failed LDE accounts), and never touch Jay's manual trading accounts.
- Never ask for passwords or keys in chat.

## Approval (Jay, 2026-12-22: "Agree to all")
- On the new passed Lucid accounts, once linked: ORB C (OrbMesLiveV3, frozen) at 1 MES, one strategy per account, strategy-only.
- MTF V4 stays SHADOW until it has about 30 forward trades. Then it gets a fresh review before any live use, and only on its own account.
- Before deploying, Claude confirms each new account number with Jay. It also checks the account's balance, status and that it is flat.
- Scheduled checks (9:14, 10:01) were updated to "live ORB paused".

## Update: V4 deployed (Jay, 2026-12-22: "Let's do 3 and deploy")
The program is the Lucid **Daily EOD 50K eval** (not Flex). Rules: floor (MLL) $48,000, daily loss limit $1,200, consistency 40%, 2 trading days minimum.

Dashboard numbers before deployment (2026-12-21 evening):

| Account | Balance | Room to floor | Target | Still to go |
|---|---|---|---|---|
| LDE05096807890012 | $52,089 | $4,089 | $7,220 | $5,131 |
| LDE05096807890013 | $51,599 | $3,599 | $7,345 | $5,746 |
| LDE05096807890014 | $51,159 | $3,159 | $5,945 | $4,786 |
| LDE05096807890015 | $48,876 | $876 | $3,000 | $4,124 (see below) |

**OrbMesLiveV4** = OrbMesLiveV3 signal logic unchanged, with these differences:
- 3 MES.
- Guards: MaxDailyLossUsd 900, MaxDrawdownUsd 1350.
- AllowedAccount limited to 0012/0013/0014.
- Source sha256 67ac3c0bea94458018f5446ce4ffab9d0dc34a9cb01f5e5682002c027e0f24da.

It is a new version, so its trade count starts at 0.

Validation on the Backtest account (MES 12-26, 5-min, 2026-09-11 to 2026-12-11): V3 and V4 made the same 11 trades on the same dates and times. V4 P&L was exactly 3× V3: +$4,031.25 against +$1,343.75. Max drawdown was $742.50 against $247.50.

Deployments (MES 03-27, 5-min, all Realtime at 2026-12-22 01:10 UTC, every account flat with no orders):

| Account | Deployment | NT id |
|---|---|---|
| LDE05096807890012 | dep_4bce4963b357 | 389908843 |
| LDE05096807890013 | dep_5c42e64a9b9b | 389908844 |
| LDE05096807890014 | dep_6adca4eb1e33 | 389908845 |

When Claude may stop a strategy (and then tell Jay at once):
- the strategy is Faulted, stuck or frozen;
- a second strategy appears on the account;
- the account is down $1,000 on the day;
- the account fails.

The $1,000 line replaces the 1-MES "$500" line. It sits between the strategy's own $900 guard and Lucid's $1,200 daily loss limit, so it only acts if the strategy's own guard misses.

Scheduled checks at 9:14 and 10:01 were updated to watch these three deployments. The 15:46 resolve logs one ORB_C_LIVE_V4_<acct> row per account.

## Update: 0015 added, no more manual trading (Jay, 2026-12-22)
Jay first said "Leave 0015 alone for now", then changed it to "Actually bring 0015 into the fold. No more manual trading".

**Deployment on 0015**
- OrbMesLiveV3: frozen, 1 MES, guards 300/450, AllowedAccount set to LDE05096807890015 as a deploy parameter.
- Deployment dep_ca4ee589db0c (NT id 389908846), MES 03-27 5-min.
- Realtime at 01:15 UTC. The account was flat, with no orders and no other strategy, before deployment.
- Why 1 MES rather than 3: 0015 has only $876 above the floor. V4's $900 daily guard alone is bigger than that.
- 1 MES 2-year max drawdown: $572.

**Accounts**
- All four Lucid evals (0012–0015) are strategy-only.
- Jay has stopped manual trading on them. Any position or order that did not come from the strategy is an alert.

**Stop line**
- 0015: Claude may stop at −$500 on the day.
- 0012–0014: −$1,000 on the day.

**Updates**
- Jay is deleting his TradingView app. From now on, updates reach him only through Claude.
- The TradingView MCP stays as the fallback price feed, and the B-opt 4h data comes from it.

## Update: strategies frozen; 0015 failed; 0016 replaces it (2026-12-22)

**Freeze**
- The Dec 22 01:10 UTC deployments froze. Bars kept arriving, but CurrentBar stopped advancing, so OnBarUpdate stopped running.
- Redeploys froze too, both headless (13:02 UTC) and in chart mode (13:31 UTC).
- Likely cause: last night's hot ReloadNinjaScript. A strategy deployed before the reload kept running normally.
- With Jay's yes, all ORB strategies were stopped. The fix is a full NinjaTrader restart, which is still pending (Jay is away from home).

**0015 failed**
- With no strategy running, Jay traded MNQ by hand on 0015: shorts from 9:43 to 9:44 and from 9:45 to 10:21 ET, about −$572 before fees.
- That took 0015 through its $48,000 floor. Jay reports the account as failed.

**0016 replaces 0015** (Jay: "0015 is blown. Replace with 0016.")
- LDE05096807890016, Daily EOD 50K eval: balance $50,521, $2,521 above the floor, 1 trading day so far, profit target $3,000.
- Plan: OrbMesLiveV3 at 1 MES, guards 300/450, AllowedAccount = LDE05096807890016. These are the same settings as 0015's slot.
- Stop line: −$500 on the day.
- Strategy-only. Any manual position or order is an alert.
- 0016 is not yet in NinjaTrader's account list. It should appear after the restart.

## Redeployed after a full NinjaTrader restart (2026-12-22, 19:33 UTC)
Jay restarted NinjaTrader: Lucid reconnected at 19:31:48 UTC. Before deploying, I checked that all four accounts were visible (0016 included), flat, had no orders and had no strategy running.

| Account | Strategy | Deployment | NT id |
|---|---|---|---|
| 0012 | OrbMesLiveV4, 3 MES, 900/1350 | dep_6b0d4c344369 | 389908855 |
| 0013 | OrbMesLiveV4, 3 MES, 900/1350 | dep_f7f1255fbaa4 | 389908856 |
| 0014 | OrbMesLiveV4, 3 MES, 900/1350 | dep_4b9f34cc6fb1 | 389908857 |
| 0016 | OrbMesLiveV3, 1 MES, 300/450 | dep_beb5e7999362 | 389908858 |

All four were deployed headless on MES 03-27, 5-minute bars, and all reached Realtime. On the 19:35 bar close, the 5-minute series counter moved from 1073 to 1074 on all four, so they are not frozen.

**Note on freeze checks:** check `runtime.currentBars[0]` from ListStrategies for the 5-minute series. `current_bar` in GetDeployedStrategyState can show the daily series (about 298), which barely moves. The 9:14, 9:21 and 10:01 scheduled checks were updated with the new deployment ids and this note.

## 2026-12-23: Lucid mandate ended

- Jay: "I blew the accounts." At about 08:07 ET, CrossTrade showed no strategy on any account, the Lucid connection was disconnected, and every account was flat.
- Jay: "Switch it to apex account on ninja trader." The scheduled checks (9:14 and 10:01) now only watch the Apex performance account PAAPEX3535160000036, against Rule 2 (+$350 / −$250 / $750 cap). Nothing is touched, and no account has stop authority.
- Jay says ORB also runs on Sim. CrossTrade did not see it on Sim101 or SimAccount2; it may be running in chart mode.
- 2026-12-23 13:17 UTC: Jay said yes ("Yeah, yeah, please do"), so I deployed OrbMesLiveV4 on **Sim101** (3 MES, guards 900/1350, AllowedAccount=Sim101) as dep_499411ed298e (NT 389908877). It reached Realtime. This is simulated money only. The chart copy should stay disabled so two ORBs don't trade Sim101.
