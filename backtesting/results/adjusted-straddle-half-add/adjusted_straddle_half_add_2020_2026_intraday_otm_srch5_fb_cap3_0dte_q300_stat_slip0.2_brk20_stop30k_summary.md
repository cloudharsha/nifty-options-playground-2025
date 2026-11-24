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
- Total adds: `4001`, total unwinds: `2614`
- Add trigger fired but **no strike existed in the target band**: `44976` times
- Add strike rule: `otm-spot`
- Held from the day after the previous expiry
- Contract: **weekly expiry**
- Total rolls at the leg cap: `675`
- Entry strike search: +/-`5` strikes around ATM with best-balance fallback; entries away from ATM: `350` of `1583`
- Orders executed: `15684`
- Max legs open at once: `4`

| Metric | Value |
|---|---:|
| Gross P/L | Rs 1,808,019.00 |
| Costs | Rs 618,249.65 |
| **Net P/L** | **Rs 1,189,769.35** |
| CAGR | 28.18% |
| Max drawdown | Rs 311,677.13 |
| Win rate | 58.94% (933W / 650L) |
| Profit factor | 1.18 |
| Best cycle | Rs 70,819.90 |
| Worst cycle | Rs -139,164.22 |
| Final equity | Rs 1,489,769.35 |

## Yearly

| Year | Cycles | Net P/L | Win % |
|---|---:|---:|---:|
| 2020 | 251 | Rs 107,428.16 | 59.8% |
| 2021 | 247 | Rs 362,690.17 | 64.4% |
| 2022 | 247 | Rs 319,759.68 | 61.1% |
| 2023 | 242 | Rs -6,575.83 | 54.1% |
| 2024 | 248 | Rs 63,017.72 | 59.7% |
| 2025 | 248 | Rs 440,878.98 | 58.5% |
| 2026 | 100 | Rs -97,429.53 | 49.0% |

## Skips

| Reason | Count |
|---|---:|
| `missing_entry_bar` | 17 |
| `no_spot_at_entry` | 6 |

## Notes

- Options data: `NiftyOptions_2020_2026/Options` (1-minute bars). Spot for ATM: 5-minute index file.
- Leg prices use the last traded bar at or before the check minute; `stale_prices` in the cycle CSV counts how often a carried-forward bar was used (total 2254).
- Candidate strikes for an add must have an exact bar at the check minute, so illiquid strikes are never selected on a stale quote.
- Weekly expiry is taken from the options folder structure (Thursday to Aug 2025, Tuesday from Sep 2025, holiday-shifted).
- Intraday mode rolls to the next weekly on expiry day to avoid same-day-expiry pin behaviour.

## Files

- Cycles: `adjusted_straddle_half_add_2020_2026_intraday_otm_srch5_fb_cap3_0dte_q300_stat_slip0.2_brk20_stop30k_cycles.csv`
- Legs: `adjusted_straddle_half_add_2020_2026_intraday_otm_srch5_fb_cap3_0dte_q300_stat_slip0.2_brk20_stop30k_legs.csv`
- Equity: `adjusted_straddle_half_add_2020_2026_intraday_otm_srch5_fb_cap3_0dte_q300_stat_slip0.2_brk20_stop30k_equity.csv`
- Log: `adjusted_straddle_half_add_2020_2026_intraday_otm_srch5_fb_cap3_0dte_q300_stat_slip0.2_brk20_stop30k.log`
