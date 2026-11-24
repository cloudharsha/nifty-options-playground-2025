# NIFTY weekly call ladder 1:3:2

## Rules

- Expiry folders in the weekday spot calendar, 2020-01-01 through 2026-12-31; no expiry after the last spot session.
- Entry 4 spot sessions before expiry at 09:45; exact spot open, nearest 50, ties up.
- Holiday fallback: on. When that day is on or before the previous expiry (holiday week), enter 3 sessions before expiry instead.
- CE legs: buy 1 at ATM+200, sell 3 at ATM+400, buy 2 at ATM+600; fixed lot size 65 in every year.
- Entry uses exact minute open, else latest same-day close from 09:15 strictly before entry, flagged stale. All legs required; positive entry quotes only.
- Price-only MTM target Rs 1000, stop Rs 1000; excludes costs/slippage. Opens checked before closes, except entry open. High/low unused.
- Monitor the union of leg minutes on spot sessions, 09:15..15:29, from entry through scheduled exit. Missing legs carry their last known close, initialized to entry quotes.
- Gap fill mode: session-open. next-open judges each later session's first bar on its close and fills at the next open; session-open fills at the 09:15 open print.
- First bar of each later session captures gaps. Close breaches execute all legs at next timestamp opens, never at the triggering bar open. Last close breaches use that close with _last reason.
- Scheduled expiry exit at 15:15 open after open-trigger check; if absent for every leg, use last known closes at scheduled exit (time_exit_stale). No later bars are used.
- Slippage 0.25 against every fill: buys add, sells subtract with floor 0.05. MTM at trigger can differ from execution P/L; overshoot is magnitude beyond the breached threshold.
- Six orders: Rs 20 brokerage/order; exchange 0.0003503, SEBI 0.000001, buy stamp 0.00003; GST 18% on brokerage + exchange + SEBI.
- Sell STT: 0.0005 through 2023-03-31; 0.000625 through 2024-09-30; 0.001 through 2026-03-31; then 0.0015. Costs use each order's actual trade date.
- Net entry points = signed fill cashflow per one lot-size unit; rupees = points × lot size. Debit negative, credit positive; excludes fees.
- Days held counts elapsed spot sessions (same-day exit = 0). Independent cycles may overlap; overlap counts entry on/before previous traded cycle's exit date.
- Fixed capital Rs 100,000; no position compounding. CAGR uses first entry to last exit / 365.25 (zero for zero span). Max DD includes initial zero and orders realized P/L by exit time; CSV cumulative net follows expiry order.

## Overall

| Metric | Value |
|---|---:|
| Trades | 319 |
| Skipped | 15 |
| Net | -Rs 77,468 |
| Gross | -Rs 26,798 |
| Costs | Rs 50,670 |
| CAGR | -20.82% |
| Max DD | Rs 78,179 |
| Max DD / capital | 78.18% |
| Win rate | 50.78% |
| Profit factor | 0.67 |
| Average | -Rs 243 |
| Average win | Rs 980 |
| Average loss | -Rs 1,505 |
| Best | 2021-11-18 (Rs 8,929) |
| Worst | 2025-04-17 (-Rs 13,929) |
| Longest losing streak | 9 |
| Average net entry debit/credit | -Rs 686 |
| Overlaps | 1 |
| Holiday-shifted entries | 81 |

## By year (expiry)

| Group | Count | Avg net | Total net | Win% | PF |
|---|---:|---:|---:|---:|---:|
| 2020 | 45 | -Rs 332 | -Rs 14,931 | 46.67 | 0.63 |
| 2021 | 51 | -Rs 101 | -Rs 5,150 | 54.90 | 0.85 |
| 2022 | 52 | -Rs 23 | -Rs 1,171 | 53.85 | 0.96 |
| 2023 | 51 | Rs 100 | Rs 5,111 | 66.67 | 1.24 |
| 2024 | 50 | -Rs 533 | -Rs 26,628 | 46.00 | 0.39 |
| 2025 | 52 | -Rs 460 | -Rs 23,934 | 42.31 | 0.49 |
| 2026 | 18 | -Rs 598 | -Rs 10,764 | 33.33 | 0.34 |

## By exit_reason

