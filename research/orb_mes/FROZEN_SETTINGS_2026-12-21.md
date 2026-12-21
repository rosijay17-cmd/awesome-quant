# Frozen forward-test settings (SHADOW) - effective 2026-12-21

Agreed with Jay on 2026-12-20. These settings are LOCKED for the forward test. No parameter, filter,
window or rule changes until the checkpoints below. Paper (SHADOW) only: no orders, no strategy attached
to any account (Sim101, APEX, Lucid or other).

Change rule: if anything has to change, it becomes a NEW version with a new name, its trade count restarts
at 0, and the old version keeps running unchanged until Jay decides. Bug fixes in the tracking (logging,
data, timing) are allowed and must be noted in the log; they are not rule changes.

## Trend policy - Master Trend Finder V4 (MNQ)

| Item | Frozen value |
|---|---|
| Log name | MTF_V4_BO2_SHADOW |
| Code | research/orb_mes/MasterTrendFinderV4.cs (commit 3729d5e) |
| Source SHA-256 (repo copy) | 63618fb1423c4ea9b966e9e34939028e6f5a434164461810fd12085aa169c56d |
| Source SHA-256 (NT8 copy, same file + UTF-8 BOM) | ff3ce1fc3ee1bbfd11f0eeb1c24d6780dd8e85ff7edba74f438a2d94a29aa3c8 |
| Instrument / bars | MNQ front month (03-27 until NT8 rollover ~2027-03-11), 15-minute, CME US Index Futures ETH |
| Parameters passed | MaxBars 12, BlackoutSet 2, TradeFromYmd 20261221, TradeToYmd 0 |
| Strategy defaults (not overridden) | EntryLength 55, ExitLength 20, EmaLength 200, RequireFresh 1, UseAdx 1, DiLength 14, AdxSmoothing 14, AdxMin 20, AtrLength 14, AtrMult 3.0, StartHm 930, EndHm 1500, MaxTradesPerSession 8, UseCooldown 1, CooldownBars 5, Direction 0 (both), ExitOnClose 0, FlatHm 0 |
| Blackouts (no new entries, fill time ET) | 10:00-10:30, 11:30-13:00, 13:30-14:00 |
| Fill model / costs | Standard fill, 1 tick slippage, $1.24 commission per trade |
| Run | Daily 17:23 ET, NT8 isolated Backtest account only |
| Backtest expectation (in-sample) | ~0.6 trades/day, +$56/trade, win 53%, PF 1.6, max DD $1,742, MC DD p95 $4,699 |
| Warning level | paper drawdown > $2,600 (1.5x backtest worst) |
| Checkpoint | 30 trades (~early March 2027) |

## ORB policies (MES) - unchanged, frozen as already defined

| Log name | Rules (as in the 10:01 ET task) | Research file |
|---|---|---|
| ORB_SHADOW (B) | Daily close vs EMA20 side filter; OR 09:30-09:55; width 0.15-0.80%; first 5m close beyond OR 10:00-11:55; stop OR mid; target 2R; exit 15:45 | orb_mes_results_optimized.md |
| ORB_HTF_BE_SHADOW (B-opt) | B + 4H close vs 4H EMA20, close vs week open and day open; breakeven after a bar closes at 1R | orb_mes_results_optimized.md |
| ORB_PD_ER_BE_SHADOW (C) | B + close beyond PDH/PDL + efficiency ratio >= 0.30; breakeven at 1R | orb_mes_results_breakeven.md |
| PLAN_CALL_SHADOW | Pre-open call locked before 10:00 ET; only chooses which (or none) of B/B-opt/C | - |
| V92_SHADOW (MNQ) | V9.2 opening short, unchanged | - |

Checkpoints: mechanics review end of January 2027; first performance read mid-March 2027 (B vs B-opt, MTF);
full verdict summer 2027 (C, B-opt). Judge a strategy only after >= 30 trades.

