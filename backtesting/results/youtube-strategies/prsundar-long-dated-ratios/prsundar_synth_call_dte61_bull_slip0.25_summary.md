# P R Sundar long-dated ratio - synth-call (prsundar_synth_call_dte61_bull_slip0.25)

Video: https://www.youtube.com/watch?v=UUeXEgZIykk

- Structure: `synth-call`, direction `bull`, entry 61 calendar days before the monthly expiry at 10:30, step 1000 pts, ATM rounded to 500 on the parity forward.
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
| Period | 2024-12-02 -> 2026-05-26 |
| Net P/L | Rs 125,345 |
| Costs | Rs 6,292 |
| CAGR on Rs 1,200,000 | 6.95% |
| Max drawdown (daily MTM book) | Rs 225,185 |
| Max concurrent positions | 3 |
| Win rate | 46.7% (7/15) |
| Avg net / cycle | Rs 8,356 (2.09% of margin) |
| Best cycle | 2026-05-26: Rs 85,357 |
| Worst cycle | 2025-08-28: Rs -35,162 |
| Profit-target exits | 0 |
| Legs on a fallback strike | 4 |
| Legs priced by Black-76 (absent from data) | 0 |
| Exit legs priced from an earlier bar | 0 |

## By exit year

| Year | Cycles | Net P/L | Wins |
|---|---:|---:|---:|
| 2025 | 11 | Rs 115,634 | 6 |
| 2026 | 4 | Rs 9,711 | 1 |

## Cycles

| Expiry | Dir | Entry | Fwd | Legs (fill>exit) | Credit pts | Max profit | Exit | Net |
|---|---|---|---:|---|---:|---:|---|---:|
| 2025-01-30 | bull | 2024-12-02 | 24,498 | +1x23500C 1158>0 -1x23500P 199>253 -2x24500C 495>0 | 31 | 77,351 | 2025-01-30 EXPIRY | -17,002 |
| 2025-02-27 | bull | 2024-12-30 | 24,072 | +1x23000C 1220>0 -1x23000P 169>455 -2x24000C 562>0 | 73 | 80,468 | 2025-02-27 EXPIRY | -29,041 |
| 2025-03-27 | bull | 2025-01-27 | 23,156 | +1x22000C 1372>1592 -1x21900P 208>0 -2x22900C 754>693 | 343 | 93,259 | 2025-03-27 EXPIRY | 40,568 |
| 2025-05-29 | bull | 2025-04-01 | 23,585 | +1x22500C 1231>2335 -1x22500P 161>0 -2x23500C 521>1334 | -28 | 72,908 | 2025-05-29 EXPIRY | -27,797 |
| 2025-06-26 | bull | 2025-04-28 | 24,481 | +1x23500C 1252>2054 -1x23500P 291>0 -2x24500C 568>1051 | 175 | 88,148 | 2025-06-26 EXPIRY | 8,865 |
| 2025-07-31 | bull | 2025-06-02 | 24,822 | +1x24000C 1122>769 -1x24000P 309>0 -2x25000C 526>0 | 237 | 92,809 | 2025-07-31 EXPIRY | 75,034 |
| 2025-08-28 | bull | 2025-06-30 | 25,822 | +1x25000C 1033>0 -1x25000P 228>498 -2x26000C 420>0 | 34 | 77,535 | 2025-08-28 EXPIRY | -35,162 |
| 2025-09-30 | bull | 2025-07-31 | 24,919 | +1x23900C 1170>711 -1x23950P 158>0 -2x25000C 410>0 | -193 | 68,025 | 2025-09-30 EXPIRY | 38,434 |
| 2025-10-28 | bull | 2025-08-28 | 24,847 | +1x24000C 1006>1938 -1x24000P 174>0 -2x25000C 377>935 | -79 | 69,082 | 2025-10-28 EXPIRY | -1,355 |
| 2025-11-25 | bull | 2025-09-25 | 25,345 | +1x24500C 982>1384 -1x24500P 150>0 -2x25500C 345>384 | -141 | 64,402 | 2025-11-25 EXPIRY | 35,167 |
| 2025-12-30 | bull | 2025-10-30 | 26,287 | +1x25500C 966>438 -1x25500P 200>0 -2x26500C 353>0 | -60 | 70,481 | 2025-12-30 EXPIRY | 27,925 |
| 2026-01-27 | bull | 2025-11-27 | 26,601 | +1x25500C 1215>0 -1x25500P 127>323 -2x26500C 509>0 | -70 | 60,456 | 2026-01-27 EXPIRY | -25,898 |
| 2026-02-24 | bull | 2025-12-26 | 26,418 | +1x25500C 1022>0 -1x25500P 125>73 -2x26500C 367>0 | -164 | 54,334 | 2026-02-24 EXPIRY | -15,719 |
| 2026-04-28 | bull | 2026-02-27 | 25,618 | +1x24500C 1250>0 -1x24500P 154>510 -2x25500C 544>0 | -8 | 64,483 | 2026-04-28 EXPIRY | -34,029 |
| 2026-05-26 | bull | 2026-03-27 | 23,267 | +1x22500C 1352>1418 -1x22500P 600>0 -2x23500C 744>416 | 736 | 112,837 | 2026-05-26 EXPIRY | 85,357 |

## Skipped

| Reason | Count |
|---|---:|
| contracts not listed 61d before expiry | 61 |
| no expiry-day bars | 6 |
