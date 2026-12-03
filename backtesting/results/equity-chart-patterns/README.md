# equity-chart-patterns results

Produced by [`../../python/equity-chart-patterns/`](../../python/equity-chart-patterns/).
Indexed in [equity-chart-patterns.md](../../docs/results/equity-chart-patterns.md).

`flag_pole_<tf>[_optimistic]_{summary.md,grid.csv,trades.csv}`. The trades files
hold every target rule for pole 3% / retracement 0.5. The two 1h trades files
(6.6 MB each) are not tracked in git; re-run the script to regenerate them.

`short_term_breakout_{summary.md,grid.csv,trades.csv}`. The trades file holds
every exit rule for trend `near10` / signals `first`.

`chartink_screeners_{summary.md,grid.csv}` hold 504 cells (28 screeners × 3 trends ×
2 stops × 3 exits). `chartink_screeners_trades.csv` (near10, R3, ~14 MB) is not
tracked in git; re-run the script to regenerate it.

`morning_star_futures_{summary.md,trades.csv}`: 8 configs (trend × stop × exit).
In the trades file, `in_capped_book` marks the trades the Rs 10L / 3-open book took.

`atm_put_iv_calibration{.csv,_summary.md}`: NIFTY ATM put IV vs RV20 by days to expiry.
`morning_star_futures_hedged_{summary.md,trades.csv}`: hedge × 1/3/all-open books;
the trades file holds near10 trades for every hedge.

`morning_star_futures_risk_{summary.md,grid.csv}`: the 128-combination stop/exit/market grid.

`patterns_timeframes_{summary.md,grid.csv,trades.csv}`: morning star, bullish harami and Ichimoku cross on 1h / 4h / 1d bars (Dec 2023 – Nov 2026); the trades file holds the atr1 R4 and R4be cells.

`index_pattern_options_{summary.md,grid.csv,trades.csv}`: the same three patterns on NIFTY / SENSEX spot (1h / 4h / 1d), traded as long call, short put, short put at the stop, or bull put spread on the nearest weekly expiry.
