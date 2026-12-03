# P R Sundar long-dated ratio - put-ratio (prsundar_put_ratio_dte70_bull_slip0.5)

Video: https://www.youtube.com/watch?v=UUeXEgZIykk

- Structure: `put-ratio`, direction `bull`, entry 70 calendar days before the monthly expiry at 10:30, step 1000 pts, ATM rounded to 500 on the parity forward.
- Exit: hold to expiry (15:25); no stop, no adjustments.
- Size: 1 lot long / 2 lots per short leg; lot by expiry (75 in 2025, 65 from 2026).
- Costs: Rs 20/order + exchange/SEBI/STT-by-era/stamp/GST; slippage 0.5 pt per fill.
- Capital: book Rs 1,200,000 (CAGR base); per-cycle return on Rs 400,000 margin (creator's estimate).

## Headline

| Metric | Value |
|---|---:|
| Monthly expiries scanned | 82 |
| Traded cycles | 6 |
| Skipped | 76 |
| Period | 2025-03-20 -> 2025-12-30 |
| Net P/L | Rs 184,196 |
| Costs | Rs 1,888 |
| CAGR on Rs 1,200,000 | 20.08% |
| Max drawdown (daily MTM book) | Rs 97,335 |
| Max concurrent positions | 3 |
| Win rate | 100.0% (6/6) |
| Avg net / cycle | Rs 30,699 (7.67% of margin) |
| Best cycle | 2025-07-31: Rs 91,392 |
| Worst cycle | 2025-10-28: Rs 1,468 |
| Profit-target exits | 0 |
| Legs on a fallback strike | 1 |
| Legs priced by Black-76 (absent from data) | 0 |
| Exit legs priced from an earlier bar | 0 |

## By exit year

| Year | Cycles | Net P/L | Wins |
|---|---:|---:|---:|
| 2025 | 6 | Rs 184,196 | 6 |

## Cycles

| Expiry | Dir | Entry | Fwd | Legs (fill>exit) | Credit pts | Max profit | Exit | Net |
|---|---|---|---:|---|---:|---:|---|---:|
| 2025-05-29 | bull | 2025-03-20 | 23,343 | +1x23500P 550>0 -2x22500P 214>1 -2x21500P 81>1 -2x20500P 34>1 | 110 | 83,278 | 2025-05-29 EXPIRY | 7,724 |
| 2025-06-26 | bull | 2025-04-17 | 23,620 | +1x23500P 536>0 -2x22500P 257>1 -2x21500P 121>1 -2x20500P 64>1 | 349 | 101,154 | 2025-06-26 EXPIRY | 25,598 |
| 2025-07-31 | bull | 2025-05-26 | 25,276 | +1x25500P 775>733 -2x24500P 378>1 -2x23500P 175>1 -2x22500P 82>1 | 495 | 112,110 | 2025-07-31 EXPIRY | 91,392 |
| 2025-10-28 | bull | 2025-08-20 | 25,289 | +1x25500P 576>0 -2x24500P 203>1 -2x23500P 67>1 -2x22600P 31>1 | 26 | 76,988 | 2025-10-28 EXPIRY | 1,468 |
| 2025-11-25 | bull | 2025-09-18 | 25,754 | +1x26000P 560>115 -2x25000P 184>1 -2x24000P 61>1 -2x23000P 32>1 | -5 | 74,621 | 2025-11-25 EXPIRY | 7,686 |
| 2025-12-30 | bull | 2025-10-23 | 26,447 | +1x26500P 513>561 -2x25500P 201>1 -2x24500P 76>1 -2x23500P 39>1 | 118 | 83,867 | 2025-12-30 EXPIRY | 50,328 |

## Skipped

| Reason | Count |
|---|---:|
| contracts not listed 70d before expiry | 61 |
| legs unpriced at entry | 9 |
| no expiry-day bars | 6 |
