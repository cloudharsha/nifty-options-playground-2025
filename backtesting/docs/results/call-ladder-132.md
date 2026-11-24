# Call Ladder 1×3×2 — Weekly, ±Rs 1,000 Exit

Four trading sessions before each weekly expiry, at 09:45: buy 1 lot of the
ATM+200 CE, sell 3 lots of the ATM+400 CE, buy 2 lots of the ATM+600 CE (same
expiry). In a holiday week, where 4 sessions back lands on the previous expiry
day, enter 3 sessions before instead. Exit everything when price-only MTM
reaches +Rs 1,000 or −Rs 1,000, otherwise at 15:15 on expiry day. One trade per
expiry.

**It loses.** Gross P/L is negative over 319 trades, and costs (about Rs 160
per trade over six orders) make the loss more than three times larger.

- Scripts: [`backtesting/python/call-ladder-132/`](../../python/call-ladder-132/)
- Results: [`backtesting/results/call-ladder-132/`](../../results/call-ladder-132/)

Back to the [backtesting index](../../README.md).

## Results, expiries 2020-01 to 2026-06, fixed 65-share lot, 0.25 pt slippage, Rs 1L base

| Run | Trades | Gross | Costs | Net P/L | CAGR | Max DD | Win % | PF | Summary |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Holiday → 3 sessions, next-open gaps (default)** | 319 | −Rs 22,997 | Rs 50,550 | **−Rs 73,547** | −18.81% | Rs 74,258 | 50.8% | 0.62 | [Summary](../../results/call-ladder-132/call_ladder_132_weekly_2020_2026_summary.md) |
| Holiday → 3 sessions, 09:15 open print | 319 | −Rs 26,798 | Rs 50,670 | −Rs 77,468 | −20.82% | Rs 78,179 | 50.8% | 0.67 | [Summary](../../results/call-ladder-132/call_ladder_132_weekly_2020_2026_session_open_summary.md) |
| Holiday weeks skipped, next-open gaps | 257 | −Rs 6,774 | Rs 41,184 | −Rs 47,958 | −9.73% | Rs 49,034 | 51.8% | 0.68 | [Summary](../../results/call-ladder-132/call_ladder_132_weekly_2020_2026_no_fallback_summary.md) |

Holiday-week entries are the weakest part of the run: 81 trades averaging
−Rs 365, against −Rs 185 for the 238 normal-week trades. With the fallback,
only 15 cycles are skipped instead of 77.

The default does not trust the 09:15 opening print. On a session's first bar it
judges MTM on that bar's close and fills at the 09:16 open. The 09:15 open in
this data is often a single off-market trade. On 2021-11-15 the ATM+200 CE
printed 248.90 at the open, closed that bar at 121.35, and opened 09:16 at
124.60. Filling gaps at that print turns the trade into a +Rs 8,929 "win". The
09:15-open row is kept for comparison only.

## What the numbers say

- **Wins are capped and losses are not.** The average win is Rs 754 and the
  average loss is −Rs 1,246. A +Rs 1,000 target nets about Rs 730 after costs
  and slippage. A −Rs 1,000 stop nets about −Rs 1,490, more when the market gaps.
- **Holding to expiry loses every time.** 71 trades reach 15:15 on expiry day
  without hitting either limit, averaging −Rs 912 (0% wins). The structure
  opens for a net debit, about Rs 686 on average, which decays away if NIFTY
  does not rally toward ATM+400.
- **Only 2023 is roughly flat** (+Rs 673). Every other year loses; 2024 is the
  worst at −Rs 17,848.
- **Why the holiday fallback exists:** in 2020–2024 the next weekly contract has
  no data on the previous expiry day, so without it those weeks cannot be
  traded. It is applied in every year, including 2025+ where the data would
  allow entry on the expiry day, so the rule stays consistent.
  `--no-holiday-fallback` restores the skip.

## Rules and assumptions

- ATM is the spot 5-minute bar open at 09:45, rounded to 50. Entry is the open
  of each option's 09:45 1-minute bar. If a bar is missing, entry uses the
  latest earlier same-day close.
- MTM is checked on every 1-minute open (except the entry bar and the 09:15 bar
  by default) and every close. A breach seen on a close fills on the next
  minute's open. Bars with no trade carry the leg's last close forward. Highs
  and lows are not used.
- Costs: one order per leg per side (six per trade). Rs 20 brokerage per order
  plus exchange, SEBI, STT by era, stamp and GST. Slippage is 0.25 pt against
  every fill.
- With the fallback, two cycles overlap once (8 times without it). Each cycle is
  accounted independently.
