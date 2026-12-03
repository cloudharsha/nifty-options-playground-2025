# P R Sundar long-dated ratio - synth-call (prsundar_synth_call_dte61_bull_pt0.5_slip0.5)

Video: https://www.youtube.com/watch?v=UUeXEgZIykk

- Structure: `synth-call`, direction `bull`, entry 61 calendar days before the monthly expiry at 10:30, step 1000 pts, ATM rounded to 500 on the parity forward.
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
| Period | 2024-12-02 -> 2026-05-11 |
| Net P/L | Rs 227,147 |
| Costs | Rs 6,177 |
| CAGR on Rs 1,200,000 | 12.82% |
| Max drawdown (daily MTM book) | Rs 176,145 |
| Max concurrent positions | 3 |
| Win rate | 60.0% (9/15) |
| Avg net / cycle | Rs 15,143 (3.79% of margin) |
| Best cycle | 2026-05-26: Rs 61,937 |
| Worst cycle | 2025-08-28: Rs -35,293 |
| Profit-target exits | 8 |
| Legs on a fallback strike | 4 |
| Legs priced by Black-76 (absent from data) | 0 |
| Exit legs priced from an earlier bar | 0 |

## By exit year

| Year | Cycles | Net P/L | Wins |
|---|---:|---:|---:|
| 2025 | 11 | Rs 185,235 | 7 |
| 2026 | 4 | Rs 41,913 | 2 |

## Cycles

| Expiry | Dir | Entry | Fwd | Legs (fill>exit) | Credit pts | Max profit | Exit | Net |
|---|---|---|---:|---|---:|---:|---|---:|
| 2025-01-30 | bull | 2024-12-02 | 24,498 | +1x23500C 1159>0 -1x23500P 198>254 -2x24500C 495>1 | 30 | 77,276 | 2025-01-30 EXPIRY | -17,134 |
| 2025-02-27 | bull | 2024-12-30 | 24,072 | +1x23000C 1220>0 -1x23000P 169>455 -2x24000C 562>1 | 72 | 80,392 | 2025-02-27 EXPIRY | -29,172 |
| 2025-03-27 | bull | 2025-01-27 | 23,156 | +1x22000C 1373>713 -1x21900P 208>72 -2x22900C 754>150 | 342 | 93,184 | 2025-03-06 TARGET_0.5 | 50,727 |
| 2025-05-29 | bull | 2025-04-01 | 23,585 | +1x22500C 1231>2334 -1x22500P 161>1 -2x23500C 521>1334 | -29 | 72,832 | 2025-05-29 EXPIRY | -27,947 |
| 2025-06-26 | bull | 2025-04-28 | 24,481 | +1x23500C 1252>1252 -1x23500P 291>34 -2x24500C 568>401 | 174 | 88,072 | 2025-06-13 TARGET_0.5 | 43,747 |
| 2025-07-31 | bull | 2025-06-02 | 24,822 | +1x24000C 1122>1232 -1x24000P 308>22 -2x25000C 525>382 | 236 | 92,734 | 2025-07-11 TARGET_0.5 | 50,674 |
| 2025-08-28 | bull | 2025-06-30 | 25,822 | +1x25000C 1034>0 -1x25000P 228>498 -2x26000C 420>1 | 33 | 77,460 | 2025-08-28 EXPIRY | -35,293 |
| 2025-09-30 | bull | 2025-07-31 | 24,919 | +1x23900C 1170>1271 -1x23950P 158>12 -2x25000C 410>285 | -194 | 67,950 | 2025-09-15 TARGET_0.5 | 36,777 |
| 2025-10-28 | bull | 2025-08-28 | 24,847 | +1x24000C 1007>1138 -1x24000P 174>19 -2x25000C 376>283 | -80 | 69,008 | 2025-10-08 TARGET_0.5 | 35,110 |
| 2025-11-25 | bull | 2025-09-25 | 25,345 | +1x24500C 982>1384 -1x24500P 150>1 -2x25500C 345>384 | -142 | 64,328 | 2025-11-25 EXPIRY | 35,017 |
| 2025-12-30 | bull | 2025-10-30 | 26,287 | +1x25500C 966>704 -1x25500P 200>12 -2x26500C 353>29 | -61 | 70,406 | 2025-12-22 TARGET_0.5 | 42,729 |
| 2026-01-27 | bull | 2025-11-27 | 26,601 | +1x25500C 1215>816 -1x25500P 126>31 -2x26500C 509>124 | -71 | 60,392 | 2026-01-06 TARGET_0.5 | 29,951 |
| 2026-02-24 | bull | 2025-12-26 | 26,418 | +1x25500C 1022>0 -1x25500P 124>74 -2x26500C 366>1 | -165 | 54,268 | 2026-02-24 EXPIRY | -15,833 |
| 2026-04-28 | bull | 2026-02-27 | 25,618 | +1x24500C 1250>0 -1x24500P 154>510 -2x25500C 544>1 | -9 | 64,418 | 2026-04-28 EXPIRY | -34,142 |
| 2026-05-26 | bull | 2026-03-27 | 23,267 | +1x22500C 1352>1417 -1x22500P 600>38 -2x23500C 744>576 | 735 | 112,772 | 2026-05-11 TARGET_0.5 | 61,937 |

## Skipped

| Reason | Count |
|---|---:|
| contracts not listed 61d before expiry | 61 |
| no expiry-day bars | 6 |
