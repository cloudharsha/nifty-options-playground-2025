# P R Sundar long-dated ratio - synth-call (prsundar_synth_call_dte61_bull_slip0)

Video: https://www.youtube.com/watch?v=UUeXEgZIykk

- Structure: `synth-call`, direction `bull`, entry 61 calendar days before the monthly expiry at 10:30, step 1000 pts, ATM rounded to 500 on the parity forward.
- Exit: hold to expiry (15:25); no stop, no adjustments.
- Size: 1 lot long / 2 lots per short leg; lot by expiry (75 in 2025, 65 from 2026).
- Costs: Rs 20/order + exchange/SEBI/STT-by-era/stamp/GST; slippage 0 pt per fill.
- Capital: book Rs 1,200,000 (CAGR base); per-cycle return on Rs 400,000 margin (creator's estimate).

## Headline

| Metric | Value |
|---|---:|
| Monthly expiries scanned | 82 |
| Traded cycles | 15 |
| Skipped | 67 |
| Period | 2024-12-02 -> 2026-05-26 |
| Net P/L | Rs 127,444 |
| Costs | Rs 6,292 |
| CAGR on Rs 1,200,000 | 7.07% |
| Max drawdown (daily MTM book) | Rs 224,805 |
| Max concurrent positions | 3 |
| Win rate | 46.7% (7/15) |
| Avg net / cycle | Rs 8,496 (2.12% of margin) |
| Best cycle | 2026-05-26: Rs 85,487 |
| Worst cycle | 2025-08-28: Rs -35,023 |
| Profit-target exits | 0 |
| Legs on a fallback strike | 4 |
| Legs priced by Black-76 (absent from data) | 0 |
| Exit legs priced from an earlier bar | 0 |

## By exit year

| Year | Cycles | Net P/L | Wins |
|---|---:|---:|---:|
| 2025 | 11 | Rs 117,242 | 6 |
| 2026 | 4 | Rs 10,202 | 1 |

## Cycles

| Expiry | Dir | Entry | Fwd | Legs (fill>exit) | Credit pts | Max profit | Exit | Net |
|---|---|---|---:|---|---:|---:|---|---:|
| 2025-01-30 | bull | 2024-12-02 | 24,498 | +1x23500C 1158>0 -1x23500P 199>253 -2x24500C 496>0 | 32 | 77,426 | 2025-01-30 EXPIRY | -16,867 |
| 2025-02-27 | bull | 2024-12-30 | 24,072 | +1x23000C 1220>0 -1x23000P 170>455 -2x24000C 562>0 | 74 | 80,542 | 2025-02-27 EXPIRY | -28,906 |
| 2025-03-27 | bull | 2025-01-27 | 23,156 | +1x22000C 1372>1592 -1x21900P 208>0 -2x22900C 754>693 | 344 | 93,334 | 2025-03-27 EXPIRY | 40,718 |
| 2025-05-29 | bull | 2025-04-01 | 23,585 | +1x22500C 1231>2335 -1x22500P 161>0 -2x23500C 521>1334 | -27 | 72,982 | 2025-05-29 EXPIRY | -27,647 |
| 2025-06-26 | bull | 2025-04-28 | 24,481 | +1x23500C 1252>2054 -1x23500P 292>0 -2x24500C 568>1051 | 176 | 88,222 | 2025-06-26 EXPIRY | 9,015 |
| 2025-07-31 | bull | 2025-06-02 | 24,822 | +1x24000C 1122>770 -1x24000P 309>0 -2x25000C 526>0 | 238 | 92,884 | 2025-07-31 EXPIRY | 75,184 |
| 2025-08-28 | bull | 2025-06-30 | 25,822 | +1x25000C 1033>0 -1x25000P 228>498 -2x26000C 420>0 | 35 | 77,610 | 2025-08-28 EXPIRY | -35,023 |
| 2025-09-30 | bull | 2025-07-31 | 24,919 | +1x23900C 1170>712 -1x23950P 158>0 -2x25000C 410>0 | -192 | 68,100 | 2025-09-30 EXPIRY | 38,584 |
| 2025-10-28 | bull | 2025-08-28 | 24,847 | +1x24000C 1006>1938 -1x24000P 174>0 -2x25000C 377>934 | -78 | 69,158 | 2025-10-28 EXPIRY | -1,205 |
| 2025-11-25 | bull | 2025-09-25 | 25,345 | +1x24500C 982>1384 -1x24500P 151>0 -2x25500C 345>384 | -140 | 64,478 | 2025-11-25 EXPIRY | 35,316 |
| 2025-12-30 | bull | 2025-10-30 | 26,287 | +1x25500C 966>438 -1x25500P 200>0 -2x26500C 353>0 | -59 | 70,556 | 2025-12-30 EXPIRY | 28,075 |
| 2026-01-27 | bull | 2025-11-27 | 26,601 | +1x25500C 1214>0 -1x25500P 127>323 -2x26500C 509>0 | -69 | 60,522 | 2026-01-27 EXPIRY | -25,778 |
| 2026-02-24 | bull | 2025-12-26 | 26,418 | +1x25500C 1022>0 -1x25500P 125>73 -2x26500C 367>0 | -163 | 54,398 | 2026-02-24 EXPIRY | -15,599 |
| 2026-04-28 | bull | 2026-02-27 | 25,618 | +1x24500C 1250>0 -1x24500P 154>510 -2x25500C 544>0 | -7 | 64,548 | 2026-04-28 EXPIRY | -33,909 |
| 2026-05-26 | bull | 2026-03-27 | 23,267 | +1x22500C 1351>1418 -1x22500P 600>0 -2x23500C 744>415 | 737 | 112,902 | 2026-05-26 EXPIRY | 85,487 |

## Skipped

| Reason | Count |
|---|---:|
| contracts not listed 61d before expiry | 61 |
| no expiry-day bars | 6 |
