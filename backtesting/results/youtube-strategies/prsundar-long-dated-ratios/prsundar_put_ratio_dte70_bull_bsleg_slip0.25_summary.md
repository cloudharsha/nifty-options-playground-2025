# P R Sundar long-dated ratio - put-ratio (prsundar_put_ratio_dte70_bull_bsleg_slip0.25)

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
| Traded cycles | 15 |
| Skipped | 67 |
| Period | 2024-11-21 -> 2026-05-26 |
| Net P/L | Rs 452,114 |
| Costs | Rs 5,267 |
| CAGR on Rs 1,200,000 | 23.61% |
| Max drawdown (daily MTM book) | Rs 754,140 |
| Max concurrent positions | 3 |
| Win rate | 86.7% (13/15) |
| Avg net / cycle | Rs 30,141 (7.54% of margin) |
| Best cycle | 2025-09-30: Rs 64,679 |
| Worst cycle | 2025-10-28: Rs -1,183 |
| Profit-target exits | 0 |
| Legs on a fallback strike | 1 |
| Legs priced by Black-76 (absent from data) | 14 |
| Exit legs priced from an earlier bar | 0 |

## By exit year

| Year | Cycles | Net P/L | Wins |
|---|---:|---:|---:|
| 2025 | 11 | Rs 290,756 | 9 |
| 2026 | 4 | Rs 161,358 | 4 |

## Cycles

| Expiry | Dir | Entry | Fwd | Legs (fill>exit) | Credit pts | Max profit | Exit | Net |
|---|---|---|---:|---|---:|---:|---|---:|
| 2025-01-30 | bull | 2024-11-21 | 23,677 | +1x23500P 450>253 -2x22500P 179>0 -2x21500P 59>0 -2x20500P 10>0 | 45 | 78,402 | 2025-01-30 EXPIRY | 21,955 |
| 2025-02-27 | bull | 2024-12-19 | 24,341 | +1x24500P 656>1957 -2x23500P 278>956 -2x22500P 110>0 -2x21500P 27>0 | 174 | 88,061 | 2025-02-27 EXPIRY | 15,734 |
| 2025-03-27 | bull | 2025-01-16 | 23,664 | +1x23500P 525>0 -2x22500P 222>0 -2x21500P 88>0 -2x20500P 20>0 | 135 | 85,139 | 2025-03-27 EXPIRY | 9,720 |
| 2025-05-29 | bull | 2025-03-20 | 23,343 | +1x23500P 549>0 -2x22500P 215>0 -2x21500P 82>0 -2x20500P 34>0 | 112 | 83,410 | 2025-05-29 EXPIRY | 7,967 |
| 2025-06-26 | bull | 2025-04-17 | 23,620 | +1x23500P 536>0 -2x22500P 257>0 -2x21500P 122>0 -2x20500P 64>0 | 350 | 101,285 | 2025-06-26 EXPIRY | 25,842 |
| 2025-07-31 | bull | 2025-05-22 | 24,893 | +1x25000P 691>231 -2x24000P 333>0 -2x23000P 156>0 -2x22000P 62>0 | 409 | 105,703 | 2025-07-31 EXPIRY | 47,521 |
| 2025-08-28 | bull | 2025-06-19 | 25,071 | +1x25000P 537>497 -2x24000P 227>0 -2x23000P 94>0 -2x22000P 24>0 | 152 | 86,424 | 2025-08-28 EXPIRY | 48,265 |
| 2025-09-30 | bull | 2025-07-22 | 25,398 | +1x25500P 534>889 -2x24500P 182>0 -2x23500P 59>0 -2x22500P 15>0 | -20 | 73,505 | 2025-09-30 EXPIRY | 64,679 |
| 2025-10-28 | bull | 2025-08-19 | 25,242 | +1x25000P 387>0 -2x24000P 128>0 -2x23000P 48>0 -2x22000P 12>0 | -11 | 74,186 | 2025-10-28 EXPIRY | -1,183 |
| 2025-11-25 | bull | 2025-09-16 | 25,502 | +1x25500P 444>0 -2x24500P 144>0 -2x23500P 56>0 -2x22500P 22>0 | 1 | 75,044 | 2025-11-25 EXPIRY | -334 |
| 2025-12-30 | bull | 2025-10-23 | 26,447 | +1x26500P 513>561 -2x25500P 202>0 -2x24500P 76>0 -2x23500P 39>0 | 120 | 83,998 | 2025-12-30 EXPIRY | 50,590 |
| 2026-01-27 | bull | 2025-11-18 | 26,313 | +1x26500P 585>1327 -2x25500P 217>323 -2x24500P 71>0 -2x23500P 23>0 | 37 | 67,388 | 2026-01-27 EXPIRY | 46,109 |
| 2026-02-24 | bull | 2025-12-16 | 26,315 | +1x26500P 557>1077 -2x25500P 189>73 -2x24500P 56>0 -2x23500P 13>0 | -41 | 62,338 | 2026-02-24 EXPIRY | 57,384 |
| 2026-04-28 | bull | 2026-02-17 | 26,035 | +1x26000P 496>2009 -2x25000P 183>1012 -2x24000P 77>10 -2x23100P 45>0 | 114 | 72,417 | 2026-04-28 EXPIRY | 4,515 |
| 2026-05-26 | bull | 2026-03-17 | 23,892 | +1x24000P 806>85 -2x23000P 463>0 -2x22000P 228>0 -2x21000P 83>0 | 743 | 113,281 | 2026-05-26 EXPIRY | 53,350 |

## Skipped

| Reason | Count |
|---|---:|
| contracts not listed 70d before expiry | 61 |
| no expiry-day bars | 6 |
