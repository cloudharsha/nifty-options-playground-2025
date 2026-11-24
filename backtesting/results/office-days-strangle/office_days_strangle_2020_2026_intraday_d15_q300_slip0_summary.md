# NIFTY Intraday Adjusted Short Strangle (0.15 delta)

## Rules

- Every trading day: sell the 0.15-delta CE and PE at 09:20, close everything at 15:20. Nothing held overnight.
- Expiry: nearest weekly expiry on or after the trade date (expiry day trades the expiring contract).
- Adjustment: when the cheap side <= 50% of the rich side, roll the cheap leg toward ATM to the strike nearest 80% of the rich side, never past the other leg's strike. Read on minute T's close, filled on T+1's close.
- Delta: Black-76, IV from each option's price, forward from ATM put-call parity.
- Size: 300 qty fixed. Slippage: 0 pt per fill. Costs: Rs 20/order + STT + exchange + SEBI + stamp + GST.
- CAGR is non-compounding on a Rs 1,000,000 reference capital.

## Headline

| Slice | Days | Net P/L | CAGR | Max DD | Win % | PF | Avg / day | Worst day | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All days (Mon-Fri) | 1581 | Rs 1,055,776 | 11.81% | Rs 230,854 | 64.8% | 1.22 | Rs 668 | -Rs 130,604 | 5207 |
| Without Wed & Fri (Mon, Tue, Thu) | 953 | Rs 823,824 | 9.76% | Rs 289,239 | 65.5% | 1.24 | Rs 864 | -Rs 126,577 | 3345 |
| Wed & Fri only | 628 | Rs 231,952 | 3.29% | Rs 179,952 | 63.9% | 1.17 | Rs 369 | -Rs 130,604 | 1862 |

## By weekday

| Slice | Days | Net P/L | CAGR | Max DD | Win % | PF | Avg / day | Worst day | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Mon | 315 | -Rs 62,644 | -1.00% | Rs 101,839 | 62.9% | 0.92 | -Rs 199 | -Rs 39,935 | 818 |
| Tue | 316 | Rs 513,481 | 6.65% | Rs 50,207 | 71.5% | 1.82 | Rs 1,625 | -Rs 47,964 | 1041 |
| Wed | 318 | Rs 275,444 | 3.85% | Rs 127,477 | 67.3% | 1.43 | Rs 866 | -Rs 39,340 | 1239 |
| Thu | 316 | Rs 353,253 | 4.81% | Rs 265,713 | 62.0% | 1.17 | Rs 1,118 | -Rs 126,577 | 1467 |
| Fri | 310 | -Rs 43,493 | -0.69% | Rs 139,546 | 60.3% | 0.94 | -Rs 140 | -Rs 130,604 | 623 |

## Expiry day vs other days

| Slice | Days | Net P/L | CAGR | Max DD | Win % | PF | Avg / day | Worst day | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Expiry day (0 DTE) | 331 | Rs 735,983 | 8.92% | Rs 243,816 | 64.0% | 1.34 | Rs 2,224 | -Rs 126,577 | 1677 |
| Non-expiry days | 1250 | Rs 319,793 | 4.39% | Rs 202,243 | 65.0% | 1.12 | Rs 256 | -Rs 130,604 | 3530 |

## By year — All days

| Slice | Days | Net P/L | CAGR | Max DD | Win % | PF | Avg / day | Worst day | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 251 | Rs 74,015 | 7.41% | Rs 190,052 | 62.5% | 1.09 | Rs 295 | -Rs 130,604 | 793 |
| 2021 | 247 | Rs 480,806 | 48.28% | Rs 44,855 | 70.0% | 2.08 | Rs 1,947 | -Rs 44,065 | 847 |
| 2022 | 247 | Rs 226,801 | 22.98% | Rs 114,646 | 65.2% | 1.33 | Rs 918 | -Rs 75,096 | 860 |
| 2023 | 242 | Rs 101,920 | 10.32% | Rs 72,372 | 62.4% | 1.22 | Rs 421 | -Rs 38,367 | 771 |
| 2024 | 248 | -Rs 42,579 | -4.26% | Rs 188,138 | 65.3% | 0.96 | -Rs 172 | -Rs 92,053 | 892 |
| 2025 | 248 | Rs 239,185 | 24.01% | Rs 230,854 | 67.7% | 1.28 | Rs 964 | -Rs 126,577 | 763 |
| 2026 | 98 | -Rs 24,373 | n/a | Rs 84,128 | 54.1% | 0.94 | -Rs 249 | -Rs 41,627 | 281 |

## By year — Without Wed & Fri

| Slice | Days | Net P/L | CAGR | Max DD | Win % | PF | Avg / day | Worst day | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 151 | Rs 78,491 | 7.88% | Rs 113,372 | 60.9% | 1.15 | Rs 520 | -Rs 62,945 | 490 |
| 2021 | 150 | Rs 280,054 | 28.47% | Rs 44,065 | 67.3% | 1.86 | Rs 1,867 | -Rs 44,065 | 554 |
| 2022 | 149 | Rs 124,337 | 12.63% | Rs 135,744 | 62.4% | 1.23 | Rs 834 | -Rs 75,096 | 569 |
| 2023 | 141 | Rs 128,649 | 13.06% | Rs 47,879 | 67.4% | 1.42 | Rs 912 | -Rs 34,936 | 444 |
| 2024 | 155 | Rs 50,039 | 5.01% | Rs 156,579 | 66.5% | 1.06 | Rs 323 | -Rs 92,053 | 573 |
| 2025 | 150 | Rs 99,204 | 10.01% | Rs 289,239 | 69.3% | 1.14 | Rs 661 | -Rs 126,577 | 511 |
| 2026 | 57 | Rs 63,051 | n/a | Rs 62,321 | 63.2% | 1.25 | Rs 1,106 | -Rs 41,627 | 204 |

## Where the money goes (all days)

- Gross P/L after slippage Rs 1,566,126; charges Rs 510,350.
- Slippage inside gross: 16738 orders x 0 pt x 300 = Rs 0.
- Adjustments 5207 (3.29 per day); blocked (already at a straddle) 45048.

## Worst 10 days

| Day | Date | Expiry | Net P/L | Adjustments |
|---|---|---|---:|---:|
| Fri | 2020-03-13 | 2020-03-19 | -Rs 130,604 | 2 |
| Thu | 2025-04-17 | 2025-04-17 | -Rs 126,577 | 5 |
| Thu | 2024-09-12 | 2024-09-12 | -Rs 92,053 | 6 |
| Thu | 2022-06-16 | 2022-06-16 | -Rs 75,096 | 6 |
| Thu | 2025-05-15 | 2025-05-15 | -Rs 67,334 | 6 |
| Thu | 2024-02-22 | 2024-02-22 | -Rs 66,238 | 5 |
| Thu | 2020-10-15 | 2020-10-15 | -Rs 62,945 | 4 |
| Thu | 2025-03-06 | 2025-03-06 | -Rs 61,576 | 4 |
| Thu | 2024-11-28 | 2024-11-28 | -Rs 55,207 | 4 |
| Thu | 2022-05-26 | 2022-05-26 | -Rs 49,211 | 6 |

## Skipped days

- `contract_not_in_dataset`: 24
- `no_delta_strike`: 1

## Output files

- `office_days_strangle_2020_2026_intraday_d15_q300_slip0_blocks.csv` — one row per day
- `office_days_strangle_2020_2026_intraday_d15_q300_slip0_events.csv` — every fill
