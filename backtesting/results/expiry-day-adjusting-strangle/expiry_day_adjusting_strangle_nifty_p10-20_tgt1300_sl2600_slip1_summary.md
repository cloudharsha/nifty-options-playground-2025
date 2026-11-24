# Expiry-Day Adjusting Strangle — NIFTY

## Rules

- Days: NIFTY expiry days only, expiring contract (0 DTE), `2020-01-01` to `2026-12-31`
- Entry `09:20`: sell the CE and the PE priced in `10-20`, each the strike closest to `15`; chosen on the prior minute's close, filled at the `09:20` open
- Adjust: when the cheaper leg is `<= 50%` of the dearer leg, buy it back and sell the same side `50` pts nearer spot. Checked every minute; repeats while the imbalance persists, into the money if needed
- Target: day net P/L `>= +Rs 1,300`; stop: `<= -Rs 2,600`. Net = booked + open legs at the bar close, after slippage and the charges for every order placed plus the exit orders
- Time exit `15:20`
- Every decision uses a bar close and fills at the next minute's open
- Quantity: one NIFTY lot by expiry date (75/50/25/75/65) per leg
- Costs: Rs 20 brokerage + Rs 10 charges per order; slippage `1` pt per fill
- Capital base for CAGR / DD %: Rs 300,000

## Results

- Expiry days: `335`, traded `285`, skipped `50`
- Adjustments: `2482` (avg `8.71`/day); blocked (no tradable strike) `0` minute-checks
- Days with a roll into the money: `255`

| Metric | Value |
|---|---:|
| Gross P/L | Rs -166,084.65 |
| Costs | Rs 183,120.00 |
| **Net P/L** | **Rs -349,204.65** |
| CAGR on Rs 300,000 | -100.00% |
| Max drawdown | Rs 350,172.90 (116.7% of base) |
| Win rate | 17.2% (49W / 236L) |
| Profit factor | 0.10 |
| Avg day | Rs -1,225.28 |
| Best day | Rs 1,732.50 |
| Worst day | Rs -3,546.75 |

## Exit reasons

| Reason | Days | Net P/L | Avg / day |
|---|---:|---:|---:|
| TARGET | 16 | Rs 22,051.00 | Rs 1,378.19 |
| STOP | 80 | Rs -221,730.15 | Rs -2,771.63 |
| TIME | 189 | Rs -149,525.50 | Rs -791.14 |

Target and stop are detected on a bar close and filled at the next open, so the booked result can overshoot either level.

## By number of adjustments

| Adjustments | Days | Net P/L | Avg / day | Win % |
|---|---:|---:|---:|---:|
| 2 | 5 | Rs -10,530.75 | Rs -2,106.15 | 20.0% |
| 3 | 11 | Rs -19,179.90 | Rs -1,743.63 | 27.3% |
| 4 | 14 | Rs -15,632.00 | Rs -1,116.57 | 42.9% |
| 5+ | 255 | Rs -303,862.00 | Rs -1,191.62 | 15.3% |

## Yearly

| Year | Days | Net P/L | Win % | Target | Stop | Time |
|---|---:|---:|---:|---:|---:|---:|
| 2020 | 31 | Rs -30,292.50 | 22.6% | 3 | 5 | 23 |
| 2021 | 44 | Rs -53,407.50 | 11.4% | 0 | 8 | 36 |
| 2022 | 47 | Rs -54,457.50 | 12.8% | 0 | 9 | 38 |
| 2023 | 42 | Rs -53,452.50 | 9.5% | 0 | 5 | 37 |
| 2024 | 52 | Rs -64,096.25 | 17.3% | 4 | 17 | 31 |
| 2025 | 52 | Rs -59,989.50 | 32.7% | 9 | 26 | 17 |
| 2026 | 17 | Rs -33,508.90 | 5.9% | 0 | 10 | 7 |

## Skips

| Reason | Count |
|---|---:|
| `no_CE_in_band` | 34 |
| `no_PE_in_band` | 12 |
| `no_expiry_day_bars` | 4 |

## Files

- Trades: `expiry_day_adjusting_strangle_nifty_p10-20_tgt1300_sl2600_slip1_trades.csv`
- Legs: `expiry_day_adjusting_strangle_nifty_p10-20_tgt1300_sl2600_slip1_legs.csv`
