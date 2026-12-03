# Intraday signal options — results

One ATM option sold or bought on an intraday spot signal, every trading day it
fires, NIFTY 2020–Jun 2026 + SENSEX Oct 2024–Jun 2026, nearest weekly expiry,
exit 15:20, 1 lot (65 / 20 qty), Rs 25/order + 0.5 pt slippage, Rs 2.5L base.

Filename = `<signal>_<entry>_<with|against>_<sell|buy>_sl<stop%>[_tgt<target%>]`:

| Token | Meaning |
|---|---|
| `three_candle_b50` / `_b0` | first three 5m candles same colour, body ≥ 50% / any body |
| `first_candle_b50` | 09:15 candle, body ≥ 50% of range |
| `move_from_open_th0.2` | spot at entry vs 09:15 open, ≥ 0.2% |
| `with` / `against` | with: UP → sell PE / buy CE. against: UP → sell CE / buy PE (midday reversal) |
| `sl50` | stop at 50% adverse (sell: buy back at 1.5x; buy: out at 0.5x) |
| `tgt40` | target at 40% favourable (sell: 0.6x; buy: 1.4x) |

Each `_summary.md` has NIFTY / SENSEX / Combined headline rows, years, DTE split,
opposite-side and every-day controls, peak profit, stop timing and a slippage
sweep. `_trades.csv` has one row per signal day (`status` `TRADED`; `net` is the
chosen side, `opposite_net` the other side on the same day).

Headline (Combined): **12:00, sell with the morning move** — `sl50` Rs 3,03,176
(DD Rs 78,826), `sl20` Rs 2,91,571 (DD Rs 50,048), `sl10` Rs 2,11,848 (DD Rs 32,821,
breaks even at ~2 pt slippage). Everything else is weak or negative; every
`buy` run loses. Full write-up:
[`docs/results/intraday-signal-options.md`](../../docs/results/intraday-signal-options.md).

Produced by [`../../python/intraday-signal-options/`](../../python/intraday-signal-options/).
