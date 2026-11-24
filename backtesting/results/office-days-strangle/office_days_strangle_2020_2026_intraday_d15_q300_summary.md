# NIFTY Intraday Adjusted Short Strangle (0.15 delta)

## Rules

- Every trading day: sell the 0.15-delta CE and PE at 09:20, close everything at 15:20. Nothing held overnight.
- Expiry: nearest weekly expiry on or after the trade date (expiry day trades the expiring contract).
- Adjustment: when the cheap side <= 50% of the rich side, roll the cheap leg toward ATM to the strike nearest 80% of the rich side, never past the other leg's strike. Read on minute T's close, filled on T+1's close.
- Delta: Black-76, IV from each option's price, forward from ATM put-call parity.
- Size: 300 qty fixed. Slippage: 1 pt per fill. Costs: Rs 20/order + STT + exchange + SEBI + stamp + GST.
- CAGR is non-compounding on a Rs 1,000,000 reference capital.

## Headline

| Slice | Days | Net P/L | CAGR | Max DD | Win % | PF | Avg / day | Worst day | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All days (Mon-Fri) | 1581 | -Rs 3,964,031 | -100.00% | Rs 3,979,214 | 41.3% | 0.46 | -Rs 2,507 | -Rs 133,004 | 5207 |
| Without Wed & Fri (Mon, Tue, Thu) | 953 | -Rs 2,325,770 | -100.00% | Rs 2,342,762 | 44.6% | 0.53 | -Rs 2,440 | -Rs 130,775 | 3345 |
| Wed & Fri only | 628 | -Rs 1,638,261 | -100.00% | Rs 1,638,261 | 36.3% | 0.32 | -Rs 2,609 | -Rs 133,004 | 1862 |

## By weekday

| Slice | Days | Net P/L | CAGR | Max DD | Win % | PF | Avg / day | Worst day | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Mon | 315 | -Rs 931,162 | -34.00% | Rs 931,162 | 36.2% | 0.25 | -Rs 2,956 | -Rs 45,925 | 818 |
| Tue | 316 | -Rs 489,989 | -9.93% | Rs 654,689 | 43.7% | 0.56 | -Rs 1,551 | -Rs 52,762 | 1041 |
| Wed | 318 | -Rs 849,213 | -25.46% | Rs 900,356 | 34.3% | 0.31 | -Rs 2,670 | -Rs 43,166 | 1239 |
| Thu | 316 | -Rs 905,759 | -30.70% | Rs 1,011,909 | 53.5% | 0.65 | -Rs 2,866 | -Rs 130,775 | 1467 |
| Fri | 310 | -Rs 789,048 | -21.47% | Rs 789,048 | 38.4% | 0.32 | -Rs 2,545 | -Rs 133,004 | 623 |

## Expiry day vs other days

| Slice | Days | Net P/L | CAGR | Max DD | Win % | PF | Avg / day | Worst day | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Expiry day (0 DTE) | 331 | -Rs 666,969 | -15.67% | Rs 916,483 | 58.0% | 0.75 | -Rs 2,015 | -Rs 130,775 | 1677 |
| Non-expiry days | 1250 | -Rs 3,297,063 | -100.00% | Rs 3,297,063 | 36.9% | 0.29 | -Rs 2,638 | -Rs 133,004 | 3530 |

## By year — All days

| Slice | Days | Net P/L | CAGR | Max DD | Win % | PF | Avg / day | Worst day | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 251 | -Rs 702,802 | -70.30% | Rs 717,022 | 36.3% | 0.44 | -Rs 2,800 | -Rs 133,004 | 793 |
| 2021 | 247 | -Rs 323,605 | -32.45% | Rs 349,567 | 44.1% | 0.60 | -Rs 1,310 | -Rs 48,265 | 847 |
| 2022 | 247 | -Rs 585,408 | -58.97% | Rs 585,408 | 36.8% | 0.47 | -Rs 2,370 | -Rs 79,895 | 860 |
| 2023 | 242 | -Rs 650,869 | -65.52% | Rs 665,682 | 32.6% | 0.28 | -Rs 2,690 | -Rs 43,166 | 771 |
| 2024 | 248 | -Rs 875,089 | -87.53% | Rs 913,970 | 50.0% | 0.43 | -Rs 3,529 | -Rs 96,851 | 892 |
| 2025 | 248 | -Rs 515,849 | -51.71% | Rs 575,975 | 47.6% | 0.57 | -Rs 2,080 | -Rs 130,775 | 763 |
| 2026 | 98 | -Rs 310,409 | n/a | Rs 327,298 | 41.8% | 0.44 | -Rs 3,167 | -Rs 46,425 | 281 |

## By year — Without Wed & Fri

| Slice | Days | Net P/L | CAGR | Max DD | Win % | PF | Avg / day | Worst day | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 151 | -Rs 396,598 | -39.76% | Rs 407,093 | 35.8% | 0.49 | -Rs 2,626 | -Rs 66,544 | 490 |
| 2021 | 150 | -Rs 232,225 | -23.52% | Rs 249,826 | 40.0% | 0.60 | -Rs 1,548 | -Rs 48,265 | 554 |
| 2022 | 149 | -Rs 395,741 | -40.02% | Rs 395,741 | 38.9% | 0.52 | -Rs 2,656 | -Rs 79,895 | 569 |
| 2023 | 141 | -Rs 306,830 | -31.05% | Rs 339,964 | 40.4% | 0.42 | -Rs 2,176 | -Rs 39,135 | 444 |
| 2024 | 155 | -Rs 479,575 | -47.98% | Rs 518,396 | 54.2% | 0.53 | -Rs 3,094 | -Rs 96,851 | 573 |
| 2025 | 150 | -Rs 387,161 | -38.98% | Rs 483,845 | 55.3% | 0.57 | -Rs 2,581 | -Rs 130,775 | 511 |
| 2026 | 57 | -Rs 127,641 | n/a | Rs 146,339 | 50.9% | 0.63 | -Rs 2,239 | -Rs 46,425 | 204 |

## Where the money goes (all days)

- Gross P/L after slippage -Rs 3,455,274; charges Rs 508,757.
- Slippage inside gross: 16738 orders x 1 pt x 300 = Rs 5,021,400.
- Adjustments 5207 (3.29 per day); blocked (already at a straddle) 45048.

## Worst 10 days

| Day | Date | Expiry | Net P/L | Adjustments |
|---|---|---|---:|---:|
| Fri | 2020-03-13 | 2020-03-19 | -Rs 133,004 | 2 |
| Thu | 2025-04-17 | 2025-04-17 | -Rs 130,775 | 5 |
| Thu | 2024-09-12 | 2024-09-12 | -Rs 96,851 | 6 |
| Thu | 2022-06-16 | 2022-06-16 | -Rs 79,895 | 6 |
| Thu | 2025-05-15 | 2025-05-15 | -Rs 72,132 | 6 |
| Thu | 2024-02-22 | 2024-02-22 | -Rs 70,437 | 5 |
| Thu | 2020-10-15 | 2020-10-15 | -Rs 66,544 | 4 |
| Thu | 2025-03-06 | 2025-03-06 | -Rs 65,174 | 4 |
| Thu | 2024-11-28 | 2024-11-28 | -Rs 58,806 | 4 |
| Thu | 2022-05-26 | 2022-05-26 | -Rs 54,010 | 6 |

## Skipped days

- `contract_not_in_dataset`: 24
- `no_delta_strike`: 1

## Output files

- `office_days_strangle_2020_2026_intraday_d15_q300_blocks.csv` — one row per day
- `office_days_strangle_2020_2026_intraday_d15_q300_events.csv` — every fill
