# NIFTY Office-Days Adjusted Short Strangle (0.15 delta)

## Rules

- **Mon→Wed block:** sell a 0.15-delta strangle Monday 09:20, hold Monday and Tuesday, close Wednesday 09:20.
- **Thu→Fri block:** sell Thursday 09:20, close Friday 09:20.
- **Adjustment:** when the cheap side <= 50% of the rich side, roll the cheap leg toward ATM to the strike nearest 80% of the rich side, never past the other leg's strike. Read on minute T's close, filled on T+1's close.
- **EOD:** at 15:20 each hold day, re-centre both legs to 0.15 delta (unchanged strikes are kept).
- **Delta:** Black-76, IV from each option's price, forward from ATM put-call parity.
- **Expiry:** nearest expiry still alive on the block's exit day.
- **Size:** 300 qty fixed. **Slippage:** 0.2 pt per fill. **Costs:** Rs 20/order + STT + exchange + SEBI + stamp + GST.
- **CAGR** is non-compounding on a Rs 1,000,000 reference capital.

## Headline

| Slice | Blocks | Net P/L | CAGR | Max DD | Win % | PF | Avg / block | Worst block | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Full schedule, 2025→end (both blocks testable) | 141 | Rs 348,231 | 22.82% | Rs 90,444 | 62.4% | 1.78 | Rs 2,470 | -Rs 43,162 | 370 |
| Mon→Wed block only, 2020→end | 334 | Rs 532,604 | 6.85% | Rs 151,219 | 64.7% | 1.44 | Rs 1,595 | -Rs 112,017 | 1747 |
| Thu→Fri block only, where testable | 67 | -Rs 83,250 | -5.78% | Rs 96,773 | 50.7% | 0.64 | -Rs 1,243 | -Rs 24,952 | 114 |
| Everything traded, 2020→end | 401 | Rs 449,354 | 5.93% | Rs 151,219 | 62.3% | 1.31 | Rs 1,121 | -Rs 112,017 | 1861 |

## By year (both blocks)

| Slice | Blocks | Net P/L | CAGR | Max DD | Win % | PF | Avg / block | Worst block | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 52 | Rs 94,258 | 9.60% | Rs 30,844 | 63.5% | 1.60 | Rs 1,813 | -Rs 29,898 | 280 |
| 2021 | 52 | Rs 59,673 | 6.07% | Rs 72,555 | 61.5% | 1.42 | Rs 1,148 | -Rs 23,944 | 334 |
| 2022 | 51 | -Rs 19,258 | -1.96% | Rs 72,679 | 51.0% | 0.91 | -Rs 378 | -Rs 42,986 | 302 |
| 2023 | 51 | Rs 27,177 | 2.77% | Rs 43,109 | 68.6% | 1.27 | Rs 533 | -Rs 18,810 | 260 |
| 2024 | 54 | -Rs 60,727 | -6.06% | Rs 129,176 | 66.7% | 0.84 | -Rs 1,125 | -Rs 112,017 | 315 |
| 2025 | 100 | Rs 148,573 | 14.96% | Rs 49,089 | 61.0% | 1.54 | Rs 1,486 | -Rs 26,517 | 279 |
| 2026 | 41 | Rs 199,657 | n/a | Rs 90,444 | 65.9% | 2.17 | Rs 4,870 | -Rs 43,162 | 91 |

## By year and block

| Slice | Blocks | Net P/L | CAGR | Max DD | Win % | PF | Avg / block | Worst block | Adjustments |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 MON-WED | 52 | Rs 94,258 | 9.60% | Rs 30,844 | 63.5% | 1.60 | Rs 1,813 | -Rs 29,898 | 280 |
| 2021 MON-WED | 52 | Rs 59,673 | 6.07% | Rs 72,555 | 61.5% | 1.42 | Rs 1,148 | -Rs 23,944 | 334 |
| 2022 MON-WED | 51 | -Rs 19,258 | -1.96% | Rs 72,679 | 51.0% | 0.91 | -Rs 378 | -Rs 42,986 | 302 |
| 2023 MON-WED | 51 | Rs 27,177 | 2.77% | Rs 43,109 | 68.6% | 1.27 | Rs 533 | -Rs 18,810 | 260 |
| 2024 MON-WED | 53 | -Rs 58,914 | -5.88% | Rs 129,176 | 67.9% | 0.84 | -Rs 1,112 | -Rs 112,017 | 314 |
| 2024 THU-FRI | 1 | -Rs 1,813 | n/a | Rs 1,813 | 0.0% | 0.00 | -Rs 1,813 | -Rs 1,813 | 1 |
| 2025 MON-WED | 52 | Rs 205,948 | 20.99% | Rs 44,071 | 69.2% | 2.70 | Rs 3,961 | -Rs 26,517 | 200 |
| 2025 THU-FRI | 48 | -Rs 57,374 | -5.96% | Rs 71,983 | 52.1% | 0.63 | -Rs 1,195 | -Rs 24,952 | 79 |
| 2026 MON-WED | 23 | Rs 223,720 | n/a | Rs 53,554 | 78.3% | 3.31 | Rs 9,727 | -Rs 43,162 | 57 |
| 2026 THU-FRI | 18 | -Rs 24,063 | n/a | Rs 41,417 | 50.0% | 0.67 | -Rs 1,337 | -Rs 20,723 | 34 |

## Where the money goes

- Gross P/L Rs 694,323, costs + slippage-free charges Rs 244,969, slippage already inside gross (Rs 459,360).
- Overnight gap P/L (EOD mark → next 09:15 mark): Rs 781,242.
- Orders: 7656; adjustments 1861; adjustments blocked (no strike left before crossing) 2727.

## Worst 10 blocks

| Block | Entry | Exit | Expiry | Net P/L | Adjustments | Overnight P/L |
|---|---|---|---|---:|---:|---:|
| MON-WED | 2024-06-03 | 2024-06-05 | 2024-06-06 | -Rs 112,017 | 6 | -Rs 4,140 |
| MON-WED | 2024-01-23 | 2024-01-24 | 2024-01-25 | -Rs 48,784 | 6 | Rs 1,515 |
| MON-WED | 2026-02-02 | 2026-02-04 | 2026-02-10 | -Rs 43,162 | 5 | -Rs 70,755 |
| MON-WED | 2022-01-24 | 2022-01-27 | 2022-01-27 | -Rs 42,986 | 10 | -Rs 30,585 |
| MON-WED | 2024-11-11 | 2024-11-13 | 2024-11-14 | -Rs 34,955 | 12 | -Rs 90 |
| MON-WED | 2024-11-18 | 2024-11-21 | 2024-11-21 | -Rs 34,650 | 12 | Rs 2,790 |
| MON-WED | 2026-03-02 | 2026-03-04 | 2026-03-10 | -Rs 33,109 | 3 | -Rs 17,265 |
| MON-WED | 2022-08-29 | 2022-09-01 | 2022-09-01 | -Rs 30,391 | 6 | -Rs 1,815 |
| MON-WED | 2020-05-11 | 2020-05-13 | 2020-05-14 | -Rs 29,898 | 6 | -Rs 11,415 |
| MON-WED | 2020-12-21 | 2020-12-23 | 2020-12-24 | -Rs 29,810 | 10 | Rs 5,580 |

## Skipped blocks

- `MON-WED contract_not_in_dataset`: 3
- `THU-FRI contract_not_in_dataset`: 254

## Output files

- `office_days_strangle_2020_2026_d15_q300_slip0.2_blocks.csv` — one row per block
- `office_days_strangle_2020_2026_d15_q300_slip0.2_events.csv` — every fill
