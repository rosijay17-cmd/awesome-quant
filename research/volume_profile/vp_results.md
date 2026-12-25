# Volume profile as an ORB C filter — results (2026-12-25)

Data: NT MES 5-min ETH dumps, Dec 2024 – Dec 2026, front month, RTH logic. Profile = volume spread evenly over each 5-min bar's range, 70% value area.
ORB C replica (`vp_common.py`, `orb_c_check.py`): 92 trades vs NinjaTrader's 99; 91 dates match, 89/91 same win/loss, gross $3,032 vs NT $2,955. Missing: first 5 trades (no warm-up history) and 2 half-days.
Costs $3.74/trade ($1.24 + 1 tick each side). Y1 = before 2025-12-11.

| Test | Trades kept | Net | Y1 | Y2 | $/trade |
|---|---|---|---|---|---|
| ORB C, no filter | 92 | $2,688 | $758 | $1,931 | $29.2 |
| Skip if yesterday's POC / VAH / VAL is in the path (pre-declared) | 92 | $2,688 | $758 | $1,931 | $29.2 (filter never fires) |
| Skip if a naked POC (last 10 days) is in the path (follow-up) | 76 | $2,254 | $575 | $1,679 | $29.7 |
| ...the 16 trades it skips | 16 | +$434 | +$183 | +$251 | $27.1 |

- The pre-declared filter is empty by construction: ORB C only enters after closing beyond yesterday's high or low, so yesterday's whole profile is already behind the entry.
- The naked-POC filter cuts 16 trades that were profitable too, losing $434. Random levels in the same places do as well or better 59% of the time, so there is no sign the POCs matter.
Verdict: no volume profile filter for ORB C. ORB C stays frozen as is. The other parking-lot setups (POC bounce, return to value) are separate strategies and remain untested.
