# Futures + Options Hybrids — Overnight, Covered Call, Supertrend

Three strategies that pair a NIFTY future with options, each with variants and
controls. There is no futures data, so the future is a **synthetic future**:
long ATM CE + short ATM PE, same strike and expiry, priced from the 1-minute
option data. It therefore carries the cost of carry, as a real future does.

All runs are 2020-01 to 2026-06 with a fixed 65-share lot. Costs are the full
statutory model plus 0.5 pt slippage on every option fill. CAGR and drawdown
are against a Rs 2.5L reference base.

- Script: [`backtesting/python/futures-options-hybrid/`](../../python/futures-options-hybrid/)
- Results: [`backtesting/results/futures-options-hybrid/`](../../results/futures-options-hybrid/)

Back to the [backtesting index](../../README.md).

## Results

| Strategy | Variant | Trades | Net P/L | CAGR | Max DD | Win % | PF |
|---|---|---:|---:|---:|---:|---:|---:|
| Overnight 15:15 → 09:20 | spot points (not tradable) | 1,593 | Rs 11,16,183 | 27.45% | Rs 2,26,161 | 59.4% | 1.30 |
| | synthetic long future | 1,313 | Rs 87,823 | 4.39% | Rs 2,86,841 | 54.5% | 1.03 |
| | + protective put | 1,310 | −Rs 2,70,834 | −100% | Rs 4,23,446 | 49.6% | 0.90 |
| | future, trend filter (spot > 20-day SMA) | 790 | Rs 2,70,657 | 11.05% | Rs 86,203 | 54.7% | 1.18 |
| | + put, trend filter | 788 | −Rs 54,822 | −3.47% | Rs 1,78,132 | 50.4% | 0.96 |
| Weekly, day after expiry → expiry | synthetic long future | 325 | Rs 3,95,823 | 14.52% | Rs 3,22,851 | 54.5% | 1.15 |
| | covered call (short CE ATM+200) | 325 | Rs 3,78,106 | 14.06% | Rs 2,11,272 | 61.2% | 1.18 |
| | collar (+ long PE ATM−200) | 324 | Rs 919 | 0.05% | Rs 2,44,250 | 54.0% | 1.00 |
| | covered call, trend filter | 196 | Rs 1,80,839 | 8.08% | Rs 2,12,719 | 60.2% | 1.15 |
| Supertrend (10, 3) on 15m spot | synthetic future, long/short | 1,126 | **Rs 7,71,407** | **22.27%** | Rs 3,76,469 | 38.7% | 1.17 |
| | + OTM option hedge (put when long, call when short) | 1,121 | −Rs 68,943 | −4.50% | Rs 5,60,925 | 34.3% | 0.98 |

## What the numbers say

- **Buying options as a hedge loses every time.** The protective put, collar and
  Supertrend hedge all turn a profitable future into a flat or losing one. The
  hedge's premium decay costs more than the losses it saves.
- **The overnight drift is mostly carry, not edge.** Spot made 17,172 points
  overnight, but the tradable synthetic future made 7.6 points a night less on
  the same nights. That is the futures premium decaying. Slippage (Rs 1.7L) and
  costs (Rs 1.5L) take most of what is left. Only the 20-day-SMA filter
  (Rs 2.7L, drawdown Rs 86k) looks worth a second look.
- **The covered call is a long NIFTY position with a smaller drawdown.** Return
  is about the same as the plain future (Rs 3.78L vs Rs 3.96L). Max drawdown
  falls from Rs 3.23L to Rs 2.11L. Both rely on the 2020–21 bull market; both
  lose in 2024–2026.
- **Supertrend on a synthetic future is the strongest result in the repo so
  far.** It used default parameters with no fitting. Longs made Rs 5.44L and
  shorts Rs 2.27L. Six of seven years are positive (2024: −Rs 68k); 2021 alone
  is Rs 3.26L. The catch is the drawdown: Rs 3.76L, more than the Rs 2.5L base.
  It needs about Rs 5L or more per lot to survive, which brings the CAGR down to
  roughly 15%.

## A bug that hid the Supertrend result

The first run showed Supertrend losing Rs 7.9L, because 261 of 1,150 trades were
silently skipped. In 2020–2024 the next weekly contract has no data on the old
expiry day. So every holding that had to roll at 15:15 on expiry day could not
be priced and was dropped. Those were almost all the long trend holds: the
skipped trades held +32,000 spot points.

The fix: when the next weekly has no quote at the 15:15 roll, re-open at the
next session's 09:16 and stay flat that night. That happened 246 times. With
the fix only 24 trades are skipped. The traded set makes 24,766 spot points
against 17,307 synthetic points; carry and the flat expiry nights account for
the gap.

## Rules

- ATM is the spot 5-minute bar at the entry minute, rounded to 50. Each option
  quote is the open of its 1-minute bar at that minute, or else the latest
  earlier close on the same day.
- Overnight: enter at 15:15, exit at 09:20 the next session, using the first
  expiry strictly after the entry day. Expiry-day entries in 2020–24 are skipped
  (no next-week data).
- Covered call: enter at 09:45 on the first session after the previous expiry,
  hold to 15:15 on expiry day.
- Supertrend: Wilder ATR(10), multiplier 3, on 15-minute spot bars. A flip is
  acted on at the bar's close time, not its start. Each flip closes the old
  position and opens the opposite one. Positions roll to the next weekly at
  15:15 on expiry day, at a fresh ATM strike.
- The trend filter compares spot at entry with the mean of the previous 20 daily
  closes (excluding the entry day).
