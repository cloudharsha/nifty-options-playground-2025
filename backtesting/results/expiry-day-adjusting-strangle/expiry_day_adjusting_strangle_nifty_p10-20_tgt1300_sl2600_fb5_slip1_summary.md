# Expiry-Day Adjusting Strangle — NIFTY

## Rules

- Days: NIFTY expiry days only, expiring contract (0 DTE), `2020-01-01` to `2026-12-31`
- Entry `09:20`: sell the CE and the PE priced in `10-20`, each the strike closest to `15`; chosen on the prior minute's close, filled at the `09:20` open
- Adjust: when the cheaper leg is `<= 50%` of the dearer leg, buy it back and sell the same side `50` pts nearer spot. Checked every minute; repeats while the imbalance persists, into the money if needed
- Target: day net P/L `>= +Rs 1,300`; stop: `<= -Rs 2,600`. Net = booked + open legs at the bar close, after slippage and the charges for every order placed plus the exit orders
- Fallback: if a side has no strike in the band, take the dearest strike priced `5-10` on that side
- Time exit `15:20`
- Every decision uses a bar close and fills at the next minute's open
- Quantity: one NIFTY lot by expiry date (75/50/25/75/65) per leg
- Costs: Rs 20 brokerage + Rs 10 charges per order; slippage `1` pt per fill
- Capital base for CAGR / DD %: Rs 300,000

## Results

- Expiry days: `335`, traded `327`, skipped `8`
- Adjustments: `2780` (avg `8.50`/day); blocked (no tradable strike) `235` minute-checks
- Days entered on the fallback band: `42`
- Days with a roll into the money: `295`

| Metric | Value |
|---|---:|
| Gross P/L | Rs -188,369.15 |
| Costs | Rs 206,040.00 |
| **Net P/L** | **Rs -394,409.15** |
| CAGR on Rs 300,000 | -100.00% |
| Max drawdown | Rs 395,144.90 (131.7% of base) |
| Win rate | 16.5% (54W / 273L) |
| Profit factor | 0.09 |
| Avg day | Rs -1,206.14 |
| Best day | Rs 1,732.50 |
| Worst day | Rs -3,546.75 |

## Exit reasons

| Reason | Days | Net P/L | Avg / day |
|---|---:|---:|---:|
| TARGET | 17 | Rs 23,374.00 | Rs 1,374.94 |
| STOP | 84 | Rs -232,446.40 | Rs -2,767.22 |
| TIME | 226 | Rs -185,336.75 | Rs -820.07 |

Target and stop are detected on a bar close and filled at the next open, so the booked result can overshoot either level.

## By number of adjustments

| Adjustments | Days | Net P/L | Avg / day | Win % |
|---|---:|---:|---:|---:|
| 1 | 1 | Rs 1,323.00 | Rs 1,323.00 | 100.0% |
| 2 | 5 | Rs -10,530.75 | Rs -2,106.15 | 20.0% |
| 3 | 12 | Rs -22,122.40 | Rs -1,843.53 | 25.0% |
| 4 | 15 | Rs -16,359.50 | Rs -1,090.63 | 40.0% |
| 5+ | 294 | Rs -346,719.50 | Rs -1,179.32 | 14.6% |

## Yearly

| Year | Days | Net P/L | Win % | Target | Stop | Time |
|---|---:|---:|---:|---:|---:|---:|
| 2020 | 50 | Rs -54,933.75 | 16.0% | 3 | 7 | 40 |
| 2021 | 51 | Rs -55,891.25 | 13.7% | 0 | 8 | 43 |
| 2022 | 52 | Rs -61,485.00 | 11.5% | 0 | 10 | 42 |
| 2023 | 52 | Rs -65,827.50 | 9.6% | 0 | 6 | 46 |
| 2024 | 52 | Rs -64,096.25 | 17.3% | 4 | 17 | 31 |
| 2025 | 53 | Rs -58,666.50 | 34.0% | 10 | 26 | 17 |
| 2026 | 17 | Rs -33,508.90 | 5.9% | 0 | 10 | 7 |

## Skips

| Reason | Count |
|---|---:|
| `no_expiry_day_bars` | 4 |
| `no_PE_in_band` | 3 |
| `no_CE_in_band` | 1 |

## Files

- Trades: `expiry_day_adjusting_strangle_nifty_p10-20_tgt1300_sl2600_fb5_slip1_trades.csv`
- Legs: `expiry_day_adjusting_strangle_nifty_p10-20_tgt1300_sl2600_fb5_slip1_legs.csv`