## Rejected / not in the test

- MTF blackout filter on MES: rejected (no preset beat "none" in both years).
- MTF V3 flat-by-16:55: rejected (fails both-years rule).
- MACD Anti: shelved.

## ORB_C_LIVE - automated demo trading (added 2026-12-21)

Authorized by Jay for account **LDE05096807890010 only** (Lucid 50K demo, ~$2,000 trailing limit).
Every other account remains hands-off.

| Item | Value |
|---|---|
| Strategy class | OrbMesLiveV1 (NinjaTrader 8, runs on Jay's desktop) |
| Logic | Identical to research policy C (OrbMesDomV2 ModeBase 3, ER >= 0.30, BE at 1R, width 0.15-0.80%) |
| Size | 1 MES contract, fixed |
| Bars | 5 minute, "CME US Index Futures RTH" |
| Account lock | AllowedAccount = LDE05096807890010 (also runs on "Backtest" for checks) |
| Guards | MaxDailyLossUsd 300; MaxDrawdownUsd 1000 (from live-trade peak) -> no new entries |
| Start | StartBehavior WaitUntilFlat; RealtimeErrorHandling StopCancelCloseIgnoreRejects |
| Repo sha256 | 4bdf00144aab473d898059cf7cac8c689dd6cecc73f0c19625d9fe6e6f140e34 |
| NT8 copy sha256 | 7ea9f4133a51afea948f32db2940ef13537106581f5a30b87c21a94d4a163dc4 |

Validation (isolated Backtest account, Standard fill, 1 tick slippage): all 8 MES contracts
03-25..12-26 match the research C reference exactly, trade for trade count and gross
(orb_c_live_v1_validation.csv). 99 trades, gross +$2,955, net +$2,832 after $1.24/trade, max DD $572.

Same change rule: any edit = new class name (OrbMesLiveV2) and a new trade count.

### ORB_C_LIVE version history (2026-12-21) - current live version: OrbMesLiveV3

| Version | Status | Change vs previous | Repo sha256 |
|---|---|---|---|
| OrbMesLiveV1 | retired | - | 4bdf0014...140e34 |
| OrbMesLiveV2 | retired | Daily EMA series pinned to "CME US Index Futures RTH" (account-mode deploy forces ETH on the primary series); MaxDrawdownUsd 1000 -> 450 (keeps a wide buffer inside Lucid's ~$2,000 trailing limit) | 46fdef01...cb3f4d |
| **OrbMesLiveV3** | **LIVE** | Daily series requests 300 bars explicitly. Live, V2 loaded only 1 daily bar (needs 21 for EMA20), so it could never trade | eab27316...40f223 |

- V3 NT8 copy sha256 12114eaa...0d4451; assembly 070e24dab6ef4a66bc522a3614c58b39.
- V2 and V3 were both validated on ETH-hours 5-minute bars (how account mode runs) on the isolated Backtest account:
  all 8 contracts 03-25..12-26 match reference C exactly (orb_c_live_v2_v3_validation.csv).
- Deployed 2026-12-21 13:36 UTC (08:36 ET): deployment dep_50bddfe60dae, NT strategy id 389908838,
  LDE05096807890010 / MES 03-27 / 5 min, Realtime, daily bars loaded = 298.
- Trade logic, parameters and size are unchanged from research C. The live trade count starts at 0 with V3.
- 09:25 ET redeploy (Jay approved): the first V3 copy (dep_50bddfe60dae) stayed "Realtime" but its 5-min bar
  counter froze at 1002 while NT8's chart kept printing bars. Stopped it (flat, no orders) and redeployed the
  same class/settings as dep_d323d9764d76 (NT id 389908839). Verified at 09:30 ET: counters advanced
  [1011, 298] -> [1013, 299]. Same version, so the live trade count is unaffected (still 0).
  The 9:14/10:01 checks now also alert on a frozen counter.
