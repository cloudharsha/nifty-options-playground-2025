# P R Sundar long-dated ratio - synth-call (prsundar_synth_call_dte61_trend_slip0.5)

Video: https://www.youtube.com/watch?v=UUeXEgZIykk

- Structure: `synth-call`, direction `trend`, entry 61 calendar days before the monthly expiry at 10:30, step 1000 pts, ATM rounded to 500 on the parity forward.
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
| Net P/L | Rs 200,439 |
| Costs | Rs 6,648 |
| CAGR on Rs 1,200,000 | 11.01% |
| Max drawdown (daily MTM book) | Rs 147,322 |
| Max concurrent positions | 3 |
| Win rate | 53.3% (8/15) |
| Avg net / cycle | Rs 13,363 (3.34% of margin) |
| Best cycle | 2026-05-26: Rs 85,451 |
| Worst cycle | 2025-08-28: Rs -35,293 |
| Profit-target exits | 0 |
| Legs on a fallback strike | 6 |
| Legs priced by Black-76 (absent from data) | 0 |
| Exit legs priced from an earlier bar | 1 |

## By exit year

| Year | Cycles | Net P/L | Wins |
|---|---:|---:|---:|
| 2025 | 11 | Rs 104,256 | 6 |
| 2026 | 4 | Rs 96,183 | 2 |

## Cycles

| Expiry | Dir | Entry | Fwd | Legs (fill>exit) | Credit pts | Max profit | Exit | Net |
|---|---|---|---:|---|---:|---:|---|---:|
| 2025-01-30 | bear | 2024-12-02 | 24,498 | +1x25500P 1106>2255 -1x25500C 121>1 -2x24500P 498>1256 | 10 | 75,716 | 2025-01-30 EXPIRY | -19,194 |
| 2025-02-27 | bear | 2024-12-30 | 24,072 | +1x25000P 1070>2457 -1x25000C 167>1 -2x24000P 472>1457 | 40 | 77,966 | 2025-02-27 EXPIRY | -31,962 |
| 2025-03-27 | bear | 2025-01-27 | 23,156 | +1x23900P 1012>307 -1x23900C 295>1 -2x22950P 504>1 | 292 | 93,158 | 2025-03-27 EXPIRY | 44,492 |
| 2025-05-29 | bull | 2025-04-01 | 23,585 | +1x22500C 1231>2334 -1x22500P 161>1 -2x23500C 521>1334 | -29 | 72,832 | 2025-05-29 EXPIRY | -27,947 |
| 2025-06-26 | bull | 2025-04-28 | 24,481 | +1x23500C 1252>2054 -1x23500P 291>1 -2x24500C 568>1052 | 174 | 88,072 | 2025-06-26 EXPIRY | 8,715 |
| 2025-07-31 | bull | 2025-06-02 | 24,822 | +1x24000C 1122>769 -1x24000P 308>1 -2x25000C 525>1 | 236 | 92,734 | 2025-07-31 EXPIRY | 74,884 |
| 2025-08-28 | bull | 2025-06-30 | 25,822 | +1x25000C 1034>0 -1x25000P 228>498 -2x26000C 420>1 | 33 | 77,460 | 2025-08-28 EXPIRY | -35,293 |
| 2025-09-30 | bear | 2025-08-01 | 24,968 | +1x26050P 1283>1416 -1x25950C 111>1 -2x24950P 428>339 | -316 | 58,838 | 2025-09-30 EXPIRY | 31,194 |
| 2025-10-28 | bear | 2025-08-28 | 24,847 | +1x26000P 1250>64 -1x26000C 92>1 -2x25000P 528>1 | -103 | 67,256 | 2025-10-28 EXPIRY | -3,424 |
| 2025-11-25 | bull | 2025-09-25 | 25,345 | +1x24500C 982>1384 -1x24500P 150>1 -2x25500C 345>384 | -142 | 64,328 | 2025-11-25 EXPIRY | 35,017 |
| 2025-12-30 | bull | 2025-10-30 | 26,287 | +1x25500C 966>437 -1x25500P 200>1 -2x26500C 353>1 | -61 | 70,406 | 2025-12-30 EXPIRY | 27,775 |
| 2026-01-27 | bull | 2025-11-27 | 26,601 | +1x25500C 1215>0 -1x25500P 126>324 -2x26500C 509>1 | -71 | 60,392 | 2026-01-27 EXPIRY | -26,012 |
| 2026-02-24 | bull | 2025-12-26 | 26,418 | +1x25500C 1022>0 -1x25500P 124>74 -2x26500C 366>1 | -165 | 54,268 | 2026-02-24 EXPIRY | -15,833 |
| 2026-04-28 | bear | 2026-03-04 | 24,718 | +1x25500P 1046>1514 -1x25500C 268>1 -2x24500P 551>510 | 324 | 86,050 | 2026-04-28 EXPIRY | 52,576 |
| 2026-05-26 | bear | 2026-03-27 | 23,267 | +1x24500P 1520>585 -1x24500C 322>1 -2x23500P 968>1 | 738 | 112,970 | 2026-05-26 EXPIRY | 85,451 |

## Skipped

| Reason | Count |
|---|---:|
| contracts not listed 61d before expiry | 61 |
| no expiry-day bars | 6 |
