# NIFTY Office-Days Adjusted Short Strangle (0.15 delta)

## Rules

- **Mon→Wed block:** sell a 0.15-delta strangle Monday 09:20, hold Monday and Tuesday, close Wednesday 09:20.
- **Thu→Fri block:** sell Thursday 09:20, close Friday 09:20.
- **Adjustment:** when the cheap side <= 50% of the rich side, roll the cheap leg toward ATM to the strike nearest 80% of the rich side, never past the other leg's strike. Read on minute T's close, filled on T+1's close.
- **EOD:** at 15:20 each hold day, re-centre both legs to 0.15 delta (unchanged strikes are kept).
- **Delta:** Black-76, IV from each option's price, forward from ATM put-call parity.
- **Expiry:** nearest expiry still alive on the block's exit day.
- **Size:** 300 qty fixed. **Slippage:** 1 pt per fill. **Costs:** Rs 20/order + STT + exchange + SEBI + stamp + GST.
- **CAGR** is non-compounding on a Rs 1,000,000 reference capital.

## Headline

| Slice | Blocks | Net P/L | CAGR | Max DD | Win % | PF | Avg / block | Worst block | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Full schedule, 2025→end (both blocks testable) | 141 | -Rs 119,530 | -8.38% | Rs 329,031 | 47.5% | 0.83 | -Rs 848 | -Rs 48,440 | 370 |
| Mon→Wed block only, 2020→end | 334 | -Rs 1,133,436 | -100.00% | Rs 1,376,221 | 38.9% | 0.47 | -Rs 3,394 | -Rs 117,775 | 1747 |
| Thu→Fri block only, where testable | 67 | -Rs 254,043 | -18.20% | Rs 254,043 | 37.3% | 0.25 | -Rs 3,792 | -Rs 28,310 | 114 |
| Everything traded, 2020→end | 401 | -Rs 1,387,479 | -100.00% | Rs 1,612,407 | 38.7% | 0.44 | -Rs 3,460 | -Rs 117,775 | 1861 |

## By year (both blocks)

| Slice | Blocks | Net P/L | CAGR | Max DD | Win % | PF | Avg / block | Worst block | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 52 | -Rs 170,160 | -17.29% | Rs 188,009 | 26.9% | 0.47 | -Rs 3,272 | -Rs 37,489 | 280 |
| 2021 | 52 | -Rs 234,978 | -23.85% | Rs 240,108 | 32.7% | 0.28 | -Rs 4,519 | -Rs 28,263 | 334 |
| 2022 | 51 | -Rs 296,152 | -30.04% | Rs 296,152 | 39.2% | 0.25 | -Rs 5,807 | -Rs 50,665 | 302 |
| 2023 | 51 | -Rs 215,156 | -21.85% | Rs 221,442 | 29.4% | 0.11 | -Rs 4,219 | -Rs 27,928 | 260 |
| 2024 | 54 | -Rs 351,503 | -35.09% | Rs 351,503 | 40.7% | 0.32 | -Rs 6,509 | -Rs 117,775 | 315 |
| 2025 | 100 | -Rs 191,102 | -19.22% | Rs 194,330 | 44.0% | 0.58 | -Rs 1,911 | -Rs 31,315 | 279 |
| 2026 | 41 | Rs 71,572 | n/a | Rs 141,271 | 56.1% | 1.31 | Rs 1,746 | -Rs 48,440 | 91 |

## By year and block