| Group | Count | Avg net | Total net | Win% | PF |
|---|---:|---:|---:|---:|---:|
| gap_stop | 32 | -Rs 2,643 | -Rs 84,590 | 3.12 | 0.00 |
| gap_target | 58 | Rs 1,436 | Rs 83,292 | 100.00 | inf |
| stop | 49 | -Rs 1,505 | -Rs 73,764 | 0.00 | 0.00 |
| stop_open | 13 | -Rs 1,385 | -Rs 18,010 | 0.00 | 0.00 |
| target | 73 | Rs 758 | Rs 55,321 | 100.00 | inf |
| target_open | 30 | Rs 658 | Rs 19,752 | 100.00 | inf |
| time_exit | 64 | -Rs 929 | -Rs 59,469 | 0.00 | 0.00 |

## By expiry weekday (Thursday era vs Tuesday era)

| Group | Count | Avg net | Total net | Win% | PF |
|---|---:|---:|---:|---:|---:|
| Monday | 2 | -Rs 181 | -Rs 361 | 50.00 | 0.64 |
| Tuesday | 33 | -Rs 94 | -Rs 3,091 | 48.48 | 0.86 |
| Wednesday | 12 | -Rs 632 | -Rs 7,586 | 50.00 | 0.34 |
| Thursday | 272 | -Rs 244 | -Rs 66,430 | 51.10 | 0.67 |
| Friday | 0 | Rs 0 | Rs 0 | 0.00 | 0.00 |

## Net P/L distribution

| Bucket | Count |
|---|---:|
| < -2000 | 14 |
| -2000..-1000 | 111 |
| -1000..0 | 32 |
| 0..1000 | 133 |
| 1000..2000 | 18 |
| > 2000 | 11 |

Bucket lower bounds are inclusive; upper bounds exclusive, except 2000 belongs to 1000..2000.

## Top 10 worst trades

| Expiry | Entry | Exit | Reason | Net |
|---|---|---|---|---:|
| 2025-04-17 | 2025-04-11 | 2025-04-15T09:15:00+05:30 | gap_stop | -Rs 13,929 |
| 2024-06-06 | 2024-05-31 | 2024-06-03T09:15:00+05:30 | gap_stop | -Rs 8,115 |
| 2020-04-09 | 2020-04-03 | 2020-04-07T09:15:00+05:30 | stop | -Rs 6,624 |
| 2025-05-15 | 2025-05-09 | 2025-05-12T09:15:00+05:30 | gap_stop | -Rs 4,811 |
| 2021-04-01 | 2021-03-26 | 2021-03-30T09:15:00+05:30 | gap_stop | -Rs 4,231 |
| 2020-05-14 | 2020-05-08 | 2020-05-13T09:15:00+05:30 | gap_stop | -Rs 4,137 |
| 2021-03-10 | 2021-03-05 | 2021-03-08T09:15:00+05:30 | gap_stop | -Rs 3,904 |
| 2020-06-04 | 2020-05-29 | 2020-06-01T09:15:00+05:30 | gap_stop | -Rs 3,431 |
| 2026-05-26 | 2026-05-20 | 2026-05-21T09:15:00+05:30 | gap_stop | -Rs 3,354 |
| 2022-03-31 | 2022-03-25 | 2022-03-28T09:15:00+05:30 | gap_stop | -Rs 2,370 |

## Top 10 best trades

| Expiry | Entry | Exit | Reason | Net |
|---|---|---|---|---:|
| 2021-11-18 | 2021-11-12 | 2021-11-15T09:15:00+05:30 | gap_target | Rs 8,929 |
| 2025-09-09 | 2025-09-03 | 2025-09-04T09:15:00+05:30 | gap_target | Rs 6,338 |
| 2020-11-19 | 2020-11-13 | 2020-11-17T09:15:00+05:30 | gap_target | Rs 5,655 |
| 2020-06-11 | 2020-06-05 | 2020-06-08T09:15:00+05:30 | target | Rs 4,095 |
| 2022-01-20 | 2022-01-14 | 2022-01-17T09:15:00+05:30 | gap_target | Rs 3,017 |
| 2022-03-24 | 2022-03-21 | 2022-03-23T09:15:00+05:30 | gap_target | Rs 2,741 |
| 2022-05-26 | 2022-05-20 | 2022-05-23T09:15:00+05:30 | gap_target | Rs 2,461 |
| 2020-10-22 | 2020-10-16 | 2020-10-19T09:15:00+05:30 | gap_target | Rs 2,357 |
| 2022-06-30 | 2022-06-24 | 2022-06-28T09:15:00+05:30 | gap_target | Rs 2,343 |
| 2026-03-17 | 2026-03-11 | 2026-03-12T09:15:00+05:30 | gap_target | Rs 2,009 |

## Skip reason counts

| Reason | Count |
|---|---:|
| missing_contract_file | 1 |
| missing_entry_candle | 10 |
| missing_spot_entry | 4 |
