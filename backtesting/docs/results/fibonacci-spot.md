# Fibonacci Retracement — NIFTY Spot, Points Only

A limit order at a Fibonacci retracement of a swing, in the swing's direction.
The grid sweeps retracement, stop and target, 72 combinations per timeframe.
Results are **pure NIFTY index points**: no options, no brokerage, no slippage.

**No Fibonacci edge.** The best combinations do make points, but nearly all of
it comes from short trades catching NIFTY's intraday downward drift over
2019–2026. Trading the same direction without any Fibonacci level does as well
or better, and the best result is not significant after choosing it from 72
combinations.

- Script: [`backtesting/python/fibonacci-spot/run_fibonacci_spot_grid.py`](../../python/fibonacci-spot/run_fibonacci_spot_grid.py)
- Results: [`backtesting/results/fibonacci-spot/`](../../results/fibonacci-spot/)

Back to the [backtesting index](../../README.md).

## Setups and grid

- **first_hour**: the swing is the 09:15–10:15 high and low. If the low came
  first, the trade is long; if the high came first, short. Entries 10:15–14:30.
- **prev_day**: the swing is the previous session's high and low. If that day
  closed above its open, the trade is long; below, short. Entries 09:15–14:30.
- **Entry** at the 38.2%, 50% or 61.8% retracement.
- **Stop** at the 78.6% retracement, the swing extreme (100%), or a fixed 30 points.
- **Target** at a retest of the swing (0%), the 127.2% or 161.8% extension, or
  2× the risk.
- One trade per day per combination, exit at 15:15 at the latest. Days with a
  swing under 20 points are skipped.

## Best combination per setup

Every timeframe picks the same winner: 38.2% entry, swing-extreme stop, 2R target.

| Data | Setup | Trades | Points | Avg / trade | Win % | PF | Max DD (pts) |
|---|---|---:|---:|---:|---:|---:|---:|
| 5m, 2019-06 to 2026-06 | prev_day | 1,134 | 5,659 | 4.99 | 37.2% | 1.16 | 1,902 |
| 5m, 2019-06 to 2026-06 | first_hour | 1,363 | 3,292 | 2.41 | 39.3% | 1.09 | 1,868 |
| 15m, 2019-01 to 2026-06 | prev_day | 1,213 | 6,018 | 4.96 | 37.5% | 1.16 | 1,902 |
| 15m, 2019-01 to 2026-06 | first_hour | 1,313 | 3,326 | 2.53 | 39.7% | 1.09 | 1,544 |
| 1m, 2025 only | prev_day | 163 | 1,283 | 7.87 | 41.1% | 1.22 | 1,104 |
| 5m, 2025 only (same days) | prev_day | 164 | 1,421 | 8.66 | 41.5% | 1.24 | 1,104 |

The 1m and 5m runs for 2025 agree to within about 10%. So the coarse-bar
assumptions (touch fills, stop first when a bar hits both) are not what drives
the result.

Across the 5m grid, prev_day is positive in 30 of 36 combinations (25 in both
2019–22 and 2023–26). first_hour is positive in 10 of 36, and only 1 is
positive in both halves. The best prev_day combination by year: −435, +2,179,
+2,191, −1,595, +1,639, −428, +1,421, +686.

## Why it is not a Fibonacci edge

- **The points come from shorts.** In the best prev_day combination, shorts make
  +6,870 points on 659 trades and longs lose 1,211 on 475. first_hour is the
  same: shorts +4,403, longs −1,111.
- **NIFTY drifted down within the session in this period.** Buying the 09:15
  open and selling the 15:15 open every day loses 17,498 points over 1,721 days
  (t = −3.0). The index's rise came overnight. Any rule that leans short picks
  this up.
- **A no-Fibonacci baseline matches it.** Trading the first-hour direction at
  the 10:15 open and holding to 15:15, with no levels and no stop, makes 4,573
  points, more than the best first_hour Fibonacci combination (3,292).
- **Not significant.** The best combination's t-stat is 1.7 on 1,134 trades.
  The best of 72 correlated combinations would often reach that by luck.
- **Thin per trade.** About 5 points per trade before costs. A NIFTY futures
  round trip with realistic slippage costs 1–3 points, so roughly a third to
  half of the average trade.

## Execution rules

- Entry is a resting limit order. It fills when a bar touches the level, at the
  level or at a better open. If the target is touched before the entry fills,
  the setup is cancelled for the day.
- On the entry bar only the stop is checked. If that bar's open has already
  gapped through the stop, the exit is at the fill (0 points), never better.
- Later bars: a gap through the stop or target fills at the open. If one bar
  touches both, the stop is assumed to hit first (counted as ambiguous).
- The swing is built only from fully closed bars. The first-hour window ends
  with the bar that closes by 10:15.
