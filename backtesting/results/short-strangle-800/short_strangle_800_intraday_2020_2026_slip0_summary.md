# NIFTY short strangle intraday

## Rules

- Period: 2020-01-01 to 2026-12-31; weekdays present in spot data only.
- Entry 09:45: spot bar open rounded to nearest 50 (ties up); CE ATM + 800, PE ATM - 800.
- First expiry on or after trade date, including expiry day. Trading DTE counts spot sessions after trade date through expiry, using the full spot calendar.
- Option entry is exact minute open, else latest same-day close from 09:15 strictly before entry; no later quote is eligible. Both legs required.
- Independent resting stops at entry quote × 2: gap fills at open, intrabar touch at stop. Scan entry inclusive, exit exclusive.
- Exit 15:15 open; else latest same-day close before exit, else entry quote. Stale quote proxies execute at scheduled entry/exit times.
- Slippage 0 points against each fill; sell floor 0.05.
- Quantity: expiry lot size × 1 lots. Lot sizes: 75 through 2021-10-06; 50 through 2024-04-25; 25 through 2024-11-21; 75 through 2025-12-30; then 65.
- Four orders/day: Rs 20 brokerage each, exchange 0.0003503, SEBI 0.000001, buy stamp 0.00003; GST 18% on brokerage + exchange + SEBI.
- Sell STT: 0.0005 through 2023-03-31; 0.000625 through 2024-09-30; 0.001 through 2026-03-31; then 0.0015.
- Fixed capital Rs 300,000; no compounding of quantity. CAGR uses first to last traded date / 365.25; zero for fewer than two distinct trade dates. Drawdown includes initial zero profit.

## Overall

| Metric | Value |
|---|---:|
| Traded | 1523 |
| Skipped | 75 |
| Net | -Rs 64,764 |
| Gross | Rs 80,595 |
| Costs | Rs 145,359 |
| CAGR | -3.70% |
| Max DD | Rs 64,764 |
| Max DD / capital | 21.59% |
| Win rate | 28.50% |
| Profit factor | 0.59 |
| Average/day | -Rs 43 |
| Average win | Rs 212 |
| Average loss | -Rs 144 |
| Best day | 2025-01-31 (Rs 4,336) |
| Worst day | 2020-03-16 (-Rs 8,201) |
| Longest losing streak | 67 |
| Average CE entry premium | 3.62 |
| Average PE entry premium | 6.93 |
| CE SL hits | 134 |
| PE SL hits | 145 |
| Both-SL days | 20 |
| gap_sl count | 16 |
| Stale entries (legs) | 179 |

## By year

| Group | Trades | Net | Win% | PF | Avg | CE-SL | PE-SL | Avg CE premium | Avg PE premium |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 211 | -Rs 12,897 | 23.70 | 0.60 | -Rs 61 | 37 | 27 | 3.77 | 8.16 |
| 2021 | 247 | -Rs 6,988 | 35.63 | 0.65 | -Rs 28 | 12 | 21 | 1.93 | 4.82 |
| 2022 | 247 | -Rs 6,754 | 26.72 | 0.61 | -Rs 27 | 20 | 23 | 2.61 | 6.47 |
| 2023 | 242 | -Rs 14,313 | 7.02 | 0.10 | -Rs 59 | 15 | 14 | 1.40 | 2.28 |
| 2024 | 245 | -Rs 14,035 | 22.45 | 0.42 | -Rs 57 | 26 | 34 | 4.46 | 7.10 |
| 2025 | 242 | -Rs 5,083 | 49.17 | 0.81 | -Rs 21 | 16 | 17 | 3.65 | 6.62 |
| 2026 | 89 | -Rs 4,693 | 43.82 | 0.77 | -Rs 53 | 8 | 9 | 14.48 | 24.15 |

## By weekday

| Group | Trades | Net | Win% | PF | Avg | CE-SL | PE-SL | Avg CE premium | Avg PE premium |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Monday | 306 | -Rs 21,544 | 29.74 | 0.47 | -Rs 70 | 26 | 25 | 4.43 | 9.09 |
| Tuesday | 308 | -Rs 2,920 | 35.39 | 0.88 | -Rs 9 | 19 | 27 | 3.26 | 5.80 |
| Wednesday | 306 | -Rs 13,199 | 23.53 | 0.50 | -Rs 43 | 22 | 26 | 2.99 | 5.17 |
| Thursday | 307 | -Rs 7,825 | 18.89 | 0.56 | -Rs 25 | 47 | 31 | 1.86 | 2.71 |
| Friday | 296 | -Rs 19,276 | 35.14 | 0.59 | -Rs 65 | 20 | 36 | 5.65 | 12.08 |

## By dte_trading

| Group | Trades | Net | Win% | PF | Avg | CE-SL | PE-SL | Avg CE premium | Avg PE premium |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 323 | -Rs 10,328 | 20.74 | 0.31 | -Rs 32 | 49 | 30 | 0.72 | 0.74 |
| 1 | 321 | -Rs 16,896 | 21.18 | 0.36 | -Rs 53 | 23 | 26 | 1.77 | 3.38 |
| 2 | 320 | -Rs 6,573 | 30.00 | 0.80 | -Rs 21 | 18 | 34 | 3.87 | 7.23 |
| 3 | 316 | -Rs 19,737 | 34.81 | 0.53 | -Rs 62 | 26 | 27 | 4.41 | 9.19 |
| 4+ | 243 | -Rs 11,229 | 38.27 | 0.72 | -Rs 46 | 18 | 28 | 8.58 | 16.51 |

## Top 10 worst days

| Date | Net | CE exit | PE exit |
|---|---:|---|---|
| 2020-03-16 | -Rs 8,201 | day_close | sl |
| 2026-03-11 | -Rs 3,519 | day_close | sl |
| 2025-04-08 | -Rs 3,109 | sl | sl |
| 2020-03-18 | -Rs 2,609 | day_close | sl |
| 2026-03-06 | -Rs 2,543 | day_close | sl |
| 2025-05-02 | -Rs 2,298 | day_close | sl |
| 2026-03-13 | -Rs 2,056 | day_close | sl |
| 2025-04-25 | -Rs 1,661 | day_close | sl |
| 2024-06-04 | -Rs 1,570 | day_close | sl |
| 2024-12-13 | -Rs 1,455 | sl | sl |

## Skip reason counts

| Reason | Days |
|---|---:|
| missing_contract_file | 20 |
| missing_entry_candle | 50 |
| missing_spot_entry | 5 |
