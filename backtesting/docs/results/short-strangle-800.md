# Short Strangle 800 — Intraday, 2× Per-Leg Stop

Every weekday at 09:45, sell the NIFTY CE 800 points above ATM and the PE 800
points below, nearest weekly expiry (expiry day included). Each leg has its own
stop at 2× its entry premium; whatever survives is bought back at 15:15.

**It loses in every year and at every slippage setting, including zero.** The
premium 800 points out averages Rs 3.62 (CE) and Rs 6.93 (PE). On one lot that
is not enough to pay four orders of brokerage and taxes, before slippage.

- Scripts: [`backtesting/python/short-strangle-800/`](../../python/short-strangle-800/)
- Results: [`backtesting/results/short-strangle-800/`](../../results/short-strangle-800/)

Back to the [backtesting index](../../README.md).

## Results, 2020-01-01 to 2026-06-16, 1 lot, Rs 3L base

1,523 traded days, 75 skipped (strike file missing, or no bar on either leg by 09:45).

| Slippage / fill | Gross | Costs | Net P/L | CAGR | Max DD | Win % | PF | Summary |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 0 pt | Rs 80,595 | Rs 1,45,359 | −Rs 64,764 | −3.70% | Rs 64,764 | 28.5% | 0.59 | [Summary](../../results/short-strangle-800/short_strangle_800_intraday_2020_2026_slip0_summary.md) |
| 0.25 pt | −Rs 8,897 | Rs 1,45,330 | −Rs 1,54,228 | −10.58% | Rs 1,54,228 | 15.5% | 0.32 | [Summary](../../results/short-strangle-800/short_strangle_800_intraday_2020_2026_slip025_summary.md) |
| 0.5 pt (default) | −Rs 96,007 | Rs 1,45,304 | −Rs 2,41,311 | −22.33% | Rs 2,41,311 | 10.3% | 0.20 | [Summary](../../results/short-strangle-800/short_strangle_800_intraday_2020_2026_summary.md) |

## Why it fails

- **A fixed 800-point offset is a moving target.** At NIFTY 9,000 (2020) it is
  ~9% out; at 26,000 it is ~3%. Average entry premiums run from Rs 1.40/2.28
  (2023) to Rs 14.48/24.15 (2026). In most years the trade sells close to nothing.
- **Costs are fixed per order and premiums are tiny.** Four orders a day cost
  ~Rs 95 against an average zero-slippage gross of ~Rs 53 a day.
- **Slippage is a large share of the premium.** Half a point per fill on a
  Rs 3–7 option is 7–15% of the credit each way.
- **Expiry day (DTE 0) sells ~Rs 0.70 per leg.** The CE stop (2× entry, about
  Rs 1.40) is touched on 15% of those days. Win rate at zero slippage is 21%.
- Tail days: 2020-03-16 (−Rs 8,201), 2026-03-11, and 2025-04-08 (both stops hit).

## Rules and assumptions

- ATM is the spot 5-minute bar open at 09:45, rounded to 50. Entry is the open of
  the option's 09:45 1-minute bar. If that bar is missing, entry uses the latest
  earlier same-day close: 179 of 3,046 legs.
- The stops are resting orders. If a bar opens at or beyond the stop, the fill is
  at that open; if the bar's high touches the stop, the fill is at the stop.
  The 15:15 bar is not scanned for stops.
- Lot size follows the expiry date of the contract. Costs are the full statutory
  model: Rs 20 per order, exchange, SEBI, STT by era, stamp and GST.
