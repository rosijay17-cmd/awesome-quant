# ORB C live on LDE05096807890017 (1 MES), approved by Jay 2026-12-24

Jay: "Use this account for automated trading" (LDE05096807890017), "ORB C on 1 MES", "Starting today". Brother holds the password.

- Strategy: OrbMesLiveV5 (new file, 2026-12-24). Signal logic identical to V4/V3/V1 (frozen ORB C settings 2026-12-21).
  Only changes: 1 MES fixed, AllowedAccount = LDE05096807890017, MaxDailyLossUsd 250, MaxDrawdownUsd 1000.
- Check-only compile 2026-12-24 23:31Z: 0 errors (job 2ce1fc30f6864387). Not loaded until F5.
- Chart: MES 03-27, 5-minute, CME US Index Futures ETH. Trades 10:00-11:55 ET only, at most 1 trade a day, stop at the
  OR mid, target 2R, breakeven at 1R, time exit 15:45.
- Account (third-party sources, verify on Lucid): $2,000 end-of-day drawdown, daily loss limit about $1,200.

Steps before it can trade:
1. Jay: F5 in the NinjaScript Editor (market closed, safe).
2. Brother: log NinjaTrader into the Lucid connection (Jay never sees the password).
3. Claude: read-only check of the account (balance, floor, flat, no orders), then DeployStrategy OrbMesLiveV5 on
   LDE05096807890017 and confirm it is in Realtime and prints "ORDERS ENABLED (1 contract)".
4. First possible trade: Mon 2026-12-28 10:00-11:55 ET (Dec 26 is a Saturday).

Rules that still apply: Rule 1 (strategy down = hands off, call Claude), Rule 3 (Claude places no manual trades).
CrossTrade webhook kill switch: turn ON (TradingView webhooks are not used by this strategy; the ES1! test ticket
must never be sent).

## Deployed 2026-12-25 00:11Z (Dec 24 7:11 PM ET), on Jay's "Try it now"
- deployment_id dep_a1c8e3df61d3, NT strategy id 389908943, account mode, MES 03-27 5-min, ETH.
- Pre-checks: LDE05096807890017 cash $50,000, trailingMaxDrawdown $2,000, flat, no orders, no other strategies.
- State check 00:12Z: Realtime, flat, 0 trades, 0 active orders. Earlier attempts were refused by CrossTrade's "Done for today" lockout.
