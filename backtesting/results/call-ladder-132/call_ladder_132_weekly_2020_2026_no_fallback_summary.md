# NIFTY weekly call ladder 1:3:2

## Rules

- Expiry folders in the weekday spot calendar, 2020-01-01 through 2026-12-31; no expiry after the last spot session.
- Entry 4 spot sessions before expiry at 09:45; exact spot open, nearest 50, ties up.
- Holiday fallback: off. When that day is on or before the previous expiry (holiday week), enter 3 sessions before expiry instead.
- CE legs: buy 1 at ATM+200, sell 3 at ATM+400, buy 2 at ATM+600; fixed lot size 65 in every year.
- Entry uses exact minute open, else latest same-day close from 09:15 strictly before entry, flagged stale. All legs required; positive entry quotes only.
- Price-only MTM target Rs 1000, stop Rs 1000; excludes costs/slippage. Opens checked before closes, except entry open. High/low unused.
- Monitor the union of leg minutes on spot sessions, 09:15..15:29, from entry through scheduled exit. Missing legs carry their last known close, initialized to entry quotes.
- Gap fill mode: next-open. next-open judges each later session's first bar on its close and fills at the next open; session-open fills at the 09:15 open print.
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
| Trades | 257 |
| Skipped | 77 |
| Net | -Rs 47,958 |
| Gross | -Rs 6,774 |
| Costs | Rs 41,184 |
| CAGR | -9.73% |
| Max DD | Rs 49,034 |
| Max DD / capital | 49.03% |
| Win rate | 51.75% |
| Profit factor | 0.68 |
| Average | -Rs 187 |
| Average win | Rs 761 |
| Average loss | -Rs 1,203 |
| Best | 2020-06-11 (Rs 4,095) |
| Worst | 2024-06-06 (-Rs 3,443) |
| Longest losing streak | 5 |
| Average net entry debit/credit | -Rs 631 |
| Overlaps | 8 |
| Holiday-shifted entries | 0 |

## By year (expiry)

| Group | Count | Avg net | Total net | Win% | PF |
|---|---:|---:|---:|---:|---:|
| 2020 | 36 | -Rs 122 | -Rs 4,395 | 52.78 | 0.78 |
| 2021 | 38 | -Rs 49 | -Rs 1,880 | 60.53 | 0.90 |
| 2022 | 40 | -Rs 230 | -Rs 9,197 | 47.50 | 0.64 |
| 2023 | 37 | Rs 71 | Rs 2,634 | 67.57 | 1.17 |
| 2024 | 36 | -Rs 434 | -Rs 15,632 | 47.22 | 0.43 |
| 2025 | 52 | -Rs 294 | -Rs 15,292 | 38.46 | 0.52 |
| 2026 | 18 | -Rs 233 | -Rs 4,197 | 55.56 | 0.61 |

## By exit_reason

| Group | Count | Avg net | Total net | Win% | PF |
|---|---:|---:|---:|---:|---:|
| gap_stop | 12 | -Rs 1,656 | -Rs 19,869 | 8.33 | 0.02 |
| gap_target | 20 | Rs 950 | Rs 19,009 | 100.00 | inf |
| stop | 41 | -Rs 1,409 | -Rs 57,781 | 0.00 | 0.00 |
| stop_open | 16 | -Rs 1,397 | -Rs 22,359 | 0.00 | 0.00 |
| target | 81 | Rs 737 | Rs 59,697 | 100.00 | inf |
| target_open | 31 | Rs 714 | Rs 22,124 | 100.00 | inf |
| time_exit | 56 | -Rs 871 | -Rs 48,777 | 0.00 | 0.00 |

## By expiry weekday (Thursday era vs Tuesday era)

| Group | Count | Avg net | Total net | Win% | PF |
|---|---:|---:|---:|---:|---:|
| Monday | 2 | Rs 641 | Rs 1,282 | 100.00 | inf |
| Tuesday | 33 | -Rs 206 | -Rs 6,808 | 51.52 | 0.64 |
| Wednesday | 2 | -Rs 77 | -Rs 154 | 50.00 | 0.81 |
| Thursday | 220 | -Rs 192 | -Rs 42,278 | 51.36 | 0.67 |
| Friday | 0 | Rs 0 | Rs 0 | 0.00 | 0.00 |

## Net P/L distribution

| Bucket | Count |
|---|---:|
| < -2000 | 3 |
| -2000..-1000 | 89 |
| -1000..0 | 32 |
| 0..1000 | 124 |
| 1000..2000 | 6 |
| > 2000 | 3 |

Bucket lower bounds are inclusive; upper bounds exclusive, except 2000 belongs to 1000..2000.

## Top 10 worst trades

| Expiry | Entry | Exit | Reason | Net |
|---|---|---|---|---:|
| 2024-06-06 | 2024-05-31 | 2024-06-03T09:16:00+05:30 | gap_stop | -Rs 3,443 |
| 2025-05-15 | 2025-05-09 | 2025-05-12T09:16:00+05:30 | gap_stop | -Rs 2,371 |
| 2020-06-04 | 2020-05-29 | 2020-06-01T09:16:00+05:30 | gap_stop | -Rs 2,063 |
| 2025-08-21 | 2025-08-14 | 2025-08-18T09:16:00+05:30 | gap_stop | -Rs 1,847 |
| 2023-12-07 | 2023-12-01 | 2023-12-04T09:16:00+05:30 | gap_stop | -Rs 1,777 |
| 2026-05-26 | 2026-05-20 | 2026-05-21T09:16:00+05:30 | gap_stop | -Rs 1,716 |
| 2024-08-22 | 2024-08-16 | 2024-08-20T10:06:00+05:30 | stop | -Rs 1,708 |
| 2025-01-23 | 2025-01-17 | 2025-01-17T12:20:00+05:30 | stop | -Rs 1,687 |
| 2025-06-12 | 2025-06-06 | 2025-06-06T10:41:00+05:30 | stop | -Rs 1,653 |
| 2024-10-10 | 2024-10-04 | 2024-10-04T10:58:00+05:30 | stop_open | -Rs 1,565 |

## Top 10 best trades

| Expiry | Entry | Exit | Reason | Net |
|---|---|---|---|---:|
| 2020-06-11 | 2020-06-05 | 2020-06-08T09:15:00+05:30 | target | Rs 4,095 |
| 2025-02-06 | 2025-01-31 | 2025-02-03T09:16:00+05:30 | gap_target | Rs 2,713 |
| 2022-06-30 | 2022-06-24 | 2022-06-28T09:30:00+05:30 | target_open | Rs 2,343 |
| 2022-02-24 | 2022-02-18 | 2022-02-21T09:15:00+05:30 | target | Rs 1,818 |
| 2025-12-23 | 2025-12-17 | 2025-12-22T09:16:00+05:30 | gap_target | Rs 1,502 |
| 2023-08-24 | 2023-08-18 | 2023-08-24T09:16:00+05:30 | gap_target | Rs 1,342 |
| 2021-05-27 | 2021-05-21 | 2021-05-25T09:16:00+05:30 | gap_target | Rs 1,157 |
| 2023-07-06 | 2023-06-30 | 2023-07-03T09:16:00+05:30 | gap_target | Rs 1,025 |
| 2025-03-06 | 2025-02-28 | 2025-03-05T12:32:00+05:30 | target | Rs 1,012 |
| 2022-10-20 | 2022-10-14 | 2022-10-18T09:16:00+05:30 | gap_target | Rs 978 |

## Skip reason counts

| Reason | Count |
|---|---:|
| missing_contract_file | 1 |
| missing_entry_candle | 72 |
| missing_spot_entry | 4 |
