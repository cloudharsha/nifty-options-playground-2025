# NIFTY short strangle intraday

## Rules

- Period: 2020-01-01 to 2026-12-31; weekdays present in spot data only.
- Entry 09:45: spot bar open rounded to nearest 50 (ties up); CE ATM + 800, PE ATM - 800.
- First expiry on or after trade date, including expiry day. Trading DTE counts spot sessions after trade date through expiry, using the full spot calendar.
- Option entry is exact minute open, else latest same-day close from 09:15 strictly before entry; no later quote is eligible. Both legs required.
- Independent resting stops at entry quote × 2: gap fills at open, intrabar touch at stop. Scan entry inclusive, exit exclusive.
- Exit 15:15 open; else latest same-day close before exit, else entry quote. Stale quote proxies execute at scheduled entry/exit times.
- Slippage 0.25 points against each fill; sell floor 0.05.
- Quantity: expiry lot size × 1 lots. Lot sizes: 75 through 2021-10-06; 50 through 2024-04-25; 25 through 2024-11-21; 75 through 2025-12-30; then 65.
- Four orders/day: Rs 20 brokerage each, exchange 0.0003503, SEBI 0.000001, buy stamp 0.00003; GST 18% on brokerage + exchange + SEBI.
- Sell STT: 0.0005 through 2023-03-31; 0.000625 through 2024-09-30; 0.001 through 2026-03-31; then 0.0015.
- Fixed capital Rs 300,000; no compounding of quantity. CAGR uses first to last traded date / 365.25; zero for fewer than two distinct trade dates. Drawdown includes initial zero profit.

## Overall

| Metric | Value |
|---|---:|
| Traded | 1523 |
| Skipped | 75 |
| Net | -Rs 154,228 |
| Gross | -Rs 8,897 |
| Costs | Rs 145,330 |
| CAGR | -10.58% |
| Max DD | Rs 154,228 |
| Max DD / capital | 51.41% |
| Win rate | 15.50% |
| Profit factor | 0.32 |
| Average/day | -Rs 101 |
| Average win | Rs 304 |
| Average loss | -Rs 175 |
| Best day | 2025-01-31 (Rs 4,261) |
| Worst day | 2020-03-16 (-Rs 8,276) |
| Longest losing streak | 94 |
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
| 2020 | 211 | -Rs 27,789 | 11.85 | 0.37 | -Rs 132 | 37 | 27 | 3.77 | 8.16 |
| 2021 | 247 | -Rs 23,899 | 17.41 | 0.27 | -Rs 97 | 12 | 21 | 1.93 | 4.82 |
| 2022 | 247 | -Rs 19,099 | 16.60 | 0.29 | -Rs 77 | 20 | 23 | 2.61 | 6.47 |
| 2023 | 242 | -Rs 26,359 | 3.31 | 0.04 | -Rs 109 | 15 | 14 | 1.40 | 2.28 |
| 2024 | 245 | -Rs 23,392 | 14.29 | 0.26 | -Rs 95 | 26 | 34 | 4.46 | 7.10 |
| 2025 | 242 | -Rs 23,214 | 22.31 | 0.40 | -Rs 96 | 16 | 17 | 3.65 | 6.62 |
| 2026 | 89 | -Rs 10,475 | 33.71 | 0.57 | -Rs 118 | 8 | 9 | 14.48 | 24.15 |

## By weekday

| Group | Trades | Net | Win% | PF | Avg | CE-SL | PE-SL | Avg CE premium | Avg PE premium |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Monday | 306 | -Rs 39,783 | 17.97 | 0.27 | -Rs 130 | 26 | 25 | 4.43 | 9.09 |
| Tuesday | 308 | -Rs 21,269 | 17.53 | 0.44 | -Rs 69 | 19 | 27 | 3.26 | 5.80 |
| Wednesday | 306 | -Rs 31,407 | 10.13 | 0.24 | -Rs 103 | 22 | 26 | 2.99 | 5.17 |
| Thursday | 307 | -Rs 24,953 | 8.47 | 0.23 | -Rs 81 | 47 | 31 | 1.86 | 2.71 |
| Friday | 296 | -Rs 36,815 | 23.65 | 0.38 | -Rs 124 | 20 | 36 | 5.65 | 12.08 |

## By dte_trading

| Group | Trades | Net | Win% | PF | Avg | CE-SL | PE-SL | Avg CE premium | Avg PE premium |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 323 | -Rs 28,457 | 6.50 | 0.06 | -Rs 88 | 49 | 30 | 0.72 | 0.74 |
| 1 | 321 | -Rs 35,959 | 7.48 | 0.16 | -Rs 112 | 23 | 26 | 1.77 | 3.38 |
| 2 | 320 | -Rs 25,597 | 17.19 | 0.47 | -Rs 80 | 18 | 34 | 3.87 | 7.23 |
| 3 | 316 | -Rs 38,486 | 23.10 | 0.30 | -Rs 122 | 26 | 27 | 4.41 | 9.19 |
| 4+ | 243 | -Rs 25,729 | 25.93 | 0.48 | -Rs 106 | 18 | 28 | 8.58 | 16.51 |

## Top 10 worst days

| Date | Net | CE exit | PE exit |
|---|---:|---|---|
| 2020-03-16 | -Rs 8,276 | day_close | sl |
| 2026-03-11 | -Rs 3,584 | day_close | sl |
| 2025-04-08 | -Rs 3,184 | sl | sl |
| 2020-03-18 | -Rs 2,684 | day_close | sl |
| 2026-03-06 | -Rs 2,608 | day_close | sl |
| 2025-05-02 | -Rs 2,373 | day_close | sl |
| 2026-03-13 | -Rs 2,121 | day_close | sl |
| 2025-04-25 | -Rs 1,736 | day_close | sl |
| 2024-06-04 | -Rs 1,595 | day_close | sl |
| 2024-12-13 | -Rs 1,530 | sl | sl |

## Skip reason counts

| Reason | Days |
|---|---:|
| missing_contract_file | 20 |
| missing_entry_candle | 50 |
| missing_spot_entry | 5 |
