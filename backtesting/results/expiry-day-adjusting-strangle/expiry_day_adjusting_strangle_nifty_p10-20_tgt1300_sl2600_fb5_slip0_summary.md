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
- Costs: Rs 20 brokerage + Rs 10 charges per order; slippage `0` pt per fill
- Capital base for CAGR / DD %: Rs 300,000

## Results

- Expiry days: `335`, traded `327`, skipped `8`
- Adjustments: `2812` (avg `8.60`/day); blocked (no tradable strike) `202` minute-checks
- Days entered on the fallback band: `42`
- Days with a roll into the money: `280`

| Metric | Value |
|---|---:|
| Gross P/L | Rs 185,084.05 |
| Costs | Rs 207,960.00 |
| **Net P/L** | **Rs -22,875.95** |
| CAGR on Rs 300,000 | -1.22% |
| Max drawdown | Rs 57,727.95 (19.2% of base) |
| Win rate | 54.4% (178W / 149L) |
| Profit factor | 0.87 |
| Avg day | Rs -69.96 |
| Best day | Rs 1,623.75 |
| Worst day | Rs -4,372.50 |

## Exit reasons

| Reason | Days | Net P/L | Avg / day |
|---|---:|---:|---:|
| TARGET | 73 | Rs 97,404.00 | Rs 1,334.30 |
| STOP | 33 | Rs -94,712.00 | Rs -2,870.06 |
| TIME | 221 | Rs -25,567.95 | Rs -115.69 |

Target and stop are detected on a bar close and filled at the next open, so the booked result can overshoot either level.

## By number of adjustments

| Adjustments | Days | Net P/L | Avg / day | Win % |
|---|---:|---:|---:|---:|
| 1 | 5 | Rs 6,535.50 | Rs 1,307.10 | 100.0% |
| 2 | 6 | Rs 3,840.00 | Rs 640.00 | 83.3% |
| 3 | 16 | Rs 8,586.75 | Rs 536.67 | 81.2% |
| 4 | 18 | Rs 14,992.75 | Rs 832.93 | 88.9% |
| 5+ | 282 | Rs -56,830.95 | Rs -201.53 | 49.3% |

## Yearly

| Year | Days | Net P/L | Win % | Target | Stop | Time |
|---|---:|---:|---:|---:|---:|---:|
| 2020 | 50 | Rs 9,378.75 | 58.0% | 12 | 2 | 36 |
| 2021 | 51 | Rs 20,838.75 | 70.6% | 8 | 0 | 43 |
| 2022 | 52 | Rs 937.50 | 55.8% | 11 | 3 | 38 |
| 2023 | 52 | Rs -15,357.50 | 34.6% | 2 | 1 | 49 |
| 2024 | 52 | Rs -28,157.50 | 50.0% | 7 | 11 | 34 |
| 2025 | 53 | Rs -3,503.25 | 58.5% | 27 | 12 | 14 |
| 2026 | 17 | Rs -7,012.70 | 52.9% | 6 | 4 | 7 |

## Skips

| Reason | Count |
|---|---:|
| `no_expiry_day_bars` | 4 |
| `no_PE_in_band` | 3 |
| `no_CE_in_band` | 1 |

## Files

- Trades: `expiry_day_adjusting_strangle_nifty_p10-20_tgt1300_sl2600_fb5_slip0_trades.csv`
- Legs: `expiry_day_adjusting_strangle_nifty_p10-20_tgt1300_sl2600_fb5_slip0_legs.csv`
