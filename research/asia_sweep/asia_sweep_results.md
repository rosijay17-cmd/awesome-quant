# Asia high/low sweep study — MES, Dec 2024 – Dec 2026

Data: NinjaTrader 5-minute all-session MES bars (8 front-month contracts, ~145k bars, 498 usable days).
Script: `asia_sweep_study.py`; per-day rows: `asia_sweep_days.csv`; full breakdown by factor and year: `asia_sweep_breakdown.txt`.
Sessions (ET): Asia 18:00–02:00, London 02:00–08:00, NY window 09:30–11:00. Y1 = Dec 2024–Dec 2025, Y2 = Dec 2025–Dec 2026.

## Definitions
- Only days where 9:30 opens **inside** the Asia range count (246 days). On the other 252 (51%) price was already outside it.
- **Sweep**: a NY-window bar trades past the Asia high or low. The first one of the day is scored.
- **Snap-back**: first 5-min close back inside the Asia range before 11:00.
- **Reversal**: snapped back AND reached the opposite Asia extreme by 16:00. **Failed only**: snapped back, didn't reach the other side.
  **Continuation**: no close back inside before 11:00.

## Headline (220 sweep days)
| | Y1 (101) | Y2 (119) | All (220) |
|---|---|---|---|
| Reversal (fake-out, then the other side) | 33% | 34% | **33%** |
| Failed only (fake-out, then chop) | 46% | 51% | **49%** |
| Continuation (real break) | 22% | 15% | **18%** |

- Neither side swept: 26 of 246 inside-open days (11%). Both sides swept in the window: 41 (17%).
- **Snap-back is fast:** median 1 bar; 53% within the same/first bar, 84% within 3 bars (15 min).
- **After the snap-back:** median travel the other way = 0.7 × Asia range; 61% go ≥ 0.5×, 37% go ≥ 1×.
- Typical sweep: 5.5 pts past the extreme (18% of a median 30-pt Asia range).

## What predicts a reversal — holds in BOTH years, 15+ days per bucket
| Factor | Reversal Y1 / Y2 | vs base 33% / 34% |
|---|---|---|
| **Small Asia range (< 24 pts)** | **47% / 43%** | big edge |
| Large Asia range (≥ 37.75 pts) | 20% / 24% | reversals rare |
| **Sweep in the first 15 min (9:30–9:44)** | **40% / 39%** | edge |
| Sweep 9:45–10:14 | 22% / 25% | reversals rare |
| **Both: small range AND sweep by 9:44** | **58% / 45%** (n 26 / 22; continuation only 8% / 9%) | best combo, still small |
| Thursday / Friday | 38–50% / 38–43% | mild, small samples |

## No usable signal (both years near base, or flips between years)
Asia trend direction, where 9:30 opens inside the range, London having taken a side, daily EMA side, 8:30 spike (proxy),
gap vs prior RTH high/low, high vs low sweeps.

## Hindsight warning
Depth looks powerful (a "flush" > 30% of the Asia range continued 66% / 37%; a "poke" < 10% never continued), but depth is only known
once the move is over. It can't be used as an entry filter without a live rule ("if price is X% past, then…"), which would need its own test.

## Days that open OUTSIDE the Asia range (252 days, 51%) — added 2026-12-24
Full breakdown: `asia_outside_breakdown.txt`. Question: does NY come back inside the Asia range, or keep going?
**Back inside** = a 5-min close back inside the Asia range before 11:00. **Stays out** = no such close (40% never even touched the Asia extreme).

| | Y1 (132) | Y2 (120) | All (252) |
|---|---|---|---|
| Stays out | 45% | 53% | **49%** |
| Back inside | 55% | 47% | **51%** |
| …and reaches the Asia midpoint | 51% | 32% | 42% |
| …and reaches the other Asia extreme | 40% | 22% | 32% |

Above vs below the Asia range behave the same. Rejoins happen early: 63 of 128 by 9:44, 110 of 128 by 10:14.

### What predicts it (known AT 9:30; holds in both years, 15+ days per bucket)
| Factor at 9:30 | Y1 | Y2 |
|---|---|---|
| **Open just past the Asia extreme (< 0.27 × Asia range)** | back inside **74%** | back inside **78%** |
| Open moderately past (0.27–0.78 ×) | back inside 61% | back inside 51% |
| **Open far past (≥ 0.78 × Asia range)** | stays out **71%** | stays out **88%** |
| Open also beyond yesterday's RTH high/low (same side) | stays out 51% | stays out 70% |
| Open still inside yesterday's RTH range | back inside 60% | back inside 64% |

Distance is the strongest factor in the whole study, and it's known at the open: a small overshoot usually gets pulled back in;
a big one usually runs. Asia range size, daily trend, 8:30 spike and day of week add nothing reliable here.
Y2 was a stronger trend year than Y1 (fewer full reversals), so treat the "other extreme" numbers as regime-dependent.

## Not covered yet
- ORB C tie-in (needs the per-trade ORB C list; comes with the OrbMesDomV4 run).
- 8:30 news uses a price-spike proxy, not a real calendar.
