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
