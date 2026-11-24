# NIFTY Office-Days Adjusted Short Strangle (0.15 delta)

## Rules

- **Mon→Wed block:** sell a 0.15-delta strangle Monday 09:20, hold Monday and Tuesday, close Wednesday 09:20.
- **Thu→Fri block:** sell Thursday 09:20, close Friday 09:20.
- **Adjustment:** when the cheap side <= 50% of the rich side, roll the cheap leg toward ATM to the strike nearest 80% of the rich side, never past the other leg's strike. Read on minute T's close, filled on T+1's close.
- **EOD:** at 15:20 each hold day, re-centre both legs to 0.15 delta (unchanged strikes are kept).
- **Delta:** Black-76, IV from each option's price, forward from ATM put-call parity.
- **Expiry:** nearest expiry still alive on the block's exit day.
- **Size:** 300 qty fixed. **Slippage:** 0 pt per fill. **Costs:** Rs 20/order + STT + exchange + SEBI + stamp + GST.
- **CAGR** is non-compounding on a Rs 1,000,000 reference capital.

## Headline

| Slice | Blocks | Net P/L | CAGR | Max DD | Win % | PF | Avg / block | Worst block | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Full schedule, 2025→end (both blocks testable) | 141 | Rs 465,171 | 30.05% | Rs 77,850 | 68.1% | 2.16 | Rs 3,299 | -Rs 41,843 | 370 |
| Mon→Wed block only, 2020→end | 334 | Rs 949,114 | 10.91% | Rs 110,577 | 69.2% | 1.90 | Rs 2,842 | -Rs 110,577 | 1747 |
| Thu→Fri block only, where testable | 67 | -Rs 40,552 | -2.80% | Rs 64,149 | 58.2% | 0.81 | -Rs 605 | -Rs 24,112 | 114 |
| Everything traded, 2020→end | 401 | Rs 908,562 | 10.55% | Rs 110,577 | 67.3% | 1.72 | Rs 2,266 | -Rs 110,577 | 1861 |

## By year (both blocks)

| Slice | Blocks | Net P/L | CAGR | Max DD | Win % | PF | Avg / block | Worst block | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 52 | Rs 160,362 | 16.34% | Rs 28,458 | 69.2% | 2.23 | Rs 3,084 | -Rs 28,458 | 280 |
| 2021 | 52 | Rs 133,336 | 13.58% | Rs 40,289 | 71.2% | 2.16 | Rs 2,564 | -Rs 22,864 | 334 |
| 2022 | 51 | Rs 49,966 | 5.09% | Rs 58,042 | 58.8% | 1.26 | Rs 980 | -Rs 41,067 | 302 |
| 2023 | 51 | Rs 87,760 | 8.94% | Rs 28,953 | 68.6% | 2.09 | Rs 1,721 | -Rs 16,531 | 260 |
| 2024 | 54 | Rs 11,967 | 1.19% | Rs 110,577 | 66.7% | 1.03 | Rs 222 | -Rs 110,577 | 315 |
| 2025 | 100 | Rs 233,492 | 23.51% | Rs 45,742 | 67.0% | 1.96 | Rs 2,335 | -Rs 25,318 | 279 |
| 2026 | 41 | Rs 231,678 | n/a | Rs 77,850 | 70.7% | 2.46 | Rs 5,651 | -Rs 41,843 | 91 |

## By year and block

| Slice | Blocks | Net P/L | CAGR | Max DD | Win % | PF | Avg / block | Worst block | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 MON-WED | 52 | Rs 160,362 | 16.34% | Rs 28,458 | 69.2% | 2.23 | Rs 3,084 | -Rs 28,458 | 280 |
| 2021 MON-WED | 52 | Rs 133,336 | 13.58% | Rs 40,289 | 71.2% | 2.16 | Rs 2,564 | -Rs 22,864 | 334 |
| 2022 MON-WED | 51 | Rs 49,966 | 5.09% | Rs 58,042 | 58.8% | 1.26 | Rs 980 | -Rs 41,067 | 302 |
| 2023 MON-WED | 51 | Rs 87,760 | 8.94% | Rs 28,953 | 68.6% | 2.09 | Rs 1,721 | -Rs 16,531 | 260 |
| 2024 MON-WED | 53 | Rs 13,180 | 1.32% | Rs 110,577 | 67.9% | 1.04 | Rs 249 | -Rs 110,577 | 314 |
| 2024 THU-FRI | 1 | -Rs 1,213 | n/a | Rs 1,213 | 0.0% | 0.00 | -Rs 1,213 | -Rs 1,213 | 1 |
| 2025 MON-WED | 52 | Rs 260,641 | 26.57% | Rs 37,875 | 73.1% | 3.54 | Rs 5,012 | -Rs 25,318 | 200 |
| 2025 THU-FRI | 48 | -Rs 27,149 | -2.82% | Rs 57,590 | 60.4% | 0.81 | -Rs 566 | -Rs 24,112 | 79 |
| 2026 MON-WED | 23 | Rs 243,868 | n/a | Rs 47,919 | 82.6% | 3.66 | Rs 10,603 | -Rs 41,843 | 57 |
| 2026 THU-FRI | 18 | -Rs 12,190 | n/a | Rs 34,341 | 55.6% | 0.82 | -Rs 677 | -Rs 19,643 | 34 |

## Where the money goes

- Gross P/L Rs 1,153,683, costs + slippage-free charges Rs 245,121, slippage already inside gross (Rs 0).
- Overnight gap P/L (EOD mark → next 09:15 mark): Rs 781,242.
- Orders: 7656; adjustments 1861; adjustments blocked (no strike left before crossing) 2727.

## Worst 10 blocks

| Block | Entry | Exit | Expiry | Net P/L | Adjustments | Overnight P/L |
|---|---|---|---|---:|---:|---:|
| MON-WED | 2024-06-03 | 2024-06-05 | 2024-06-06 | -Rs 110,577 | 6 | -Rs 4,140 |
| MON-WED | 2024-01-23 | 2024-01-24 | 2024-01-25 | -Rs 47,585 | 6 | Rs 1,515 |
| MON-WED | 2026-02-02 | 2026-02-04 | 2026-02-10 | -Rs 41,843 | 5 | -Rs 70,755 |
| MON-WED | 2022-01-24 | 2022-01-27 | 2022-01-27 | -Rs 41,067 | 10 | -Rs 30,585 |
| MON-WED | 2024-11-11 | 2024-11-13 | 2024-11-14 | -Rs 32,796 | 12 | -Rs 90 |
| MON-WED | 2024-11-18 | 2024-11-21 | 2024-11-21 | -Rs 32,491 | 12 | Rs 2,790 |
| MON-WED | 2026-03-02 | 2026-03-04 | 2026-03-10 | -Rs 32,270 | 3 | -Rs 17,265 |
| MON-WED | 2022-08-29 | 2022-09-01 | 2022-09-01 | -Rs 28,952 | 6 | -Rs 1,815 |
| MON-WED | 2020-05-11 | 2020-05-13 | 2020-05-14 | -Rs 28,458 | 6 | -Rs 11,415 |
| MON-WED | 2020-12-21 | 2020-12-23 | 2020-12-24 | -Rs 27,891 | 10 | Rs 5,580 |

## Skipped blocks

- `MON-WED contract_not_in_dataset`: 3
- `THU-FRI contract_not_in_dataset`: 254

## Output files

- `office_days_strangle_2020_2026_d15_q300_slip0_blocks.csv` — one row per block
- `office_days_strangle_2020_2026_d15_q300_slip0_events.csv` — every fill
