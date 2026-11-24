# Adjusted ATM Straddle — Half-Trigger / 25% Add — NIFTY Weekly (INTRADAY)

## Strategy

- Mode: Intraday — enter 09:20, close all legs 15:20 same session.
- Entry: sell 100 qty ATM straddle at `09:20` (ATM = spot rounded to nearest 50)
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

- Period: `2024-10-04` to `2026-04-30` (1.57 years)
- Cycles traded: `76` (skipped `8`)
- Total adds: `508`, total unwinds: `424`
- Add trigger fired but **no strike existed in the target band**: `4199` times
- Add strike rule: `otm-spot`
- Held from the day after the previous expiry
- Contract: **weekly expiry**
- Total rolls at the leg cap: `109`
- Entry strike search: +/-`5` strikes around ATM with best-balance fallback; entries away from ATM: `14` of `76`
- Orders executed: `1842`
- Max legs open at once: `4`

| Metric | Value |
|---|---:|
| Gross P/L | Rs 149,918.00 |
| Costs | Rs 61,619.19 |
| **Net P/L** | **Rs 88,298.81** |
| CAGR | 17.87% |
| Max drawdown | Rs 144,408.85 |
| Win rate | 56.58% (43W / 33L) |
| Profit factor | 1.13 |
| Best cycle | Rs 57,705.52 |
| Worst cycle | Rs -63,936.30 |
| Final equity | Rs 388,298.81 |

## Yearly

| Year | Cycles | Net P/L | Win % |
|---|---:|---:|---:|
| 2024 | 12 | Rs 79,292.17 | 66.7% |
| 2025 | 52 | Rs 29,761.81 | 55.8% |
| 2026 | 12 | Rs -20,755.17 | 50.0% |

## Skips

| Reason | Count |
|---|---:|
| `missing_entry_bar` | 8 |

## Notes

- Options data: `NiftyOptions_2020_2026/Options` (1-minute bars). Spot for ATM: 5-minute index file.
- Leg prices use the last traded bar at or before the check minute; `stale_prices` in the cycle CSV counts how often a carried-forward bar was used (total 3).
- Candidate strikes for an add must have an exact bar at the check minute, so illiquid strikes are never selected on a stale quote.
- Weekly expiry is taken from the options folder structure (Thursday to Aug 2025, Tuesday from Sep 2025, holiday-shifted).
- Intraday mode rolls to the next weekly on expiry day to avoid same-day-expiry pin behaviour.

## Files

- Cycles: `adjusted_straddle_half_add_2020_2026_sensex_intraday_otm_expday_srch5_fb_cap3_0dte_q100_stat_slip0.2_brk20_hedge20pair_cycles.csv`
- Legs: `adjusted_straddle_half_add_2020_2026_sensex_intraday_otm_expday_srch5_fb_cap3_0dte_q100_stat_slip0.2_brk20_hedge20pair_legs.csv`
- Equity: `adjusted_straddle_half_add_2020_2026_sensex_intraday_otm_expday_srch5_fb_cap3_0dte_q100_stat_slip0.2_brk20_hedge20pair_equity.csv`
- Log: `adjusted_straddle_half_add_2020_2026_sensex_intraday_otm_expday_srch5_fb_cap3_0dte_q100_stat_slip0.2_brk20_hedge20pair.log`
