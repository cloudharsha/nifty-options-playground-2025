# P R Sundar long-dated ratio - put-ratio (prsundar_put_ratio_dte70_trend_bsleg_slip0.5)

Video: https://www.youtube.com/watch?v=UUeXEgZIykk

- Structure: `put-ratio`, direction `trend`, entry 70 calendar days before the monthly expiry at 10:30, step 1000 pts, ATM rounded to 500 on the parity forward.
- Exit: hold to expiry (15:25); no stop, no adjustments.
- Size: 1 lot long / 2 lots per short leg; lot by expiry (75 in 2025, 65 from 2026).
- Costs: Rs 20/order + exchange/SEBI/STT-by-era/stamp/GST; slippage 0.5 pt per fill.
- Capital: book Rs 1,200,000 (CAGR base); per-cycle return on Rs 400,000 margin (creator's estimate).

## Headline

| Metric | Value |
|---|---:|
| Monthly expiries scanned | 82 |
| Traded cycles | 8 |
| Skipped | 74 |
| Period | 2025-04-17 -> 2026-02-24 |
| Net P/L | Rs 338,064 |
| Costs | Rs 2,684 |
| CAGR on Rs 1,200,000 | 33.59% |
| Max drawdown (daily MTM book) | Rs 44,076 |
| Max concurrent positions | 3 |
| Win rate | 87.5% (7/8) |
| Avg net / cycle | Rs 42,258 (10.56% of margin) |
| Best cycle | 2025-09-30: Rs 64,416 |
| Worst cycle | 2025-11-25: Rs -578 |
| Profit-target exits | 0 |
| Legs on a fallback strike | 0 |
| Legs priced by Black-76 (absent from data) | 6 |
| Exit legs priced from an earlier bar | 0 |

## By exit year

| Year | Cycles | Net P/L | Wins |
|---|---:|---:|---:|
| 2025 | 6 | Rs 235,026 | 5 |
| 2026 | 2 | Rs 103,038 | 2 |

## Cycles

| Expiry | Dir | Entry | Fwd | Legs (fill>exit) | Credit pts | Max profit | Exit | Net |
|---|---|---|---:|---|---:|---:|---|---:|
| 2025-06-26 | bull | 2025-04-17 | 23,620 | +1x23500P 536>0 -2x22500P 257>1 -2x21500P 121>1 -2x20500P 64>1 | 349 | 101,154 | 2025-06-26 EXPIRY | 25,598 |
| 2025-07-31 | bull | 2025-05-22 | 24,893 | +1x25000P 691>230 -2x24000P 332>1 -2x23000P 155>1 -2x22000P 62>0 | 408 | 105,572 | 2025-07-31 EXPIRY | 47,259 |
| 2025-08-28 | bull | 2025-06-19 | 25,071 | +1x25000P 538>497 -2x24000P 227>1 -2x23000P 93>1 -2x22000P 24>0 | 151 | 86,293 | 2025-08-28 EXPIRY | 48,003 |
| 2025-09-30 | bull | 2025-07-22 | 25,398 | +1x25500P 534>888 -2x24500P 182>1 -2x23500P 59>1 -2x22500P 15>0 | -22 | 73,374 | 2025-09-30 EXPIRY | 64,416 |
| 2025-11-25 | bull | 2025-09-16 | 25,502 | +1x25500P 444>0 -2x24500P 144>1 -2x23500P 56>1 -2x22500P 22>0 | -1 | 74,913 | 2025-11-25 EXPIRY | -578 |
| 2025-12-30 | bull | 2025-10-23 | 26,447 | +1x26500P 513>561 -2x25500P 201>1 -2x24500P 76>1 -2x23500P 39>1 | 118 | 83,867 | 2025-12-30 EXPIRY | 50,328 |
| 2026-01-27 | bull | 2025-11-18 | 26,313 | +1x26500P 585>1326 -2x25500P 217>324 -2x24500P 71>1 -2x23500P 23>0 | 35 | 67,274 | 2026-01-27 EXPIRY | 45,882 |
| 2026-02-24 | bull | 2025-12-16 | 26,315 | +1x26500P 557>1077 -2x25500P 189>74 -2x24500P 56>1 -2x23500P 13>0 | -43 | 62,224 | 2026-02-24 EXPIRY | 57,156 |

## Skipped

| Reason | Count |
|---|---:|
| contracts not listed 70d before expiry | 61 |
| trend bearish | 7 |
| no expiry-day bars | 6 |
