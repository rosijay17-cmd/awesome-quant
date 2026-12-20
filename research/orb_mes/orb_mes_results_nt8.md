# ORB MES — NinjaTrader 8 cross-check (research only)

Strategy `OrbMesDomV1.cs` (NT8 Strategy Analyzer, isolated Backtest account).
Contract MES 12-26, 5m bars, "CME US Index Futures RTH" trading hours, 1 tick slippage.
Trades span Sep 15 – Dec 10 2026 after a 1-month indicator warm-up. Net = gross − $1.24 per trade.

| Strategy | NT8 trades | NT8 net | NT8 PF | NT8 max DD | TradingView, same window |
|---|---|---|---|---|---|
| B | 27 | +$503 | 1.41 | $585 | 27 trades, +$473 |
| B-opt | 20 | +$1,236 | 3.36 | $338 | 12 trades, +$921 |
| C | 10 | +$1,333 | 5.41 | $246 | 12 trades, +$1,289 |

How the two compare:
- B matches TradingView on 23 of 27 trades. The 4 that differ fall on days when the daily trend bias was right at the EMA20 line. NT8 builds its daily bar from regular trading hours (RTH) only, while TradingView's futures daily bar covers the full session.
- B-opt differs the most, mainly in the 4H/weekly alignment filter, because NT8 builds its 4H bars from RTH sessions. Direction and conclusion are the same.
- All three strategies are profitable on both platforms over this window. The ranking matches (C and B-opt ahead of B).

Order-flow (SuperDOM) confirmation with Tick Replay: the first attempt over 4 months timed out at 10 minutes while downloading historical ticks. Pending.

## Order-flow (SuperDOM) confirmation: B, Tick Replay, Sep 15 – Dec 10 2026

The trade-by-trade delta from Tick Replay tags each trade as buyers lifting the ask or sellers hitting the bid. These are the same numbers as the SuperDOM buy/sell volume columns.

| Variant | Trades | Net (after $1.24/trade) | PF | Max DD |
|---|---|---|---|---|
| B, no filter (Tick Replay) | 27 | +$698 | 1.52 | $523 |
| B + breakout-bar delta agrees | 27 (identical) | +$698 | 1.52 | $523 |
| B + bar delta ≥ 15% of volume + session cum delta agrees | 2 | +$93 | 1.92 | $104 |

