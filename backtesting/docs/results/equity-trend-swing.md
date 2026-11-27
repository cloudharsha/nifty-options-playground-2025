# Equity Trend Swing — Daily Trend + 1h Supertrend / Fibonacci, NSE F&O Stocks

The first study on single stocks rather than an index. It looks for stocks
trending on the daily chart and enters on the 1-hour chart with a close stop and
a large or open target, using either a Supertrend flip or a Fibonacci pullback.
Each trade is one futures lot.

**No edge.** All 44 combinations lose after costs except one that is not
significant: +10.6 bps per trade, t = 0.66, picked from 44. On average they lose
about as much as random entries with the same exits (−12 to −20 bps per trade).
The daily trend filter does not help: buying at random in the daily-trend
direction did worse than a coin flip. The test year moved sideways (the median
stock fell 0.7%, and 49% of stocks rose), so trend-following had no tailwind.
That is one year in one market regime, not a final verdict.

- Script: [`backtesting/python/equity-trend-swing/run_equity_trend_swing.py`](../../python/equity-trend-swing/run_equity_trend_swing.py)
- Results: [`backtesting/results/equity-trend-swing/`](../../results/equity-trend-swing/)
- Data: `equity/` at the repo root (yfinance, local and unversioned; see `equity/README.md`)

Back to the [backtesting index](../../README.md).

## Setup

- **Universe:** 217 NSE F&O stocks (ICICILIFE skipped, only 160 1h bars).
  Today's F&O list applied to the past, so there is some survivorship bias.
- **Period:** 1h entries 27 Nov 2025 – 26 Nov 2026 (about 245 sessions). The
  daily data goes back to Nov 2024 to warm up the trend.
- **Trend filter:** daily Supertrend(10, 3) from the last daily bar before the
  trading day. `dst_adx` also requires daily ADX(14) ≥ 25. `none` has no filter.
- **Supertrend entry:** the 1h Supertrend(10, 3) flips in the trend's direction;
  market entry at the next 1h open; the stop is the Supertrend line (median
  risk 3.1%). `trail` ratchets the stop along the line; `3R` is a fixed target.
- **Fibonacci entry:** a confirmed 1h swing (fractal pivots, 3 bars each side,
  swing ≥ 2 × 1h ATR) in the trend's direction, then a resting limit at the 50%
  or 61.8% retracement, live for 21 bars. The stop is the 78.6% level (median
  risk about 0.6%) or the swing extreme (1.3–2%). The target is the 161.8%
  extension, or `trail` along the 1h Supertrend.
- **Fills:** decisions at a 1h close act from the next bar. Stops and targets
  rest, filling at their price or at the open on a gap. When one bar touches
  both, the stop wins. A Fibonacci fill and a stop in the same bar count as stopped.
- **Costs:** futures statutory: Rs 20/order, exchange 0.00173%, SEBI,
  stamp 0.002% buy, STT 0.02% sell (0.05% from 1 Apr 2026), 18% GST.
  Slippage 2 bps per side, swept at 0 and 5 bps.
- **Sizing:** one lot at the Dec-26 lot size, priced off cash bars (no
  futures basis or roll). The book caps open positions at 10, one per stock,
  breaking ties by liquidity, with margin assumed at 20% of notional.
- **Corporate actions:** VEDL's 30 Apr 2026 demerger and TRENT's 1 Jan 2026
  daily-file adjustment mismatch restart indicators and close open trades.

## Results (2 bps slippage, net of costs)

Selected rows; the full 44-row grid is in the summary and `_grid.csv`.

| Config | Trades | Win % | Avg bps | t | H1 / H2 bps | Long / Short bps | Net, every signal (1 lot) |
|---|---:|---:|---:|---:|---:|---:|---:|
| ST, no filter, long+short, trail | 11,579 | 34.7 | −14.0 | −4.1 | −38.0 / 10.0 | −10.6 / −17.4 | −Rs 1,12,50,308 |
| ST, daily trend, long+short, trail | 5,016 | 35.3 | −19.9 | −4.0 | −45.9 / 5.8 | −15.4 / −24.2 | −Rs 68,21,904 |
| ST, daily trend, long only, trail | 2,462 | 34.0 | −15.4 | −2.1 | −24.8 / −6.1 | −15.4 / – | −Rs 35,59,439 |
| ST, trend + ADX, long only, 3R | 621 | 29.5 | −6.0 | −0.2 | 38.7 / −44.6 | −6.0 / – | −Rs 10,77,024 |
| Fib 61.8%, swing stop, trend, long+short, trail | 5,046 | 25.4 | −13.0 | −3.5 | −13.3 / −12.8 | −7.3 / −18.7 | −Rs 42,35,835 |
| Fib 61.8%, 78.6% stop (tight), trend, long only, 161.8% | 2,676 | 12.6 | −10.5 | −2.6 | −7.9 / −13.0 | −10.5 / – | −Rs 20,31,667 |
| **Best:** Fib 50%, swing stop, trend + ADX, long only, 161.8% | 701 | 33.5 | +10.6 | 0.66 | 21.2 / 1.0 | 10.6 / – | Rs 1,86,778 |
| Random entry, coin-flip direction, long+short | ~5,340 | 34.7 | −12.7 | | | −9.9 / −15.4 | |
| Random entry in daily-trend direction, long+short | ~5,330 | 35.0 | −18.3 | | | −18.0 / −18.6 | |

The `Net` column takes every signal with one lot each, using unlimited capital,
so it is a sum and not a portfolio. The 10-position book uses about Rs 15–19 lakh
of peak margin in every configuration. Its closed-trade drawdown runs Rs 4–23
lakh for net results between −Rs 20 lakh and +Rs 11 lakh, which is noise on a
few hundred trades.

## What the numbers say

- **The losses are mostly costs on a gross edge of about zero.** Average R is
  −0.05 to +0.16 across the trailing configurations. A round trip costs about
  10 bps (statutory costs plus 2 × 2 bps slippage). Even with zero slippage,
  only 5 of 44 configurations are positive.
- **The daily trend filter makes no difference.** Random entries in the trend's
  direction (−18 bps) do worse than coin-flip entries (−13 bps), and adding the
  filter to the Supertrend entry takes it from −14 to −20 bps.
- **Shorts are worse than longs in every configuration.** In a year when the
  median stock was flat, short trades kept getting stopped out.
- **The close Fibonacci stop is noise-stopped.** A 78.6% stop (about 0.6% risk)
  wins 12–18% of the time, and the 1.618 target rarely pays for the misses.
  Stops at the swing extreme are less bad but still lose.
- **No configuration holds up in both halves.** The Supertrend rows lose
  heavily in Dec 2025 – May 2026 and recover slightly in Jun – Nov 2026. The
  best row's +10.6 bps is mostly from the first half (21.2 vs 1.0).
- **Profit comes from a few stocks.** In the headline Supertrend config, the
  top five stocks (LAURUSLABS, ADANIENSOL, MANAPPURAM, APOLLOHOSP, GODFRYPHLP)
  made +Rs 12.1 lakh, but the config lost Rs 68.2 lakh overall.

## Caveats

- One year of 1h data (Yahoo's limit is 730 days); the 5m and 15m data covers only 60 days.
- Cash prices stand in for futures: no basis, no monthly roll, and current lot
  sizes on all trades.
- The drawdown counts closed trades only; mark-to-market drawdown is larger.
- Yahoo bars: the 09:15 volume is zero and the closing bars are unreliable
  (neither is used here); the daily file can lag a day.
