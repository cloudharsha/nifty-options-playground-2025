# Expiry-Day Short Premium — Straddle vs Strangles (SENSEX 2024-2026)

## Strategy

- **Expiry days only.** One trade per weekly expiry, no other day is traded.
- Entry: `09:20` — sell 1 CE and 1 PE of the contract expiring that day
- Offset 0 = ATM straddle; offset 100/200/300 = strangle, CE that far above the centre strike and PE the same distance below
- Balance filter: CE and PE premiums must be within `20%` (min/max >= 80%)
- Balancing by **centre shift**: move both legs together by 100 points — 0, +100, -100, ... out to ±5 strikes. A strangle keeps its symmetric strike distance.
- Unbalanced days are entered at the best available pair
- Stop loss: **independent per leg**, triggered when a leg reaches `150%` of its entry price (50% loss on that leg). The other leg keeps running.
- Exit: anything still open is closed at `15:20`
- No target, no adjustment, no re-entry
- Quantity: 100 (10 lots x 10), about the same notional as ~300 NIFTY qty
- Brokerage: Rs 25/order → Rs 100 per completed position
- Slippage: 0.50 pt/order
- Period: `2024-10-04` to `2026-06-18`

## Comparison

Margin is modelled — 10% of contract value per naked short lot with the lighter side netted at 30% — not SPAN. Verify before sizing.

| Variant | Traded | Skipped | Win% | Net P/L | CAGR on peak margin | Peak margin | Max DD | PF | Avg/day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| STRADDLE | 76 | 8 | 65.8% | Rs 234,135 | 11.84% | Rs 1,115,400 | Rs 86,185 | 1.41 | Rs 3,081 |
| STRANGLE_100 | 76 | 8 | 65.8% | Rs 227,469 | 11.51% | Rs 1,116,100 | Rs 76,552 | 1.49 | Rs 2,993 |
| STRANGLE_200 | 76 | 8 | 67.1% | Rs 233,525 | 11.80% | Rs 1,116,800 | Rs 67,992 | 1.63 | Rs 3,073 |
| STRANGLE_300 | 76 | 8 | 65.8% | Rs 183,646 | 9.35% | Rs 1,117,500 | Rs 60,110 | 1.58 | Rs 2,416 |
| STRANGLE_400 | 76 | 8 | 67.1% | Rs 159,708 | 8.16% | Rs 1,118,200 | Rs 53,068 | 1.64 | Rs 2,101 |

## Stop-loss behaviour

| Variant | Both legs stopped | One leg stopped | Neither stopped | Centre shifted for balance |
|---|---:|---:|---:|---:|
| STRADDLE | 24 (31.6%) | 43 (56.6%) | 9 (11.8%) | 14 (18.4%) |
| STRANGLE_100 | 25 (32.9%) | 41 (53.9%) | 10 (13.2%) | 15 (19.7%) |
| STRANGLE_200 | 25 (32.9%) | 37 (48.7%) | 14 (18.4%) | 18 (23.7%) |
| STRANGLE_300 | 26 (34.2%) | 35 (46.1%) | 15 (19.7%) | 17 (22.4%) |
| STRANGLE_400 | 24 (31.6%) | 37 (48.7%) | 15 (19.7%) | 18 (23.7%) |

## STRADDLE

- Traded: `76`  Skipped: `8`
- Gross P/L: `Rs 241,735.00`  Costs: `Rs 7,600.00`
- **Net P/L: `Rs 234,135.00`**
- Win rate: `65.79%` (50W / 26L)
- Max drawdown: `Rs 86,185.00`
- Best day: `Rs 80,771.00`  Worst day: `Rs -47,075.00`

| Year | Days | Net P/L | Win % |
|---|---:|---:|---:|
| 2024 | 12 | Rs 141,392 | 66.7% |
| 2025 | 52 | Rs 95,174 | 65.4% |
| 2026 | 12 | Rs -2,431 | 66.7% |

| Skip reason | Count |
|---|---:|
| `no_priceable_pair` | 8 |

## STRANGLE_100

- Traded: `76`  Skipped: `8`
- Gross P/L: `Rs 235,069.00`  Costs: `Rs 7,600.00`
- **Net P/L: `Rs 227,469.00`**
- Win rate: `65.79%` (50W / 26L)
- Max drawdown: `Rs 76,552.50`
- Best day: `Rs 72,630.00`  Worst day: `Rs -42,092.50`

| Year | Days | Net P/L | Win % |
|---|---:|---:|---:|
| 2024 | 12 | Rs 116,140 | 66.7% |
| 2025 | 52 | Rs 110,418 | 63.5% |
| 2026 | 12 | Rs 910 | 75.0% |

| Skip reason | Count |
|---|---:|
| `no_priceable_pair` | 8 |

## STRANGLE_200

- Traded: `76`  Skipped: `8`
- Gross P/L: `Rs 241,125.00`  Costs: `Rs 7,600.00`
- **Net P/L: `Rs 233,525.00`**
- Win rate: `67.11%` (51W / 25L)
- Max drawdown: `Rs 67,992.50`
- Best day: `Rs 63,820.00`  Worst day: `Rs -37,825.00`

| Year | Days | Net P/L | Win % |
|---|---:|---:|---:|
| 2024 | 12 | Rs 100,992 | 66.7% |
| 2025 | 52 | Rs 126,605 | 65.4% |
| 2026 | 12 | Rs 5,928 | 75.0% |

| Skip reason | Count |
|---|---:|
| `no_priceable_pair` | 8 |

## STRANGLE_300

- Traded: `76`  Skipped: `8`
- Gross P/L: `Rs 191,245.50`  Costs: `Rs 7,600.00`
- **Net P/L: `Rs 183,645.50`**
- Win rate: `65.79%` (50W / 26L)
- Max drawdown: `Rs 60,110.00`
- Best day: `Rs 57,940.00`  Worst day: `Rs -33,562.50`

| Year | Days | Net P/L | Win % |
|---|---:|---:|---:|
| 2024 | 12 | Rs 89,780 | 66.7% |
| 2025 | 52 | Rs 110,906 | 65.4% |
| 2026 | 12 | Rs -17,040 | 66.7% |

| Skip reason | Count |
|---|---:|
| `no_priceable_pair` | 8 |

## STRANGLE_400

- Traded: `76`  Skipped: `8`
- Gross P/L: `Rs 167,308.50`  Costs: `Rs 7,600.00`
- **Net P/L: `Rs 159,708.50`**
- Win rate: `67.11%` (51W / 25L)
- Max drawdown: `Rs 53,067.50`
- Best day: `Rs 51,464.00`  Worst day: `Rs -29,702.50`

| Year | Days | Net P/L | Win % |
|---|---:|---:|---:|
| 2024 | 12 | Rs 78,326 | 66.7% |
| 2025 | 52 | Rs 100,840 | 67.3% |
| 2026 | 12 | Rs -19,458 | 66.7% |

| Skip reason | Count |
|---|---:|
| `no_priceable_pair` | 8 |

## Notes

- A leg that gaps through its stop fills at the bar open; a leg that only trades through it fills at the stop price. Neither reads ahead of the trigger.
- Expiry dates come from the options folder structure (SENSEX weekly: Friday to Jan 3 2025, Tuesday Jan 7-Aug 26 2025, Thursday from Sep 4 2025, holiday-shifted). Known data gaps: no Oct 25 2024 folder, none Mar 12-Apr 23 2026, and seven May-Jun 2026 expiries without expiry-day bars - those show up as skips.
- Every offset is evaluated on the same expiry days, so the columns are directly comparable.
