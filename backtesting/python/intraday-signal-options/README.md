# Intraday signal options

One standalone runner, [`run_intraday_signal_options.py`](run_intraday_signal_options.py):
an intraday spot signal picks a side, then **one ATM option is sold or bought**
on every trading day the signal fires (NIFTY 2020–2026, SENSEX Oct 2024–2026),
nearest weekly expiry, exit 15:20.

```bash
# from the repo root
python backtesting/python/intraday-signal-options/run_intraday_signal_options.py --help

# 12:00, sell with the morning move (the best result in the family), 20% stop
python backtesting/python/intraday-signal-options/run_intraday_signal_options.py \
    --signal move-from-open --entry-time 12:00 --follow with --action sell --stop 0.2

# first 5m candle, buy with it, 20% stop / 50% target
python backtesting/python/intraday-signal-options/run_intraday_signal_options.py \
    --signal first-candle --follow with --action buy --stop 0.2 --target 0.5
```

| Flag | Meaning |
|---|---|
| `--signal three-candle` | 09:15/09:20/09:25 same colour, body ≥ `--body-min`, closes stepping one way (Three White Soldiers / Black Crows); entry ≥ 09:30 |
| `--signal first-candle` | 09:15 candle with body ≥ `--body-min` of its range; entry ≥ 09:20 |
| `--signal move-from-open` | close of the 5m bar ending at `--entry-time` vs the 09:15 open, ≥ `--move-threshold` % |
| `--follow with/against` | with: sell the PE / buy the CE when UP. against: the opposite (the midday "reversal" idea) |
| `--stop`, `--target` | fractions of premium. Sell: stop 0.5 = buy back at 1.5x, target 0.4 = at 0.6x. Buy: stop 0.2 = out at 0.8x, target 0.5 = at 1.5x |

Defaults: NIFTY 65 / SENSEX 20 qty, Rs 25/order, 0.5 pt slippage per fill,
Rs 2.5L capital. Output names encode the parameters, e.g.
`move_from_open_th0.2_1200_with_sell_sl20` (threshold, entry, follow, action, stop %, target %).

Each summary also reports the opposite side on the same days (with a t-stat), the
"trade this side every day" controls, peak profit / timing, and a slippage sweep,
so a run answers *does the signal beat a coin flip* on its own.

Results: [`../../results/intraday-signal-options/`](../../results/intraday-signal-options/).
Findings: [`docs/results/intraday-signal-options.md`](../../docs/results/intraday-signal-options.md).
