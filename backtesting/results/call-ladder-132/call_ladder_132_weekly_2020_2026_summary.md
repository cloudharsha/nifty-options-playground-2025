# NIFTY weekly call ladder 1:3:2

## Rules

- Expiry folders in the weekday spot calendar, 2020-01-01 through 2026-12-31; no expiry after the last spot session.
- Entry 4 spot sessions before expiry at 09:45; exact spot open, nearest 50, ties up.
- Holiday fallback: on. When that day is on or before the previous expiry (holiday week), enter 3 sessions before expiry instead.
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
| Trades | 319 |
| Skipped | 15 |
| Net | -Rs 73,547 |
| Gross | -Rs 22,997 |
| Costs | Rs 50,550 |
| CAGR | -18.81% |
| Max DD | Rs 74,258 |
| Max DD / capital | 74.26% |
| Win rate | 50.78% |
| Profit factor | 0.62 |
| Average | -Rs 231 |
| Average win | Rs 754 |
| Average loss | -Rs 1,246 |
| Best | 2020-06-11 (Rs 4,095) |
| Worst | 2020-04-09 (-Rs 6,624) |
| Longest losing streak | 6 |
| Average net entry debit/credit | -Rs 686 |
| Overlaps | 1 |
| Holiday-shifted entries | 81 |

## By year (expiry)

| Group | Count | Avg net | Total net | Win% | PF |
|---|---:|---:|---:|---:|---:|
| 2020 | 45 | -Rs 270 | -Rs 12,167 | 51.11 | 0.61 |
| 2021 | 51 | -Rs 144 | -Rs 7,324 | 56.86 | 0.73 |
| 2022 | 52 | -Rs 214 | -Rs 11,133 | 48.08 | 0.65 |
| 2023 | 51 | Rs 13 | Rs 673 | 64.71 | 1.03 |
| 2024 | 50 | -Rs 357 | -Rs 17,848 | 50.00 | 0.49 |
| 2025 | 52 | -Rs 286 | -Rs 14,850 | 40.38 | 0.54 |
| 2026 | 18 | -Rs 606 | -Rs 10,900 | 33.33 | 0.26 |

## By exit_reason

| Group | Count | Avg net | Total net | Win% | PF |
|---|---:|---:|---:|---:|---:|
| gap_stop | 16 | -Rs 1,638 | -Rs 26,207 | 6.25 | 0.02 |
| gap_target | 22 | Rs 961 | Rs 21,134 | 100.00 | inf |
| stop | 55 | -Rs 1,490 | -Rs 81,929 | 0.00 | 0.00 |
| stop_open | 16 | -Rs 1,396 | -Rs 22,335 | 0.00 | 0.00 |
| target | 99 | Rs 733 | Rs 72,534 | 100.00 | inf |
| target_open | 40 | Rs 701 | Rs 28,031 | 100.00 | inf |
| time_exit | 71 | -Rs 912 | -Rs 64,775 | 0.00 | 0.00 |

## By expiry weekday (Thursday era vs Tuesday era)

| Group | Count | Avg net | Total net | Win% | PF |
|---|---:|---:|---:|---:|---:|
| Monday | 2 | -Rs 181 | -Rs 361 | 50.00 | 0.64 |
| Tuesday | 33 | -Rs 328 | -Rs 10,816 | 45.45 | 0.51 |
| Wednesday | 12 | -Rs 133 | -Rs 1,598 | 58.33 | 0.74 |
| Thursday | 272 | -Rs 223 | -Rs 60,772 | 51.10 | 0.64 |
| Friday | 0 | Rs 0 | Rs 0 | 0.00 | 0.00 |

## Net P/L distribution

| Bucket | Count |
|---|---:|
| < -2000 | 5 |
| -2000..-1000 | 115 |
| -1000..0 | 37 |
| 0..1000 | 151 |
| 1000..2000 | 8 |
| > 2000 | 3 |

Bucket lower bounds are inclusive; upper bounds exclusive, except 2000 belongs to 1000..2000.

## Top 10 worst trades

| Expiry | Entry | Exit | Reason | Net |
|---|---|---|---|---:|
| 2020-04-09 | 2020-04-03 | 2020-04-07T09:15:00+05:30 | stop | -Rs 6,624 |
| 2024-06-06 | 2024-05-31 | 2024-06-03T09:16:00+05:30 | gap_stop | -Rs 3,443 |
| 2025-05-15 | 2025-05-09 | 2025-05-12T09:16:00+05:30 | gap_stop | -Rs 2,371 |
| 2025-04-17 | 2025-04-11 | 2025-04-15T09:16:00+05:30 | gap_stop | -Rs 2,207 |
| 2020-06-04 | 2020-05-29 | 2020-06-01T09:16:00+05:30 | gap_stop | -Rs 2,063 |
| 2023-12-07 | 2023-12-01 | 2023-12-04T09:16:00+05:30 | gap_stop | -Rs 1,777 |
| 2021-05-12 | 2021-05-07 | 2021-05-11T09:16:00+05:30 | gap_stop | -Rs 1,719 |
| 2026-05-26 | 2026-05-20 | 2026-05-21T09:16:00+05:30 | gap_stop | -Rs 1,716 |
| 2024-08-22 | 2024-08-16 | 2024-08-20T10:06:00+05:30 | stop | -Rs 1,708 |
| 2025-01-23 | 2025-01-17 | 2025-01-17T12:20:00+05:30 | stop | -Rs 1,687 |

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
| 2020-11-19 | 2020-11-13 | 2020-11-17T09:16:00+05:30 | gap_target | Rs 1,091 |
| 2022-03-24 | 2022-03-21 | 2022-03-23T09:16:00+05:30 | gap_target | Rs 1,060 |
| 2023-07-06 | 2023-06-30 | 2023-07-03T09:16:00+05:30 | gap_target | Rs 1,025 |

## Skip reason counts

| Reason | Count |
|---|---:|
| missing_contract_file | 1 |
| missing_entry_candle | 10 |
| missing_spot_entry | 4 |
