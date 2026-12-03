# P R Sundar long-dated ratio - put-ratio (prsundar_put_ratio_dte70_bull_slip0.25)

Video: https://www.youtube.com/watch?v=UUeXEgZIykk

- Structure: `put-ratio`, direction `bull`, entry 70 calendar days before the monthly expiry at 10:30, step 1000 pts, ATM rounded to 500 on the parity forward.
- Exit: hold to expiry (15:25); no stop, no adjustments.
- Size: 1 lot long / 2 lots per short leg; lot by expiry (75 in 2025, 65 from 2026).
- Costs: Rs 20/order + exchange/SEBI/STT-by-era/stamp/GST; slippage 0.25 pt per fill.
- Capital: book Rs 1,200,000 (CAGR base); per-cycle return on Rs 400,000 margin (creator's estimate).

## Headline

| Metric | Value |
|---|---:|
| Monthly expiries scanned | 82 |
| Traded cycles | 6 |
| Skipped | 76 |
| Period | 2025-03-20 -> 2025-12-30 |
| Net P/L | Rs 185,714 |
| Costs | Rs 1,889 |
| CAGR on Rs 1,200,000 | 20.25% |
| Max drawdown (daily MTM book) | Rs 97,335 |
| Max concurrent positions | 3 |
| Win rate | 100.0% (6/6) |
| Avg net / cycle | Rs 30,952 (7.74% of margin) |
| Best cycle | 2025-07-31: Rs 91,654 |
| Worst cycle | 2025-10-28: Rs 1,712 |
| Profit-target exits | 0 |
| Legs on a fallback strike | 1 |
| Legs priced by Black-76 (absent from data) | 0 |
| Exit legs priced from an earlier bar | 0 |

## By exit year

| Year | Cycles | Net P/L | Wins |
|---|---:|---:|---:|
| 2025 | 6 | Rs 185,714 | 6 |

## Cycles

| Expiry | Dir | Entry | Fwd | Legs (fill>exit) | Credit pts | Max profit | Exit | Net |
|---|---|---|---:|---|---:|---:|---|---:|
| 2025-05-29 | bull | 2025-03-20 | 23,343 | +1x23500P 549>0 -2x22500P 215>0 -2x21500P 82>0 -2x20500P 34>0 | 112 | 83,410 | 2025-05-29 EXPIRY | 7,967 |
| 2025-06-26 | bull | 2025-04-17 | 23,620 | +1x23500P 536>0 -2x22500P 257>0 -2x21500P 122>0 -2x20500P 64>0 | 350 | 101,285 | 2025-06-26 EXPIRY | 25,842 |
| 2025-07-31 | bull | 2025-05-26 | 25,276 | +1x25500P 774>733 -2x24500P 378>0 -2x23500P 175>0 -2x22500P 82>0 | 497 | 112,241 | 2025-07-31 EXPIRY | 91,654 |
| 2025-10-28 | bull | 2025-08-20 | 25,289 | +1x25500P 576>0 -2x24500P 203>0 -2x23500P 68>0 -2x22600P 31>0 | 28 | 77,119 | 2025-10-28 EXPIRY | 1,712 |
| 2025-11-25 | bull | 2025-09-18 | 25,754 | +1x26000P 559>115 -2x25000P 185>0 -2x24000P 61>0 -2x23000P 32>0 | -3 | 74,752 | 2025-11-25 EXPIRY | 7,949 |
| 2025-12-30 | bull | 2025-10-23 | 26,447 | +1x26500P 513>561 -2x25500P 202>0 -2x24500P 76>0 -2x23500P 39>0 | 120 | 83,998 | 2025-12-30 EXPIRY | 50,590 |

## Skipped

| Reason | Count |
|---|---:|
| contracts not listed 70d before expiry | 61 |
| legs unpriced at entry | 9 |
| no expiry-day bars | 6 |
