# equity-chart-patterns

Classic chart-pattern breakouts on NSE F&O stocks (`equity/data/`, yfinance),
traded as 1 futures lot with full futures costs.

- `run_flag_pole_scan.py`: bull and bear flag-and-pole breakout. The grid covers
  pole size, flag retracement, and the target (1:1 to 1:4 reward-to-risk, or the
  measured move). Each trade is compared with a random-entry control.
  `--timeframe 1h|15m`, `--entry-bar pessimistic|optimistic`.

Results: [`../../results/equity-chart-patterns/`](../../results/equity-chart-patterns/).
Write-up: [equity-chart-patterns.md](../../docs/results/equity-chart-patterns.md).
- `run_uptrend_dip_patterns.py`: monthly all-time-high filter, then a daily RSI
  dip, then a daily flag, cup and handle, or RSI-turn breakout, on full daily
  history (`equity/data_max/`). Adds a "has worked on this stock before" filter
  and a same-condition random control. `--entry-bar pessimistic|optimistic`.
- `run_trend_pattern_strategy.py`: the 27 Nov 2026 Trend Pattern draft as
  written. Stocks, indices and commodities (`IDX_*` / `CMD_*` in
  `equity/data_max/`), near-ATH variants, daily or weekly oversold, a pivot low
  − 1 ATR stop, R or ATR-trailing exits, a repetition filter, and 1% or 2% risk
  sizing on a compounding book.
- `run_short_term_breakout.py`: Chartink's "Short Term Breakouts" scan (5-day
  closing high > 1.05 × the 120-day closing high from 6 sessions ago, volume >
  SMA(5), up close) with the monthly ATH / near-ATH filter. Enters at the next
  open, stops at the breakout-day low, exits at R2–R4 or a swing-low / chandelier
  trail. Uses a same-trend-state random control and 1% or 2% risk books.
- `run_chartink_screeners.py`: 28 public daily long-side Chartink screeners
  (transcribed from chartink.com/screeners), each run with no filter, ath3 or
  near10, a signal-low or low − 1 ATR stop, and R3 / R4 / swing-low trail exits.
  Ranked by net bps per trade against a same-trend-state random control, split
  into two halves (2012–mid-2019, mid-2019–2026).
- `run_morning_star_futures.py`: the morning star traded as 1 lot of stock
  futures. Each lot is held at today's rupee value, with 20% margin, futures
  costs by STT era and monthly rolls. It runs two books: every trade (unlimited
  capital) and Rs 10L with at most 3 open. Drawdown is marked to market daily.
- `calibrate_atm_put_iv.py`: backs out NIFTY ATM put implied vol (2020–2026) and its
  ratio to the prior 20-day realised vol (median 1.15). This is used to price stock
  puts without option data.
- `run_morning_star_futures_hedged.py`: the morning star futures book with 1, 3 or
  all positions open. Hedges are none, an ATM put with or without the stop, or a put
  struck at the stop. Rolls on the real monthly expiry. Puts are priced by
  Black-Scholes at IV = 1.15 × the stock's RV20.
- `run_morning_star_futures_risk.py`: morning star futures with 8 stops × 8 exits
  (targets, breakeven at +1R, chandelier and swing trails) × a NIFTY 200-day
  filter. Each runs in Rs 10L books with 2 or 3 lots, ranked by net ÷ max drawdown
  with a split-half check.
- `run_patterns_timeframes.py`: the three daily winners (morning star, bullish
  harami, Ichimoku cloud cross) on 1h, 4h and 1d bars resampled from Yahoo hourly
  data (`equity/data_1h_2y`, ~3 years). It runs 5 ATR stops × 6 exits × near10/none,
  and each cell gets a random control, split halves, and every-trade / 3-lot /
  1-lot futures books.
- `run_index_pattern_options.py`: morning star, bullish harami and Ichimoku cross
  on NIFTY / SENSEX 1h / 4h / 1d spot bars, traded with real 1-minute index
  options. The grid runs instruments (long ATM call, short ATM put, short put at
  the stop, bull put spread) × spot stops and exits, with random-entry controls
  and a slippage sweep.
