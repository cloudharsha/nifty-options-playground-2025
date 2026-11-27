# Heads & Tails on non-expiry days — NIFTY weekly, 2020–2026

Script: `backtesting/python/heads-tails/run_heads_tails_non_expiry_2020_2026.py`

## Rules

- 09:30: sell one ATM leg (CE or PE) of the nearest NIFTY weekly. Stop = entry × (1 + SL); target = entry × 0.5, or none.
- If the stop fills before 12:00, sell the opposite ATM leg (same strike, same expiry) at 12:00 with the same stop/target. Stop at/after 12:00 = done.
- Exit anything open at 15:20.
- First leg: coin flip (5 seeds, as the original), **trend** (sell PE if the 09:30 spot open ≥ 09:15 open, else CE — sell the side the morning moves away from) or **counter** (the opposite).
- **Plain day** = neither a NIFTY expiry nor (from Oct 2024) a SENSEX expiry. The live plan trades expiry days with a straddle; this tests the days it leaves free.
- Flat costs: Rs 25/order + 0.5 pt/fill at ~300 qty (the original's sizing), base Rs 500,000.
- Full costs: 1 lot (NIFTY lot by expiry era: 75/50/25/75/65), Rs 20/order + exchange + SEBI + option STT by era (0.05/0.0625/0.1/0.15%) + stamp + GST, 0.5 pt/fill, base Rs 250,000.
- Sessions loaded 1574 (2020-01-01 → 2026-06-16); skipped {'missing_spot': 1, 'missing_entry_candle': 17, 'missing_contract': 2}.

## Validation

All days, SL 20% / T 50% / re-entry, seed 42, flat costs: **Rs 675,008** (original `heads_tails_nifty_summary.md` run 1: Rs 6,75,008). Matches.

## Where the original's money came from (all days, flat costs, ~300 qty)

| Cell | Day type | Sessions | Mean of 5 seeds | Seed range | Avg max DD |
|---|---|---:|---:|---|---:|
| SL 20% / T 50% / re-entry | nifty_expiry | 331 | Rs 159,374 | Rs 65,130 … Rs 204,725 | Rs 77,707 |
| SL 20% / T 50% / re-entry | sensex_expiry | 79 | Rs 54,045 | −Rs 61,179 … Rs 168,329 | Rs 136,448 |
| SL 20% / T 50% / re-entry | plain | 1164 | Rs 225,538 | Rs 19,789 … Rs 637,318 | Rs 314,269 |
| SL 20% / T 50% / re-entry | all | 1574 | Rs 438,958 | Rs 155,673 … Rs 722,203 | Rs 325,433 |
| SL 40% / no target / re-entry | nifty_expiry | 331 | Rs 496,939 | Rs 181,879 … Rs 676,262 | Rs 170,111 |
| SL 40% / no target / re-entry | sensex_expiry | 79 | −Rs 108,162 | −Rs 207,576 … −Rs 30,048 | Rs 229,582 |
| SL 40% / no target / re-entry | plain | 1164 | Rs 584,602 | −Rs 107,093 … Rs 1,150,497 | Rs 374,406 |
| SL 40% / no target / re-entry | all | 1574 | Rs 973,379 | Rs 339,375 … Rs 1,552,627 | Rs 481,637 |

## Plain days — full grid

Random = mean of the 5 seeds (DD = mean of the seeds' drawdowns). Full = 1 lot, full costs. bps = net per share / spot × 10⁴, comparable across lot-size eras.

| Cell | Side | Flat ~300 qty net | Flat DD | 1-lot full net | 1-lot DD | Mean bps | t | Win% | 2nd trades | 2nd-trade net (1 lot) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SL 20% / T 50% / re-entry | random | Rs 225,538 | Rs 314,269 | −Rs 54,498 | Rs 97,393 | -0.40 | -0.5 | 45.5% | 598 | Rs 21,107 |
| SL 20% / T 50% / re-entry | trend | Rs 100,541 | Rs 328,716 | −Rs 46,521 | Rs 103,285 | -0.19 | -0.3 | 45.5% | 586 | Rs 595 |
| SL 20% / T 50% / re-entry | counter | Rs 292,005 | Rs 498,586 | −Rs 63,772 | Rs 118,560 | -0.48 | -0.6 | 45.4% | 590 | Rs 33,523 |
| SL 20% / T 50% / no re-entry | random | −Rs 66,661 | Rs 424,419 | −Rs 75,605 | Rs 114,185 | -0.53 | -0.8 | 34.8% | 0 | Rs 0 |
| SL 20% / T 50% / no re-entry | trend | −Rs 52,922 | Rs 517,887 | −Rs 47,116 | Rs 124,143 | -0.16 | -0.2 | 35.8% | 0 | Rs 0 |
| SL 20% / T 50% / no re-entry | counter | −Rs 55,639 | Rs 383,533 | −Rs 97,294 | Rs 128,283 | -0.86 | -1.3 | 34.3% | 0 | Rs 0 |
| SL 20% / no target / re-entry | random | Rs 362,139 | Rs 370,754 | −Rs 28,521 | Rs 100,186 | -0.08 | -0.1 | 44.1% | 599 | Rs 25,658 |
| SL 20% / no target / re-entry | trend | Rs 239,445 | Rs 401,084 | −Rs 22,818 | Rs 99,296 | +0.11 | 0.1 | 43.9% | 587 | Rs 1,829 |
| SL 20% / no target / re-entry | counter | Rs 464,404 | Rs 529,529 | −Rs 23,378 | Rs 116,736 | -0.04 | -0.1 | 44.1% | 592 | Rs 45,575 |
| SL 20% / no target / no re-entry | random | Rs 19,074 | Rs 481,652 | −Rs 54,178 | Rs 111,857 | -0.30 | -0.4 | 33.8% | 0 | Rs 0 |
| SL 20% / no target / no re-entry | trend | Rs 61,875 | Rs 540,386 | −Rs 24,648 | Rs 115,601 | +0.11 | 0.1 | 34.7% | 0 | Rs 0 |
| SL 20% / no target / no re-entry | counter | Rs 18,716 | Rs 413,559 | −Rs 68,954 | Rs 87,817 | -0.59 | -0.8 | 33.2% | 0 | Rs 0 |
| SL 30% / T 50% / re-entry | random | Rs 242,149 | Rs 347,801 | −Rs 31,817 | Rs 106,766 | -0.25 | -0.3 | 47.9% | 427 | Rs 34,108 |
| SL 30% / T 50% / re-entry | trend | Rs 255,353 | Rs 412,478 | −Rs 9,271 | Rs 128,939 | +0.15 | 0.2 | 48.6% | 428 | Rs 23,598 |
| SL 30% / T 50% / re-entry | counter | Rs 239,694 | Rs 443,866 | −Rs 54,715 | Rs 109,787 | -0.70 | -0.8 | 47.2% | 418 | Rs 38,494 |
| SL 30% / T 50% / no re-entry | random | −Rs 14,720 | Rs 393,643 | −Rs 65,925 | Rs 115,578 | -0.47 | -0.6 | 43.4% | 0 | Rs 0 |
| SL 30% / T 50% / no re-entry | trend | Rs 42,808 | Rs 513,611 | −Rs 32,870 | Rs 139,464 | -0.07 | -0.1 | 44.4% | 0 | Rs 0 |
| SL 30% / T 50% / no re-entry | counter | −Rs 29,784 | Rs 412,462 | −Rs 93,209 | Rs 127,209 | -0.96 | -1.2 | 42.6% | 0 | Rs 0 |
| SL 30% / no target / re-entry | random | Rs 365,367 | Rs 359,447 | −Rs 10,154 | Rs 107,735 | +0.04 | 0.0 | 46.9% | 428 | Rs 38,395 |
| SL 30% / no target / re-entry | trend | Rs 359,059 | Rs 417,187 | Rs 2,792 | Rs 133,703 | +0.42 | 0.5 | 47.3% | 429 | Rs 23,205 |
| SL 30% / no target / re-entry | counter | Rs 390,307 | Rs 446,302 | −Rs 21,977 | Rs 100,394 | -0.33 | -0.4 | 46.2% | 420 | Rs 46,843 |
| SL 30% / no target / no re-entry | random | Rs 62,655 | Rs 432,148 | −Rs 48,549 | Rs 116,394 | -0.24 | -0.3 | 42.3% | 0 | Rs 0 |
| SL 30% / no target / no re-entry | trend | Rs 130,419 | Rs 527,286 | −Rs 20,413 | Rs 144,811 | +0.18 | 0.2 | 43.1% | 0 | Rs 0 |
| SL 30% / no target / no re-entry | counter | Rs 44,583 | Rs 405,391 | −Rs 68,821 | Rs 110,715 | -0.71 | -0.9 | 41.4% | 0 | Rs 0 |
| SL 40% / T 50% / re-entry | random | Rs 398,552 | Rs 374,684 | Rs 29,497 | Rs 91,424 | +0.06 | 0.1 | 51.5% | 307 | Rs 52,243 |
| SL 40% / T 50% / re-entry | trend | Rs 529,095 | Rs 447,836 | Rs 44,594 | Rs 82,422 | +0.50 | 0.6 | 52.1% | 299 | Rs 32,166 |
| SL 40% / T 50% / re-entry | counter | Rs 144,954 | Rs 397,025 | −Rs 31,405 | Rs 123,519 | -0.90 | -1.0 | 50.2% | 301 | Rs 45,647 |
| SL 40% / T 50% / no re-entry | random | Rs 123,824 | Rs 413,675 | −Rs 22,746 | Rs 110,823 | -0.21 | -0.2 | 49.5% | 0 | Rs 0 |
| SL 40% / T 50% / no re-entry | trend | Rs 300,291 | Rs 462,574 | Rs 12,428 | Rs 99,212 | +0.29 | 0.3 | 50.7% | 0 | Rs 0 |
| SL 40% / T 50% / no re-entry | counter | −Rs 80,639 | Rs 542,934 | −Rs 77,053 | Rs 145,544 | -1.11 | -1.3 | 47.9% | 0 | Rs 0 |
| SL 40% / no target / re-entry | random | Rs 584,602 | Rs 374,406 | Rs 64,099 | Rs 81,893 | +0.46 | 0.5 | 51.0% | 307 | Rs 60,621 |
| SL 40% / no target / re-entry | trend | Rs 687,547 | Rs 368,260 | Rs 64,437 | Rs 82,884 | +0.87 | 0.9 | 51.8% | 300 | Rs 36,200 |
| SL 40% / no target / re-entry | counter | Rs 358,431 | Rs 375,663 | Rs 18,253 | Rs 102,114 | -0.47 | -0.5 | 49.3% | 303 | Rs 58,621 |
| SL 40% / no target / no re-entry | random | Rs 249,875 | Rs 432,177 | Rs 3,478 | Rs 104,685 | +0.08 | 0.1 | 48.4% | 0 | Rs 0 |
| SL 40% / no target / no re-entry | trend | Rs 423,155 | Rs 395,187 | Rs 28,237 | Rs 105,546 | +0.59 | 0.6 | 49.5% | 0 | Rs 0 |
| SL 40% / no target / no re-entry | counter | Rs 43,412 | Rs 408,118 | −Rs 40,367 | Rs 111,710 | -0.81 | -0.9 | 46.7% | 0 | Rs 0 |
| SL 50% / T 50% / re-entry | random | Rs 117,214 | Rs 509,735 | −Rs 23,000 | Rs 128,634 | -0.09 | -0.1 | 53.6% | 214 | Rs 17,388 |
| SL 50% / T 50% / re-entry | trend | Rs 223,683 | Rs 586,566 | −Rs 14,377 | Rs 157,150 | +0.33 | 0.3 | 54.5% | 222 | Rs 21,545 |
| SL 50% / T 50% / re-entry | counter | −Rs 107,946 | Rs 558,055 | −Rs 70,126 | Rs 148,209 | -1.09 | -1.1 | 52.1% | 201 | Rs 1,955 |
| SL 50% / T 50% / no re-entry | random | Rs 25,356 | Rs 505,729 | −Rs 40,387 | Rs 133,212 | -0.18 | -0.2 | 53.0% | 0 | Rs 0 |
| SL 50% / T 50% / no re-entry | trend | Rs 55,368 | Rs 631,474 | −Rs 35,923 | Rs 165,887 | +0.07 | 0.1 | 54.0% | 0 | Rs 0 |
| SL 50% / T 50% / no re-entry | counter | −Rs 107,683 | Rs 532,778 | −Rs 72,081 | Rs 134,286 | -0.98 | -1.1 | 51.5% | 0 | Rs 0 |
| SL 50% / no target / re-entry | random | Rs 277,926 | Rs 531,000 | Rs 9,693 | Rs 125,051 | +0.26 | 0.3 | 52.7% | 215 | Rs 26,814 |
| SL 50% / no target / re-entry | trend | Rs 380,833 | Rs 586,584 | Rs 8,934 | Rs 161,318 | +0.70 | 0.7 | 53.5% | 223 | Rs 29,827 |
| SL 50% / no target / re-entry | counter | Rs 26,713 | Rs 454,175 | −Rs 32,703 | Rs 105,756 | -0.79 | -0.8 | 50.9% | 203 | Rs 12,896 |
| SL 50% / no target / no re-entry | random | Rs 122,304 | Rs 572,725 | −Rs 17,121 | Rs 135,807 | +0.07 | 0.1 | 51.9% | 0 | Rs 0 |
| SL 50% / no target / no re-entry | trend | Rs 157,739 | Rs 662,955 | −Rs 20,892 | Rs 166,440 | +0.36 | 0.4 | 52.6% | 0 | Rs 0 |
| SL 50% / no target / no re-entry | counter | −Rs 48,120 | Rs 447,998 | −Rs 45,599 | Rs 101,017 | -0.79 | -0.8 | 50.3% | 0 | Rs 0 |

Best deterministic cell (1-lot full net): **SL 40% / no target / re-entry / trend** — Rs 64,437, DD Rs 82,884. Best random cell: **SL 40% / no target / re-entry** — Rs 64,099 (5-seed mean). Picked in-sample from 48 rows; see the walk-forward below.

### By year — SL 20% / T 50% / re-entry (plain days, 1 lot, full costs)

| Year | Sessions | random | trend | counter |
|---|---:|---:|---:|---:|
| 2020 | 196 | −Rs 29,229 | Rs 13,854 | −Rs 53,471 |
| 2021 | 195 | −Rs 8,916 | Rs 13,260 | Rs 10,272 |
| 2022 | 195 | Rs 29,582 | Rs 5,685 | Rs 37,842 |
| 2023 | 190 | −Rs 14,763 | −Rs 18,769 | −Rs 23,581 |
| 2024 | 183 | Rs 13,012 | −Rs 25,845 | Rs 32,947 |
| 2025 | 142 | −Rs 51,118 | −Rs 12,337 | −Rs 81,232 |
| 2026 | 63 | Rs 6,933 | −Rs 22,370 | Rs 13,453 |

### By year — SL 40% / no target / re-entry (plain days, 1 lot, full costs)

| Year | Sessions | random | trend | counter |
|---|---:|---:|---:|---:|
| 2020 | 196 | Rs 4,901 | Rs 36,025 | −Rs 67,760 |
| 2021 | 195 | Rs 28,110 | Rs 52,817 | Rs 29,757 |
| 2022 | 195 | Rs 16,414 | Rs 25,762 | −Rs 15,558 |
| 2023 | 190 | −Rs 13,893 | −Rs 54,803 | Rs 9,740 |
| 2024 | 183 | Rs 10,197 | −Rs 13,055 | Rs 30,889 |
| 2025 | 142 | Rs 20,842 | Rs 57,125 | Rs 5,214 |
| 2026 | 63 | −Rs 2,473 | −Rs 39,434 | Rs 25,971 |

### By sessions to NIFTY expiry — SL 20% / T 50% / re-entry / random (plain days, 1 lot, full costs)

| Bucket | Sessions | Net | Mean bps |
|---|---:|---:|---:|
| 1 | 326 | Rs 29,756 | +1.24 |
| 2 | 295 | −Rs 11,692 | -1.13 |
| 3 | 294 | −Rs 44,954 | -1.21 |
| 4+ | 249 | −Rs 27,609 | -0.71 |

### By weekday — SL 20% / T 50% / re-entry / random (plain days, 1 lot, full costs)

| Bucket | Sessions | Net | Mean bps |
|---|---:|---:|---:|
| Mon | 313 | −Rs 33,988 | -0.82 |
| Tue | 249 | −Rs 17,943 | -1.12 |
| Wed | 301 | −Rs 34,856 | -0.27 |
| Thu | 3 | Rs 2,100 | +4.73 |
| Fri | 298 | Rs 30,189 | +0.47 |

### By sessions to NIFTY expiry — SL 40% / no target / re-entry / trend (plain days, 1 lot, full costs)

| Bucket | Sessions | Net | Mean bps |
|---|---:|---:|---:|
| 1 | 326 | Rs 88,332 | +3.05 |
| 2 | 295 | −Rs 43,191 | -1.23 |
| 3 | 294 | −Rs 63,458 | -2.00 |
| 4+ | 249 | Rs 82,754 | +3.87 |

### By weekday — SL 40% / no target / re-entry / trend (plain days, 1 lot, full costs)

| Bucket | Sessions | Net | Mean bps |
|---|---:|---:|---:|
| Mon | 313 | −Rs 15,241 | -0.65 |
| Tue | 249 | −Rs 11,163 | -0.30 |
| Wed | 301 | Rs 16,259 | +1.72 |
| Thu | 3 | −Rs 19,258 | -41.27 |
| Fri | 298 | Rs 93,840 | +2.99 |

## Walk-forward (deterministic sides only)

Each year uses the cell with the best mean 1-lot full-cost bps over all prior years (min 100 sessions, must be > 0; else sit out).

| Year | Picked | Sessions | Net | Mean bps |
|---|---|---:|---:|---:|
| 2021 | SL 50% / no target / re-entry / trend | 195 | Rs 33,802 | +1.93 |
| 2022 | SL 50% / no target / re-entry / trend | 195 | Rs 29,023 | +1.64 |
| 2023 | SL 50% / no target / re-entry / trend | 190 | −Rs 51,818 | -2.82 |
| 2024 | SL 50% / no target / re-entry / trend | 183 | −Rs 24,630 | -0.26 |
| 2025 | SL 50% / no target / re-entry / trend | 142 | Rs 13,280 | +0.54 |
| 2026 | SL 40% / no target / re-entry / trend | 63 | −Rs 39,434 | -4.01 |
| **Total** | | 968 | **−Rs 39,777** | -0.07 (t -0.1); max DD Rs 135,510 |

CAGR bases: flat runs Rs 500,000, 1-lot runs Rs 250,000. Original cell, random mean, 1 lot full: CAGR -3.74%.

## Caveats

- One leg is naked short; the stop is a resting order assumed filled at the level (gap opens fill at the open).
- 12:00 re-entry needs a bar at exactly 12:00 on the opposite leg; otherwise there is no second trade.
- Fills at recorded prices; 0.5 pt per fill is the only slippage.
- The trend/counter split and the grid were chosen and read on the same data; only the walk-forward is out of sample.