| Slice | Blocks | Net P/L | CAGR | Max DD | Win % | PF | Avg / block | Worst block | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 MON-WED | 52 | -Rs 170,160 | -17.29% | Rs 188,009 | 26.9% | 0.47 | -Rs 3,272 | -Rs 37,489 | 280 |
| 2021 MON-WED | 52 | -Rs 234,978 | -23.85% | Rs 240,108 | 32.7% | 0.28 | -Rs 4,519 | -Rs 28,263 | 334 |
| 2022 MON-WED | 51 | -Rs 296,152 | -30.04% | Rs 296,152 | 39.2% | 0.25 | -Rs 5,807 | -Rs 50,665 | 302 |
| 2023 MON-WED | 51 | -Rs 215,156 | -21.85% | Rs 221,442 | 29.4% | 0.11 | -Rs 4,219 | -Rs 27,928 | 260 |
| 2024 MON-WED | 53 | -Rs 347,291 | -34.67% | Rs 347,291 | 41.5% | 0.33 | -Rs 6,553 | -Rs 117,775 | 314 |
| 2024 THU-FRI | 1 | -Rs 4,212 | n/a | Rs 4,212 | 0.0% | 0.00 | -Rs 4,212 | -Rs 4,212 | 1 |
| 2025 MON-WED | 52 | -Rs 12,826 | -1.30% | Rs 81,893 | 50.0% | 0.94 | -Rs 247 | -Rs 31,315 | 200 |
| 2025 THU-FRI | 48 | -Rs 178,275 | -18.48% | Rs 178,275 | 37.5% | 0.23 | -Rs 3,714 | -Rs 28,310 | 79 |
| 2026 MON-WED | 23 | Rs 143,128 | n/a | Rs 84,230 | 69.6% | 2.16 | Rs 6,223 | -Rs 48,440 | 57 |
| 2026 THU-FRI | 18 | -Rs 71,556 | n/a | Rs 74,897 | 38.9% | 0.31 | -Rs 3,975 | -Rs 25,040 | 34 |

## Where the money goes

- Gross P/L -Rs 1,143,117, costs + slippage-free charges Rs 244,362, slippage already inside gross (Rs 2,296,800).
- Overnight gap P/L (EOD mark → next 09:15 mark): Rs 781,242.
- Orders: 7656; adjustments 1861; adjustments blocked (no strike left before crossing) 2727.

## Worst 10 blocks

| Block | Entry | Exit | Expiry | Net P/L | Adjustments | Overnight P/L |
|---|---|---|---|---:|---:|---:|
| MON-WED | 2024-06-03 | 2024-06-05 | 2024-06-06 | -Rs 117,775 | 6 | -Rs 4,140 |
| MON-WED | 2024-01-23 | 2024-01-24 | 2024-01-25 | -Rs 53,583 | 6 | Rs 1,515 |
| MON-WED | 2022-01-24 | 2022-01-27 | 2022-01-27 | -Rs 50,665 | 10 | -Rs 30,585 |
| MON-WED | 2026-02-02 | 2026-02-04 | 2026-02-10 | -Rs 48,440 | 5 | -Rs 70,755 |
| MON-WED | 2024-11-11 | 2024-11-13 | 2024-11-14 | -Rs 43,591 | 12 | -Rs 90 |
| MON-WED | 2024-11-18 | 2024-11-21 | 2024-11-21 | -Rs 43,286 | 12 | Rs 2,790 |
| MON-WED | 2020-12-21 | 2020-12-23 | 2020-12-24 | -Rs 37,489 | 10 | Rs 5,580 |
| MON-WED | 2026-03-02 | 2026-03-04 | 2026-03-10 | -Rs 36,468 | 3 | -Rs 17,265 |
| MON-WED | 2024-10-21 | 2024-10-23 | 2024-10-24 | -Rs 36,227 | 13 | Rs 1,365 |
| MON-WED | 2022-08-29 | 2022-09-01 | 2022-09-01 | -Rs 36,150 | 6 | -Rs 1,815 |

## Skipped blocks

- `MON-WED contract_not_in_dataset`: 3
- `THU-FRI contract_not_in_dataset`: 254

## Output files

- `office_days_strangle_2020_2026_d15_q300_blocks.csv` — one row per block
- `office_days_strangle_2020_2026_d15_q300_events.csv` — every fill
