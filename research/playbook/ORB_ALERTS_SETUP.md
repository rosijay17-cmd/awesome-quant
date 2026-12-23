# ORB C alerts: setup and manual flow (Apex performance account)

Apex does not allow automated strategies. The computer gives the signal and Jay presses the button.

## Layer 1: OrbMesSignalV1 indicator (main alert)
- `research/orb_mes/OrbMesSignalV1.cs`, also written to NT8 `bin\Custom\Indicators\` on 2026-12-23. It compiled cleanly in the CrossTrade sandbox.
- It is signal-only and cannot place orders. Its rules are identical to OrbMesLiveV4.
- Alerts (sound, Alerts window, Output) on: ENTRY (side, entry, stop = OR mid, target = 2R, risk $), MOVE STOP TO BREAKEVEN at 1R, STOP / TARGET hit, TIME EXIT at 15:45 ET.
- Draws the opening range, an arrow, an entry/stop/target label and lines.

One-time install, after the close (the build reloads scripts, so don't do it mid-session):
1. NinjaScript Editor: open OrbMesSignalV1 and press F5 (compile).
2. Open an MES 03-27 5-minute chart (ETH trading hours). Right-click, choose Indicators, add **OrbMesSignalV1**, set Contracts = 1, click OK.
3. Optional, to get texts or emails: Tools → Options → General → Share Services, add an Email service (call it e.g. "Email", use an email-to-text address for SMS). Then enter that name in the indicator's "Share service name" field.
4. Leave the chart open while NT8 runs. Alerts fire in real time only.

## Layer 2: email from Claude (backup)
The phone push test did not arrive, so on 2026-12-23 Jay chose email ("Yes. Email."). The test email arrived. The 10:01 ET scheduled check emails Jay's own Gmail (subject "ORB C ALERT: ...") at ORB C entry, at 1R/breakeven, at the exit, when there's no trade by 12:01, and on Rule 2 lines. It can arrive 1–2 minutes after the bar closes.

## Manual flow when the alert fires
1. Feeling check. If you're stressed, angry or desperate, skip it.
2. Enter **1 MES** at market with the ATM bracket: stop at the OR mid, target at 2R. Confirm Apex allows ATM brackets.
3. Hands off. Move the stop to entry only when the breakeven alert says so.
4. Time exit at 15:45 ET. No new entries after the 11:55 bar.
5. Rule 2 still applies: +$350 / −$250 / $750 cap.

Answer key: OrbMesLiveV4 runs the same signal on Sim101 (dep_499411ed298e). The alert and the Sim trade should match.
