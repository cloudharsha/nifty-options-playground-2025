# P R Sundar long-dated ratio - put-ratio (prsundar_put_ratio_dte70_bull_bsleg_pt0.5_slip0.5)

Video: https://www.youtube.com/watch?v=UUeXEgZIykk

- Structure: `put-ratio`, direction `bull`, entry 70 calendar days before the monthly expiry at 10:30, step 1000 pts, ATM rounded to 500 on the parity forward.
- Exit: 0.5 x max expiry profit, checked 15:20; else expiry; no stop, no adjustments.
- Size: 1 lot long / 2 lots per short leg; lot by expiry (75 in 2025, 65 from 2026).
- Costs: Rs 20/order + exchange/SEBI/STT-by-era/stamp/GST; slippage 0.5 pt per fill.
- Capital: book Rs 1,200,000 (CAGR base); per-cycle return on Rs 400,000 margin (creator's estimate).

## Headline

| Metric | Value |
|---|---:|
| Monthly expiries scanned | 82 |
| Traded cycles | 15 |
| Skipped | 67 |
| Period | 2024-11-21 -> 2026-05-08 |
| Net P/L | Rs 455,572 |
| Costs | Rs 5,384 |
| CAGR on Rs 1,200,000 | 24.67% |
| Max drawdown (daily MTM book) | Rs 754,254 |
| Max concurrent positions | 3 |
| Win rate | 86.7% (13/15) |
| Avg net / cycle | Rs 30,371 (7.59% of margin) |
| Best cycle | 2026-05-26: Rs 56,234 |
| Worst cycle | 2025-10-28: Rs -1,427 |
| Profit-target exits | 7 |
| Legs on a fallback strike | 1 |
| Legs priced by Black-76 (absent from data) | 14 |
| Exit legs priced from an earlier bar | 0 |

## By exit year

| Year | Cycles | Net P/L | Wins |
|---|---:|---:|---:|
| 2025 | 11 | Rs 327,553 | 9 |
| 2026 | 4 | Rs 128,019 | 4 |

## Cycles

| Expiry | Dir | Entry | Fwd | Legs (fill>exit) | Credit pts | Max profit | Exit | Net |
|---|---|---|---:|---|---:|---:|---|---:|
| 2025-01-30 | bull | 2024-11-21 | 23,677 | +1x23500P 450>658 -2x22500P 178>44 -2x21500P 58>1 -2x20500P 10>1 | 44 | 78,270 | 2025-01-27 TARGET_0.5 | 45,516 |
| 2025-02-27 | bull | 2024-12-19 | 24,341 | +1x24500P 656>1956 -2x23500P 278>956 -2x22500P 110>1 -2x21500P 27>0 | 172 | 87,929 | 2025-02-27 EXPIRY | 15,472 |
| 2025-03-27 | bull | 2025-01-16 | 23,664 | +1x23500P 525>946 -2x22500P 222>221 -2x21500P 88>28 -2x20500P 20>1 | 133 | 85,008 | 2025-03-11 TARGET_0.5 | 43,005 |
| 2025-05-29 | bull | 2025-03-20 | 23,343 | +1x23500P 550>0 -2x22500P 214>1 -2x21500P 81>1 -2x20500P 34>1 | 110 | 83,278 | 2025-05-29 EXPIRY | 7,724 |
| 2025-06-26 | bull | 2025-04-17 | 23,620 | +1x23500P 536>0 -2x22500P 257>1 -2x21500P 121>1 -2x20500P 64>1 | 349 | 101,154 | 2025-06-26 EXPIRY | 25,598 |
| 2025-07-31 | bull | 2025-05-22 | 24,893 | +1x25000P 691>230 -2x24000P 332>1 -2x23000P 155>1 -2x22000P 62>0 | 408 | 105,572 | 2025-07-31 EXPIRY | 47,259 |
| 2025-08-28 | bull | 2025-06-19 | 25,071 | +1x25000P 538>497 -2x24000P 227>1 -2x23000P 93>1 -2x22000P 24>0 | 151 | 86,293 | 2025-08-28 EXPIRY | 48,003 |
| 2025-09-30 | bull | 2025-07-22 | 25,398 | +1x25500P 534>819 -2x24500P 182>30 -2x23500P 59>3 -2x22500P 15>1 | -22 | 73,374 | 2025-09-26 TARGET_0.5 | 54,453 |
| 2025-10-28 | bull | 2025-08-19 | 25,242 | +1x25000P 387>0 -2x24000P 128>1 -2x23000P 48>1 -2x22000P 12>0 | -13 | 74,055 | 2025-10-28 EXPIRY | -1,427 |
| 2025-11-25 | bull | 2025-09-16 | 25,502 | +1x25500P 444>0 -2x24500P 144>1 -2x23500P 56>1 -2x22500P 22>0 | -1 | 74,913 | 2025-11-25 EXPIRY | -578 |
| 2025-12-30 | bull | 2025-10-23 | 26,447 | +1x26500P 513>584 -2x25500P 201>53 -2x24500P 76>7 -2x23500P 39>5 | 118 | 83,867 | 2025-12-16 TARGET_0.5 | 42,528 |
| 2026-01-27 | bull | 2025-11-18 | 26,313 | +1x26500P 585>740 -2x25500P 217>108 -2x24500P 71>14 -2x23500P 23>3 | 35 | 67,274 | 2026-01-09 TARGET_0.5 | 33,625 |
| 2026-02-24 | bull | 2025-12-16 | 26,315 | +1x26500P 557>972 -2x25500P 189>176 -2x24500P 56>23 -2x23500P 13>3 | -43 | 62,224 | 2026-02-13 TARGET_0.5 | 33,873 |
| 2026-04-28 | bull | 2026-02-17 | 26,035 | +1x26000P 496>2009 -2x25000P 183>1013 -2x24000P 76>10 -2x23100P 45>1 | 112 | 72,303 | 2026-04-28 EXPIRY | 4,287 |
| 2026-05-26 | bull | 2026-03-17 | 23,892 | +1x24000P 807>236 -2x23000P 463>46 -2x22000P 228>6 -2x21000P 83>1 | 741 | 113,168 | 2026-05-08 TARGET_0.5 | 56,234 |

## Skipped

| Reason | Count |
|---|---:|
| contracts not listed 70d before expiry | 61 |
| no expiry-day bars | 6 |