- The basic filter rejected nothing. Every breakout bar already had delta in the trade direction, because a 5m close beyond the opening range is itself a net-aggression bar. The filter only repeats what the breakout already says.
- The strict filter cut 25 of 27 trades, including the four big November trend-day winners (+$1,341). It removes the edge along with the noise.
- Verdict (Jay's rule, "add it if it helps"): order-flow confirmation does not help this ORB, so it is not adopted. Book imbalance (live depth) could not be backtested; it is available on Sim only.
- Tick Replay vs standard bars: on standard bars B made +$503; with Tick Replay, +$698. Three trades differ because of intrabar ordering and fills, which is useful for judging how sensitive fills are.

## Two-year NinjaTrader backtest (Dec 2024 – Dec 2026)

Run 2026-12-19 with `OrbMesDomV2` (same logic as V1 plus a trade-from / trade-to date window).
Each quarterly MES contract (03-25 … 12-26) was run only over its front-month window, with about 45 days
of warm-up loaded beforehand so the trend filters are ready, and no overlap between contracts.
Standard 5-minute bars, CME US Index Futures RTH, 1 tick slippage, isolated Backtest account.
Net = NT gross minus $1.24 per round trip. Per-contract numbers: `orb_mes_nt8_2yr_by_contract.csv`.

| Strategy | Year 1 (Dec 24–Dec 25) | Year 2 (Dec 25–Dec 26) | 2 years | Gross PF (2 yr) | TradingView 2 yr (Y1 / Y2) |
|---|---|---|---|---|---|
| B | 124 trades, −$549 | 128 trades, +$1,495 | 252 trades, +$946 | 1.11 | −$960 / +$1,181 |
| B-opt | 97 trades, −$393 | 95 trades, +$2,546 | 192 trades, +$2,153 | 1.36 | −$161 / +$1,843 |
| C | 46 trades, +$585 | 53 trades, +$2,247 | 99 trades, +$2,832 | 1.88 | +$593 / +$1,419 |

Net by quarter (03-25 → 12-26):
- B: −257, +19, −256, −55, −336, +1,577, −740, +994
- B-opt: −1,117, +265, +10, +449, −437, +1,450, −22, +1,555
- C: −97, +386, +198, +99, −264, +1,048, −27, +1,490

Takeaways
- Same shape as TradingView: C is the only one profitable in both years; B and B-opt lose in year 1 and win in year 2.
- NinjaTrader is a bit more optimistic in every case (RTH-only daily/4H bars change some bias days).
  B-opt trades ~50% more often in NT because its 4H bars are built from RTH only.
- Most of the profit comes from two quarters (Mar–Jun 2026 and Sep–Dec 2026); the rest is roughly flat.
- Max drawdown is not reported here: the summary-only mode used for these 24 runs does not return it.

## Grid search on C (NT8, Dec 2024 – Dec 2026, net of $1.24/trade)

Sweep: ErMin {0.2, 0.3, 0.4} × BE at 1R {off, on} × max OR width {0.8%, 1.0%}; 12 settings × 8 contracts = 96 runs (`orb_mes_nt8_grid_C.csv`).

| ER | BE | WMax | Year 1 | Year 2 | Total | Trades |
|---|---|---|---|---|---|---|
| 0.3 | off | 0.8 | 388 | 2,456 | 2,843 | 99 |
| **0.3** | **on** | **0.8** | **585** | **2,247** | **2,832** | **99** (current) |
| 0.3 | on | 1.0 | 463 | 2,183 | 2,646 | 104 |
| 0.3 | off | 1.0 | 144 | 2,392 | 2,536 | 104 |
| 0.2 | off | 0.8 | −172 | 2,364 | 2,192 | 122 |
| 0.4 | on | 0.8 | 309 | 1,410 | 1,719 | 73 |
| 0.2 / 0.4 others | | | | | 1,490–1,976 | |

Verdict: no setting beats the current one in both years. ER 0.3 is the top row for every combination of the other two knobs; 0.2 adds losing trades in Year 1 and 0.4 cuts Year-2 winners. Breakeven off gives the same total ($11 more) but trades a better Year 2 for a worse Year 1, so it does not pass the rule. Current C is kept unchanged.

## Monte Carlo on C (NT8 trades, `mc_nt8_C.py`)

Bootstrap of daily P&L (99 trades over ~502 sessions), 20,000 one-year paths, 1 MES contract.

| Scenario | 5th pct | Median | 95th pct | P(losing year) | Median max DD | 95th pct DD | P(DD ≥ $1,000) |
|---|---|---|---|---|---|---|---|
| All 99 trades | −$71 | $1,377 | $2,989 | 5.8% | $472 | $971 | 4.4% |
| Best 3 trades deleted (Nov 16/19/20 2026) | −$511 | $719 | $1,957 | 16.8% | $505 | $1,076 | 7.0% |
| Year 1 only, repeated | −$495 | $574 | $1,678 | 18.7% | $456 | $975 | 4.3% |

Historical max drawdown $572; losing streak median 5, 95th percentile 9. Net PF 1.83, win rate 46%. Three trades in Nov 2026 contribute $1,375 of the $2,832, so the stressed rows are the planning case.

## MACD Anti (Raschke 3-10-16 SMA), first pass — 15-minute MES, RTH

Strategy: `MacdAntiV1.cs`. Defaults: Lookback 20, prior trend required (40 bars), no signal-line touch required,
setup expires after 10 bars, stop beyond pullback extreme, max 2 trades/day, entries 9:45–15:00 ET, exit 15:45 ET.
Net = NT gross minus $1.24 per trade. Raw rows: `macd_anti_nt8_15m.csv`.

| Contract | Net @1.5R | Net @2R |
|---|---|---|
| 03-25 | +614 | +78 |
| 06-25 | +325 | +342 |
| 09-25 | −1,269 | −1,176 |
| 12-25 | +179 | +55 |
| 03-26 | −883 | −1,050 |
| 06-26 | +599 | +662 |
| 09-26 | −87 | −411 |
| 12-26 | +1,219 | +1,167 |
| **Year 1** | **−151** (181 tr) | **−701** (178 tr) |
| **Year 2** | **+848** (189 tr) | **+368** (186 tr) |
| **Two years** | **+697** (370 tr) | **−333** (364 tr) |

Verdict: fails the both-years rule. About $1.90 net per trade at 1.5R — commission and one tick of slippage eat most of the edge.
Strategy C made ~$2,830 on 99 trades over the same two years. Not added to the shadow plan.

### MACD Anti — 30-minute (Linda's timeframe), target 1.5R, with/without signal-line touch

Net after $1.24/trade. Raw rows: `macd_anti_nt8_30m.csv`.

| Contract | No touch | Touch required |
|---|---|---|
| 03-25 | +29 | +106 |
| 06-25 | +1,066 | −690 |
| 09-25 | +734 | +266 |
| 12-25 | −66 | +161 |
| 03-26 | −586 | +170 |
| 06-26 | +846 | −395 |
| 09-26 | −25 | −44 |
| 12-26 | −819 | −384 |
| **Year 1** | **+1,763** (84 tr) | −156 (45 tr) |
| **Year 2** | **−583** (98 tr) | −652 (50 tr) |
| **Two years** | **+1,181** (182 tr) | **−808** (95 tr) |

Verdict: still fails the both-years rule. The 15-minute version lost in Year 1 and won in Year 2; the 30-minute
version did the opposite. A real edge should not flip sign with the timeframe — this looks like noise.
Requiring the signal-line touch made it worse. MACD Anti is shelved for MES intraday.

## MASTER TREND FINDER (Jay's TradingView strategy) — MNQ 15-minute RTH, NT8 port

Port: `MasterTrendFinderV1.cs` (Donchian 55/20, EMA 200, ADX>=20 with DI direction, 3 ATR trailing stop,
entries 09:30–15:00 ET, max 8/session, 5-bar cooldown). Net = gross − $1.24/trade. Raw rows: `master_trend_finder_nt8_mnq15.csv`.

| Contract | Hold overnight (as in Pine) | Flatten at close |
|---|---|---|
| 03-25 | −2,004 | −1,745 |
| 06-25 | +1,912 | +1,195 |
| 09-25 | −516 | −1,102 |
| 12-25 | +1,699 | +1,799 |
| 03-26 | −5,592 | −3,847 |
| 06-26 | +5,120 | +5,206 |
| 09-26 | −1,863 | −3,268 |
| 12-26 | +1,371 | +6,454 |
| **Year 1** | +1,092 (97 tr) | +146 (131 tr) |
| **Year 2** | −964 (106 tr) | +4,545 (144 tr) |
| **Two years** | **+128** (203 tr) | **+4,691** (275 tr) |

TradingView cross-check (MNQ1! 15m RTH, 2024-12-12 → 2026-12-16, own engine with bar magnifier): +$2,157 net,
172 trades, PF 1.07, max drawdown $7,341. Longs +$8,468 (PF 1.84), shorts −$6,311 (PF 0.70).

Verdict: as written it is roughly breakeven on both platforms with very large quarterly swings (−$5.6k to +$5.1k per quarter
on one MNQ). Flattening at the close improves the total but Year 1 is only +$146 and two quarters carry everything.
Shorts are the leak on TradingView — long-only is the obvious next test.

### Master Trend Finder — full 23-hour session (ETH bars) and long-only tests

Same rules; entries still only 09:30–15:00 ET. On ETH the indicators see overnight bars and stops work around the clock.
Net after $1.24/trade. Raw rows: `master_trend_finder_nt8_mnq15_eth.csv`, `master_trend_finder_nt8_mnq15_longonly.csv`.

| Contract | ETH, both directions | ETH, long only | RTH long only, hold | RTH long only, flatten |
|---|---|---|---|---|
| 03-25 | +2,483 | +701 | −664 | −690 |
| 06-25 | +498 | −679 | −2,093 | −155 |
| 09-25 | +403 | +634 | −511 | −934 |
| 12-25 | +890 | +213 | +731 | +552 |
| 03-26 | +321 | +988 | +611 | −211 |
| 06-26 | +3,304 | +1,722 | +4,306 | +2,934 |
| 09-26 | −1,083 | +344 | +1,168 | +442 |
| 12-26 | +3,705 | −737 | +1,369 | +1,480 |
| **Year 1** | **+4,274** (199 tr) | +868 | −2,536 | −1,228 |
| **Year 2** | **+6,247** (163 tr) | +2,317 | +7,455 | +4,646 |
| **Two years** | **+10,522** (362 tr) | +3,185 (186 tr) | +4,919 | +3,418 |

TradingView cross-check, full session (MNQ1! 15m, futures default session, 2024-12-12 → 2026-12-16):
**+$10,604 net, 362 trades, PF 1.21, max drawdown $3,197.** Longs +$4,153, shorts +$6,451. NT8 and TradingView agree almost exactly.

Verdict: the full-session version passes the both-years rule, with 7 of 8 quarters positive (worst −$1,083).
RTH long-only fails Year 1. On full-session bars the shorts become profitable — the overnight data is what fixes them.
Caveats: PF 1.21 is modest, average trade ~$29, and max drawdown ~$3.2k on one MNQ (versus $572 for strategy C).
Four variants were tried, so expect some selection optimism; a Monte Carlo and a SHADOW forward test come next.

## Master Trend Finder V2: maximum time in trade (MaxBars)

Asked for: cap the hold time (baseline averages ~30 bars, about 7.5 hours). V2 adds `MaxBars`:
exit at market once a trade has been open that many 15-minute bars. Everything else is unchanged
(full ETH session bars, entries 9:30-15:00 ET, both directions, 1-tick slippage, $1.24/trade commission subtracted).
Per-contract data: `master_trend_finder_nt8_mnq15_maxbars.csv`.

| MaxBars | Max hold | Year 1 net | Year 2 net | Two years | Trades | Quarters positive |
|---|---|---|---|---|---|---|
| off (baseline) | none | +4,274 | +6,247 | +10,522 | 362 | 7/8 |
| 4 | 1 h | +222 | +4,881 | +5,102 | 515 | 5/8 |
| 8 | 2 h | -173 | +7,130 | +6,958 | 455 | 5/8 |
| 12 | 3 h | +4,505 | +6,178 | +10,684 | 415 | 6/8 |
| 16 | 4 h | +2,600 | +7,408 | +10,008 | 394 | 6/8 |
| 20 | 5 h | +2,295 | +8,046 | +10,341 | 369 | 5/8 |
| 24 | 6 h | +3,344 | +9,226 | +12,570 | 367 | 6/8 |

Reading:
- 4 bars (1 hour) roughly halves the profit and Year 1 is close to zero; 8 bars loses money in Year 1. Both are rejected.
- From 12 to 24 bars the result sits on a flat plateau at about the baseline's profit. None of these settings beats
  the baseline in both years (12 wins Year 1 and trails slightly in Year 2; 16-24 win Year 2 and trail in Year 1), so under
  the both-years rule none counts as an improvement. A cap of 12 bars or more does, however, cost close to nothing.
- Drawdown is not reported by the sweep; a standalone run is needed before any setting is adopted.

### MaxBars = 12 standalone run and Monte Carlo

Trade list: `master_trend_finder_nt8_mnq15_mb12_trades.csv` (415 trades, net of $1.24 each).

| Metric | Value |
|---|---|
| Net, two years | +$10,684 (Year 1 +$4,505, Year 2 +$6,178) |
| Max drawdown (actual sequence) | $2,338 (Year 1 $2,198, Year 2 $2,338) |
| Win rate / avg win / avg loss / PF | 50.4% / $252 / -$204 / 1.25 |
| Longs / shorts | +$5,066 / +$5,618 |
| Hold time | average 4.0 h, median 3.0 h |
| Exits | 291 time exits, 124 stop losses |
| Longest losing streak | 7 |
| Monte Carlo (10,000 resamples) drawdown | median $4,438, 95th pct $8,422, 99th pct $11,059 |
| Monte Carlo two-year total | 5th pct -$699, median +$10,405, chance of a loss 6.4% |

Caveat: the bar counter only advances while the market is open, so 58 trades (14%) entered late in the day or on Friday
ran over the 17:00 ET daily halt or the weekend (longest 55.8 h). Those 58 trades made +$5,844, more than half the profit.
A true "three hours on the clock" cap needs an extra rule (for example flat by 16:55 ET, or no entries after 14:00 ET).

## Master Trend Finder V3: 12-bar cap plus flat by 16:55 ET

V3 adds `FlatHm`: on the last 15-minute bar whose market exit fills before FlatHm ET (the bar closing 16:45, filled at
the 16:45 open; NT stamps the fill with the bar's 17:00 label) any open position is closed. Run with MaxBars 12, FlatHm 1655.
Trade list: `master_trend_finder_v3_flat1655_trades.csv`.

| Metric | V3 (12 bars + flat 16:55) | V2 (12 bars) | No cap |
|---|---|---|---|
| Net, two years | +$9,126 | +$10,684 | +$10,522 |
| Year 1 / Year 2 | +$1,982 / +$7,144 | +$4,505 / +$6,178 | +$4,274 / +$6,247 |
| Max drawdown | $4,927 (Year 1) | $2,338 | ~$3,197 (TradingView) |
| Win rate / PF | 50.1% / 1.22 | 50.4% / 1.25 | ~40% / 1.21 |
| Hold average / median | 2.7 h / 3.0 h | 4.0 h / 3.0 h | ~7.5 h |
| Monte Carlo drawdown median / 95th | $4,544 / $8,681 | $4,438 / $8,422 | |
| Monte Carlo chance of a two-year loss | 8.8% | 6.4% | |

Per contract (net): -331, +981, -145, +1,477 | +1,875, +2,826, -1,822, +4,265.
68 trades were closed by the 16:55 rule (net +$4,415 at that point). Four trades still crossed a close: holiday
early-close sessions (e.g. 24 Dec), which the fixed 16:55 time does not cover.

Verdict: fails the both-years rule (Year 1 drops from +$4,505 to +$1,982 and drawdown doubles; Year 2 improves).
In V2 the overnight and weekend holds were mostly late-day shorts that carried into gap-downs; the single
4 Apr 2025 weekend short made +$1,789 of the $5,844 those holds earned.

### MaxBars = 12: P&L by entry time (ET, fill time = NT stamp - 15 min)

| Entry window | Trades | Win % | Year 1 | Year 2 | Total |
|---|---|---|---|---|---|
| 09:30-09:59 | 96 | 48% | -546 | +4,647 | +4,101 |
| **10:00-10:29** | 65 | 40% | **-2,405** | **-1,251** | **-3,656** |
| 10:30-10:59 | 52 | 54% | -153 | +2,718 | +2,566 |
| 11:00-11:29 | 42 | 67% | +1,777 | +366 | +2,142 |
| **11:30-11:59** | 16 | 38% | **-718** | **-112** | -830 |
| **12:00-12:29** | 15 | 53% | **-733** | **-630** | -1,363 |
| **12:30-12:59** | 16 | 44% | **-209** | **-256** | -465 |
| 13:00-13:29 | 24 | 62% | +3,954 | +995 | +4,950 |
| **13:30-13:59** | 27 | 59% | **-228** | **-367** | -595 |
| 14:00-14:29 | 33 | 52% | +767 | +333 | +1,100 |
| 14:30-14:59 | 22 | 41% | +2,976 | -469 | +2,507 |
| 15:00 | 7 | 43% | +23 | +204 | +227 |

Windows losing in both years: 10:00-10:29, 11:30-12:59 (lunch), 13:30-13:59; together 139 trades, -$6,909.
Removing them on paper is not a valid estimate (blocking an entry changes later trades through the cooldown and
flat-state rules) and the lunch slots hold only 15-16 trades each; a backtest with entry blackouts is needed.

## Master Trend Finder V4 - entry blackouts (MNQ 15m ETH, MaxBars 12)

V4 = V2 (12-bar time exit) plus an entry-time filter: no new entries whose fill time falls inside the blackout
windows (ET). Open positions are not touched. Net = gross - $1.24/trade. Isolated NT8 Backtest account only.

| Set | Blackout windows (ET) | Y1 net | Y2 net | Total | Trades | Losing quarters |
|---|---|---|---|---|---|---|
| 0 | none (= V2 12-bar) | +4,505 | +6,178 | +10,684 | 415 | 2 |
| 1 | 10:00-10:30, 11:30-13:00 | +8,672 | +8,112 | +16,784 | 331 | 1 |
| **2** | **10:00-10:30, 11:30-13:00, 13:30-14:00** | **+9,185** | **+8,237** | **+17,422** | **313** | **1** |
| 3 | 10:00-10:30 only | +8,573 | +7,563 | +16,137 | 366 | 1 |
| 4 | 11:30-13:00 only | +4,751 | +6,821 | +11,572 | 382 | 1 |
| 5 | 10:00-10:15, 11:30-13:00 | +6,857 | +7,015 | +13,872 | 352 | 1 |
| 6 | 10:00-10:45, 11:30-13:00 | +7,307 | +8,881 | +16,188 | 303 | 1 |
| 7 | 10:00-10:30, 12:00-13:00 | +8,317 | +8,318 | +16,635 | 345 | 2 |

Every set beats set 0 in both years; neighbours of set 1/2 (sets 5, 6, 7) stay in the same range, so the
gain is not a knife-edge. Most of the lift comes from the 10:00-10:30 block (set 3 alone: +5,450 over baseline);
the lunch block alone adds little (set 4) but helps on top of it.

Set 2 standalone (313 trades): net +17,422, max DD $1,742 (Y1 $1,742 / Y2 $1,674), win 52.7%, PF 1.62,
avg win $276 / avg loss -$190, max losing streak 4, median hold 3 h. 71 trades (23%) held past 3.3 h
(overnight / weekend). Per quarter: +1,508 / +5,351 / +796 / +1,529 / +99 / +4,118 / -214 / +4,234.
Monte Carlo (10,000 resamples): DD p50 $2,643, p95 $4,699, p99 $5,887; two-year total p5 +7,207; P(loss) 0.2%.
(V2 12-bar for comparison: DD $2,338, MC p95 $8,422, P(loss) 6.4%.)

Caveat: the windows were chosen from these same two years (in-sample). The improvement is partly fitted;
forward SHADOW results are the real test.

## Master Trend Finder V4 blackouts on MES (same settings, MES 15m ETH, MaxBars 12)

Same 8 presets, same contract windows; net = gross - $1.24/trade. Isolated NT8 Backtest account only.

| Set | Blackout windows (ET) | Y1 net | Y2 net | Total | Trades | Losing quarters |
|---|---|---|---|---|---|---|
| 0 | none | +696 | +2,698 | +3,394 | 418 | 2 |
| 1 | 10:00-10:30, 11:30-13:00 | +1,742 | +1,255 | +2,997 | 321 | 2 |
| 2 | 10:00-10:30, 11:30-13:00, 13:30-14:00 | +1,329 | +1,634 | +2,963 | 300 | 2 |
| 3 | 10:00-10:30 only | +2,229 | +2,244 | +4,474 | 370 | 2 |
| 4 | 11:30-13:00 only | -232 | +1,629 | +1,398 | 378 | 3 |
| 5 | 10:00-10:15, 11:30-13:00 | +544 | +1,327 | +1,871 | 345 | 3 |
| 6 | 10:00-10:45, 11:30-13:00 | +1,147 | +1,588 | +2,734 | 299 | 2 |
| 7 | 10:00-10:30, 12:00-13:00 | +2,144 | +2,034 | +4,178 | 340 | 2 |

No preset beats "none" in both years, so the both-years rule rejects every blackout on MES. Set 2 (the MNQ
choice) helps Y1 but costs Y2 and loses $431 overall. Only the 10:00-10:30 block shows a consistent sign
(it lifts Y1 by about $1.5k; Y2 is roughly flat to -$450, almost all from the strong 12-26 quarter). The lunch
block hurts on MES. The underlying strategy is also much weaker on MES (+$3.4k over two years vs +$10.7k on MNQ).
Conclusion: the blackout edge is MNQ-specific; do not apply it to MES.
