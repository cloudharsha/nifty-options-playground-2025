# NIFTY Intraday Adjusted Short Strangle (0.15 delta)

## Rules

- Every trading day: sell the 0.15-delta CE and PE at 09:20, close everything at 15:20. Nothing held overnight.
- Expiry: nearest weekly expiry on or after the trade date (expiry day trades the expiring contract).
- Adjustment: when the cheap side <= 50% of the rich side, roll the cheap leg toward ATM to the strike nearest 80% of the rich side, never past the other leg's strike. Read on minute T's close, filled on T+1's close.
- Delta: Black-76, IV from each option's price, forward from ATM put-call parity.
- Size: 300 qty fixed. Slippage: 0.2 pt per fill. Costs: Rs 20/order + STT + exchange + SEBI + stamp + GST.
- CAGR is non-compounding on a Rs 1,000,000 reference capital.

## Headline

| Slice | Days | Net P/L | CAGR | Max DD | Win % | PF | Avg / day | Worst day | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All days (Mon-Fri) | 1581 | Rs 51,815 | 0.79% | Rs 471,051 | 60.8% | 1.01 | Rs 33 | -Rs 131,084 | 5207 |
| Without Wed & Fri (Mon, Tue, Thu) | 953 | Rs 193,905 | 2.78% | Rs 309,029 | 61.7% | 1.05 | Rs 203 | -Rs 127,416 | 3345 |
| Wed & Fri only | 628 | -Rs 142,091 | -2.35% | Rs 315,587 | 59.4% | 0.91 | -Rs 226 | -Rs 131,084 | 1862 |

## By weekday

| Slice | Days | Net P/L | CAGR | Max DD | Win % | PF | Avg / day | Worst day | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Mon | 315 | -Rs 236,347 | -4.10% | Rs 250,394 | 58.1% | 0.71 | -Rs 750 | -Rs 40,775 | 818 |
| Tue | 316 | Rs 312,787 | 4.32% | Rs 85,750 | 66.1% | 1.44 | Rs 990 | -Rs 48,923 | 1041 |
| Wed | 318 | Rs 50,513 | 0.77% | Rs 198,222 | 62.3% | 1.07 | Rs 159 | -Rs 40,060 | 1239 |
| Thu | 316 | Rs 101,451 | 1.51% | Rs 314,783 | 60.8% | 1.05 | Rs 321 | -Rs 127,416 | 1467 |
| Fri | 310 | -Rs 192,604 | -3.27% | Rs 192,604 | 56.5% | 0.76 | -Rs 621 | -Rs 131,084 | 623 |

## Expiry day vs other days

| Slice | Days | Net P/L | CAGR | Max DD | Win % | PF | Avg / day | Worst day | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Expiry day (0 DTE) | 331 | Rs 455,393 | 5.99% | Rs 267,325 | 62.8% | 1.20 | Rs 1,376 | -Rs 127,416 | 1677 |
| Non-expiry days | 1250 | -Rs 403,578 | -7.70% | Rs 406,243 | 60.2% | 0.86 | -Rs 323 | -Rs 131,084 | 3530 |

## By year — All days

| Slice | Days | Net P/L | CAGR | Max DD | Win % | PF | Avg / day | Worst day | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 251 | -Rs 81,348 | -8.14% | Rs 200,370 | 57.0% | 0.91 | -Rs 324 | -Rs 131,084 | 793 |
| 2021 | 247 | Rs 319,924 | 32.12% | Rs 46,535 | 66.4% | 1.64 | Rs 1,295 | -Rs 44,905 | 847 |
| 2022 | 247 | Rs 64,360 | 6.51% | Rs 124,843 | 59.5% | 1.09 | Rs 261 | -Rs 76,056 | 860 |
| 2023 | 242 | -Rs 48,638 | -4.92% | Rs 146,935 | 57.9% | 0.91 | -Rs 201 | -Rs 39,327 | 771 |
| 2024 | 248 | -Rs 209,081 | -20.92% | Rs 304,401 | 61.7% | 0.83 | -Rs 843 | -Rs 93,013 | 892 |
| 2025 | 248 | Rs 88,178 | 8.85% | Rs 266,597 | 65.7% | 1.10 | Rs 356 | -Rs 127,416 | 763 |
| 2026 | 98 | -Rs 81,581 | n/a | Rs 111,315 | 52.0% | 0.81 | -Rs 832 | -Rs 42,587 | 281 |

## By year — Without Wed & Fri

| Slice | Days | Net P/L | CAGR | Max DD | Win % | PF | Avg / day | Worst day | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 151 | -Rs 16,527 | -1.66% | Rs 157,861 | 56.3% | 0.97 | -Rs 109 | -Rs 63,664 | 490 |
| 2021 | 150 | Rs 177,599 | 18.04% | Rs 46,532 | 63.3% | 1.49 | Rs 1,184 | -Rs 44,905 | 554 |
| 2022 | 149 | Rs 20,321 | 2.06% | Rs 152,190 | 56.4% | 1.03 | Rs 136 | -Rs 76,056 | 569 |
| 2023 | 141 | Rs 41,553 | 4.22% | Rs 64,301 | 63.8% | 1.12 | Rs 295 | -Rs 35,776 | 444 |
| 2024 | 155 | -Rs 55,883 | -5.59% | Rs 170,710 | 62.6% | 0.93 | -Rs 361 | -Rs 93,013 | 573 |
| 2025 | 150 | Rs 1,931 | 0.19% | Rs 309,029 | 68.0% | 1.00 | Rs 13 | -Rs 127,416 | 511 |
| 2026 | 57 | Rs 24,912 | n/a | Rs 69,398 | 61.4% | 1.09 | Rs 437 | -Rs 42,587 | 204 |

## Where the money goes (all days)

- Gross P/L after slippage Rs 561,846; charges Rs 510,031.
- Slippage inside gross: 16738 orders x 0.2 pt x 300 = Rs 1,004,280.
- Adjustments 5207 (3.29 per day); blocked (already at a straddle) 45048.

## Worst 10 days

| Day | Date | Expiry | Net P/L | Adjustments |
|---|---|---|---:|---:|
| Fri | 2020-03-13 | 2020-03-19 | -Rs 131,084 | 2 |
| Thu | 2025-04-17 | 2025-04-17 | -Rs 127,416 | 5 |
| Thu | 2024-09-12 | 2024-09-12 | -Rs 93,013 | 6 |
| Thu | 2022-06-16 | 2022-06-16 | -Rs 76,056 | 6 |
| Thu | 2025-05-15 | 2025-05-15 | -Rs 68,294 | 6 |
| Thu | 2024-02-22 | 2024-02-22 | -Rs 67,078 | 5 |
| Thu | 2020-10-15 | 2020-10-15 | -Rs 63,664 | 4 |
| Thu | 2025-03-06 | 2025-03-06 | -Rs 62,296 | 4 |
| Thu | 2024-11-28 | 2024-11-28 | -Rs 55,927 | 4 |
| Thu | 2022-05-26 | 2022-05-26 | -Rs 50,171 | 6 |

## Skipped days

- `contract_not_in_dataset`: 24
- `no_delta_strike`: 1

## Output files

- `office_days_strangle_2020_2026_intraday_d15_q300_slip0.2_blocks.csv` — one row per day
- `office_days_strangle_2020_2026_intraday_d15_q300_slip0.2_events.csv` — every fill
