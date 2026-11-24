# NIFTY short strangle intraday

## Rules

- Period: 2020-01-01 to 2026-12-31; weekdays present in spot data only.
- Entry 09:45: spot bar open rounded to nearest 50 (ties up); CE ATM + 800, PE ATM - 800.
- First expiry on or after trade date, including expiry day. Trading DTE counts spot sessions after trade date through expiry, using the full spot calendar.
- Option entry is exact minute open, else latest same-day close from 09:15 strictly before entry; no later quote is eligible. Both legs required.
- Independent resting stops at entry quote × 2: gap fills at open, intrabar touch at stop. Scan entry inclusive, exit exclusive.
- Exit 15:15 open; else latest same-day close before exit, else entry quote. Stale quote proxies execute at scheduled entry/exit times.
- Slippage 0.5 points against each fill; sell floor 0.05.
- Quantity: expiry lot size × 1 lots. Lot sizes: 75 through 2021-10-06; 50 through 2024-04-25; 25 through 2024-11-21; 75 through 2025-12-30; then 65.
- Four orders/day: Rs 20 brokerage each, exchange 0.0003503, SEBI 0.000001, buy stamp 0.00003; GST 18% on brokerage + exchange + SEBI.
- Sell STT: 0.0005 through 2023-03-31; 0.000625 through 2024-09-30; 0.001 through 2026-03-31; then 0.0015.
- Fixed capital Rs 300,000; no compounding of quantity. CAGR uses first to last traded date / 365.25; zero for fewer than two distinct trade dates. Drawdown includes initial zero profit.

## Overall

| Metric | Value |
|---|---:|
| Traded | 1523 |
| Skipped | 75 |
| Net | -Rs 241,311 |
| Gross | -Rs 96,007 |
| Costs | Rs 145,304 |
| CAGR | -22.33% |
| Max DD | Rs 241,311 |
| Max DD / capital | 80.44% |
| Win rate | 10.31% |
| Profit factor | 0.20 |
| Average/day | -Rs 158 |
| Average win | Rs 378 |
| Average loss | -Rs 220 |
| Best day | 2025-01-31 (Rs 4,186) |
| Worst day | 2020-03-16 (-Rs 8,351) |
| Longest losing streak | 110 |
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
| 2020 | 211 | -Rs 41,939 | 8.53 | 0.26 | -Rs 199 | 37 | 27 | 3.77 | 8.16 |
| 2021 | 247 | -Rs 40,295 | 10.12 | 0.14 | -Rs 163 | 12 | 21 | 1.93 | 4.82 |
| 2022 | 247 | -Rs 31,189 | 11.74 | 0.17 | -Rs 126 | 20 | 23 | 2.61 | 6.47 |
| 2023 | 242 | -Rs 38,041 | 2.07 | 0.02 | -Rs 157 | 15 | 14 | 1.40 | 2.28 |
| 2024 | 245 | -Rs 32,358 | 8.98 | 0.17 | -Rs 132 | 26 | 34 | 4.46 | 7.10 |
| 2025 | 242 | -Rs 41,233 | 14.88 | 0.23 | -Rs 170 | 16 | 17 | 3.65 | 6.62 |
| 2026 | 89 | -Rs 16,256 | 24.72 | 0.43 | -Rs 183 | 8 | 9 | 14.48 | 24.15 |

## By weekday

| Group | Trades | Net | Win% | PF | Avg | CE-SL | PE-SL | Avg CE premium | Avg PE premium |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Monday | 306 | -Rs 58,015 | 12.09 | 0.17 | -Rs 190 | 26 | 25 | 4.43 | 9.09 |
| Tuesday | 308 | -Rs 39,588 | 12.01 | 0.26 | -Rs 129 | 19 | 27 | 3.26 | 5.80 |
| Wednesday | 306 | -Rs 49,396 | 5.56 | 0.15 | -Rs 161 | 22 | 26 | 2.99 | 5.17 |
| Thursday | 307 | -Rs 39,958 | 4.56 | 0.13 | -Rs 130 | 47 | 31 | 1.86 | 2.71 |
| Friday | 296 | -Rs 54,355 | 17.57 | 0.26 | -Rs 184 | 20 | 36 | 5.65 | 12.08 |

## By dte_trading

| Group | Trades | Net | Win% | PF | Avg | CE-SL | PE-SL | Avg CE premium | Avg PE premium |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 323 | -Rs 44,329 | 1.86 | 0.02 | -Rs 137 | 49 | 30 | 0.72 | 0.74 |
| 1 | 321 | -Rs 54,928 | 3.74 | 0.10 | -Rs 171 | 23 | 26 | 1.77 | 3.38 |
| 2 | 320 | -Rs 44,598 | 13.12 | 0.30 | -Rs 139 | 18 | 34 | 3.87 | 7.23 |
| 3 | 316 | -Rs 57,228 | 15.19 | 0.18 | -Rs 181 | 26 | 27 | 4.41 | 9.19 |
| 4+ | 243 | -Rs 40,229 | 20.16 | 0.34 | -Rs 166 | 18 | 28 | 8.58 | 16.51 |

## Top 10 worst days

| Date | Net | CE exit | PE exit |
|---|---:|---|---|
| 2020-03-16 | -Rs 8,351 | day_close | sl |
| 2026-03-11 | -Rs 3,649 | day_close | sl |
| 2025-04-08 | -Rs 3,259 | sl | sl |
| 2020-03-18 | -Rs 2,759 | day_close | sl |
| 2026-03-06 | -Rs 2,673 | day_close | sl |
| 2025-05-02 | -Rs 2,448 | day_close | sl |
| 2026-03-13 | -Rs 2,186 | day_close | sl |
| 2025-04-25 | -Rs 1,811 | day_close | sl |
| 2024-06-04 | -Rs 1,620 | day_close | sl |
| 2024-12-13 | -Rs 1,605 | sl | sl |

## Skip reason counts

| Reason | Days |
|---|---:|
| missing_contract_file | 20 |
| missing_entry_candle | 50 |
| missing_spot_entry | 5 |
