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
