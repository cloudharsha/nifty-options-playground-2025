# P R Sundar long-dated ratio - synth-call (prsundar_synth_call_dte61_bull_slip0.5)

Video: https://www.youtube.com/watch?v=UUeXEgZIykk

- Structure: `synth-call`, direction `bull`, entry 61 calendar days before the monthly expiry at 10:30, step 1000 pts, ATM rounded to 500 on the parity forward.
- Exit: hold to expiry (15:25); no stop, no adjustments.
- Size: 1 lot long / 2 lots per short leg; lot by expiry (75 in 2025, 65 from 2026).
- Costs: Rs 20/order + exchange/SEBI/STT-by-era/stamp/GST; slippage 0.5 pt per fill.
- Capital: book Rs 1,200,000 (CAGR base); per-cycle return on Rs 400,000 margin (creator's estimate).

## Headline

| Metric | Value |
|---|---:|
| Monthly expiries scanned | 82 |
| Traded cycles | 15 |
| Skipped | 67 |
| Period | 2024-12-02 -> 2026-05-26 |
| Net P/L | Rs 123,281 |
| Costs | Rs 6,291 |
| CAGR on Rs 1,200,000 | 6.84% |
| Max drawdown (daily MTM book) | Rs 225,552 |
| Max concurrent positions | 3 |
| Win rate | 46.7% (7/15) |
| Avg net / cycle | Rs 8,219 (2.05% of margin) |
| Best cycle | 2026-05-26: Rs 85,227 |
| Worst cycle | 2025-08-28: Rs -35,293 |
| Profit-target exits | 0 |
| Legs on a fallback strike | 4 |
| Legs priced by Black-76 (absent from data) | 0 |
| Exit legs priced from an earlier bar | 0 |

## By exit year

| Year | Cycles | Net P/L | Wins |
|---|---:|---:|---:|
| 2025 | 11 | Rs 114,041 | 6 |
| 2026 | 4 | Rs 9,240 | 1 |

## Cycles

| Expiry | Dir | Entry | Fwd | Legs (fill>exit) | Credit pts | Max profit | Exit | Net |
|---|---|---|---:|---|---:|---:|---|---:|
| 2025-01-30 | bull | 2024-12-02 | 24,498 | +1x23500C 1159>0 -1x23500P 198>254 -2x24500C 495>1 | 30 | 77,276 | 2025-01-30 EXPIRY | -17,134 |
| 2025-02-27 | bull | 2024-12-30 | 24,072 | +1x23000C 1220>0 -1x23000P 169>455 -2x24000C 562>1 | 72 | 80,392 | 2025-02-27 EXPIRY | -29,172 |
| 2025-03-27 | bull | 2025-01-27 | 23,156 | +1x22000C 1373>1592 -1x21900P 208>1 -2x22900C 754>694 | 342 | 93,184 | 2025-03-27 EXPIRY | 40,418 |
| 2025-05-29 | bull | 2025-04-01 | 23,585 | +1x22500C 1231>2334 -1x22500P 161>1 -2x23500C 521>1334 | -29 | 72,832 | 2025-05-29 EXPIRY | -27,947 |
| 2025-06-26 | bull | 2025-04-28 | 24,481 | +1x23500C 1252>2054 -1x23500P 291>1 -2x24500C 568>1052 | 174 | 88,072 | 2025-06-26 EXPIRY | 8,715 |
| 2025-07-31 | bull | 2025-06-02 | 24,822 | +1x24000C 1122>769 -1x24000P 308>1 -2x25000C 525>1 | 236 | 92,734 | 2025-07-31 EXPIRY | 74,884 |
| 2025-08-28 | bull | 2025-06-30 | 25,822 | +1x25000C 1034>0 -1x25000P 228>498 -2x26000C 420>1 | 33 | 77,460 | 2025-08-28 EXPIRY | -35,293 |
| 2025-09-30 | bull | 2025-07-31 | 24,919 | +1x23900C 1170>711 -1x23950P 158>1 -2x25000C 410>1 | -194 | 67,950 | 2025-09-30 EXPIRY | 38,284 |
| 2025-10-28 | bull | 2025-08-28 | 24,847 | +1x24000C 1007>1938 -1x24000P 174>1 -2x25000C 376>935 | -80 | 69,008 | 2025-10-28 EXPIRY | -1,505 |
| 2025-11-25 | bull | 2025-09-25 | 25,345 | +1x24500C 982>1384 -1x24500P 150>1 -2x25500C 345>384 | -142 | 64,328 | 2025-11-25 EXPIRY | 35,017 |
| 2025-12-30 | bull | 2025-10-30 | 26,287 | +1x25500C 966>437 -1x25500P 200>1 -2x26500C 353>1 | -61 | 70,406 | 2025-12-30 EXPIRY | 27,775 |
| 2026-01-27 | bull | 2025-11-27 | 26,601 | +1x25500C 1215>0 -1x25500P 126>324 -2x26500C 509>1 | -71 | 60,392 | 2026-01-27 EXPIRY | -26,012 |
| 2026-02-24 | bull | 2025-12-26 | 26,418 | +1x25500C 1022>0 -1x25500P 124>74 -2x26500C 366>1 | -165 | 54,268 | 2026-02-24 EXPIRY | -15,833 |
| 2026-04-28 | bull | 2026-02-27 | 25,618 | +1x24500C 1250>0 -1x24500P 154>510 -2x25500C 544>1 | -9 | 64,418 | 2026-04-28 EXPIRY | -34,142 |
| 2026-05-26 | bull | 2026-03-27 | 23,267 | +1x22500C 1352>1418 -1x22500P 600>1 -2x23500C 744>416 | 735 | 112,772 | 2026-05-26 EXPIRY | 85,227 |

## Skipped

| Reason | Count |
|---|---:|
| contracts not listed 61d before expiry | 61 |
| no expiry-day bars | 6 |
