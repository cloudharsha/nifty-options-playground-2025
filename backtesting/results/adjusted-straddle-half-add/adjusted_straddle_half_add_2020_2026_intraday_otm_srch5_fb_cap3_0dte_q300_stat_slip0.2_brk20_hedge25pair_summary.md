# Adjusted ATM Straddle — Half-Trigger / 25% Add — NIFTY Weekly (INTRADAY)

## Strategy

- Mode: Intraday — enter 09:20, close all legs 15:20 same session.
- Entry: sell 300 qty ATM straddle at `09:20` (ATM = spot rounded to nearest 50)
- Balance filter: skip unless `min(CE,PE)/max(CE,PE) >= 80%` (CE/PE within 20%)
- Add trigger: weaker side total `<= 50%` of stronger side total
- Add size: new short on the weaker side targeting `25%` of the stronger side, accepted in band `20%-30%`
- Add strike: strictly further OTM than every existing leg on that side
- Legs capped at `3` per side. At the cap the strategy ROLLS instead of adding: exit the cheapest leg on the weak side and re-sell so the weak side totals `75%` of the strong side (band `65%-85%`)
- Unwind: when the single side falls to `<= 100%` of the stacked side total, buy back the cheapest leg on the stacked side — one leg per parity touch
- Symmetric for upside and downside moves
- **No stop loss.** No target. Pure test.
- Position size: 1 lot; lot size from expiry date (75/50/25/75/65 by era)
- Costs: Rs 20 per order per leg (Rs 20 sell + Rs 20 buy), slippage 0.20 pt/order
- Pricing: 1-minute option `open`; checks every 1 minute(s)
- Reference capital for CAGR/DD: Rs 300,000

## Results

- Period: `2020-01-01` to `2026-06-16` (6.46 years)
- Cycles traded: `1583` (skipped `23`)
- Total adds: `4090`, total unwinds: `2717`
- Add trigger fired but **no strike existed in the target band**: `45832` times
- Add strike rule: `otm-spot`
- Held from the day after the previous expiry
- Contract: **weekly expiry**
- Total rolls at the leg cap: `734`
- Entry strike search: +/-`5` strikes around ATM with best-balance fallback; entries away from ATM: `350` of `1583`
- Orders executed: `22306`
- Max legs open at once: `4`

| Metric | Value |
|---|---:|
| Gross P/L | Rs 929,046.00 |
| Costs | Rs 821,945.78 |
| **Net P/L** | **Rs 107,100.22** |
| CAGR | 4.84% |
| Max drawdown | Rs 328,689.84 |
| Win rate | 49.15% (778W / 805L) |
| Profit factor | 1.02 |
| Best cycle | Rs 64,580.19 |
| Worst cycle | Rs -105,877.24 |
| Final equity | Rs 407,100.22 |

## Yearly

| Year | Cycles | Net P/L | Win % |
|---|---:|---:|---:|
| 2020 | 251 | Rs 115,958.76 | 54.2% |
| 2021 | 247 | Rs -14,409.48 | 50.6% |
| 2022 | 247 | Rs 105,108.06 | 47.4% |
| 2023 | 242 | Rs -108,079.48 | 38.4% |
| 2024 | 248 | Rs 164,144.30 | 54.0% |
| 2025 | 248 | Rs -19,050.01 | 51.6% |
| 2026 | 100 | Rs -136,571.94 | 45.0% |

## Skips

| Reason | Count |
|---|---:|
| `missing_entry_bar` | 17 |
| `no_spot_at_entry` | 6 |

## Notes

- Options data: `NiftyOptions_2020_2026/Options` (1-minute bars). Spot for ATM: 5-minute index file.
- Leg prices use the last traded bar at or before the check minute; `stale_prices` in the cycle CSV counts how often a carried-forward bar was used (total 2879).
- Candidate strikes for an add must have an exact bar at the check minute, so illiquid strikes are never selected on a stale quote.
- Weekly expiry is taken from the options folder structure (Thursday to Aug 2025, Tuesday from Sep 2025, holiday-shifted).
- Intraday mode rolls to the next weekly on expiry day to avoid same-day-expiry pin behaviour.

## Files

- Cycles: `adjusted_straddle_half_add_2020_2026_intraday_otm_srch5_fb_cap3_0dte_q300_stat_slip0.2_brk20_hedge25pair_cycles.csv`
- Legs: `adjusted_straddle_half_add_2020_2026_intraday_otm_srch5_fb_cap3_0dte_q300_stat_slip0.2_brk20_hedge25pair_legs.csv`
- Equity: `adjusted_straddle_half_add_2020_2026_intraday_otm_srch5_fb_cap3_0dte_q300_stat_slip0.2_brk20_hedge25pair_equity.csv`
- Log: `adjusted_straddle_half_add_2020_2026_intraday_otm_srch5_fb_cap3_0dte_q300_stat_slip0.2_brk20_hedge25pair.log`
