# equity-trend-swing

`run_equity_trend_swing.py`: a daily Supertrend trend filter with a 1-hour
Supertrend-flip or Fibonacci-pullback entry, across NSE F&O stocks, one futures
lot per trade, plus random-entry controls. Reads `equity/data/` (yfinance, local).

```bash
python backtesting/python/equity-trend-swing/run_equity_trend_swing.py --help
python backtesting/python/equity-trend-swing/run_equity_trend_swing.py   # ~30 s, writes results/equity-trend-swing/
```

Findings: [docs/results/equity-trend-swing.md](../../docs/results/equity-trend-swing.md).
