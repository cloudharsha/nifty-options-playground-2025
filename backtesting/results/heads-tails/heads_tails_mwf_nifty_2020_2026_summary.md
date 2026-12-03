# Heads & Tails (coin flip) on Mon, Wed, Fri only — NIFTY weekly, 2020-01-01 → 2026-06-15

Script: `backtesting/python/heads-tails/run_heads_tails_mwf_2020_2026.py`

- 09:30 coin flip → sell one ATM leg of the nearest NIFTY weekly; stop at +SL %, target −50 % or none; if stopped before 12:00, sell the opposite ATM leg at 12:00 with the same rules; all out at 15:20.
- 1 NIFTY lot by expiry era (75/50/25/75/65), full statutory costs, 0.5 pt slippage per fill. Capital base Rs 250,000. 20 coin-flip seeds; the table shows the seed mean and range.
- 942 sessions used; skipped {'missing_spot': 1, 'missing_contract_or_candle': 11}. Tags: 15 NIFTY-expiry (holiday shifts), 15 SENSEX-expiry, 912 plain.
- bps = net per share ÷ spot × 10⁴ (comparable across lot-size eras); t = seed-mean bps ÷ its standard error.

## Grid (all Mon/Wed/Fri sessions, 1 lot, full costs)

| Cell | Mean net | Seed range | Seeds > 0 | Mean max DD | Mean bps | t | Win % | Mean losing yrs | Mean loss streak |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| SL 20% / T 50% / re-entry | −Rs 6,043 | −Rs 155,556 … Rs 99,605 | 9/20 | Rs 96,275 | +0.18 | +0.2 | 45.7 | 3.1 | 11.4 |
| SL 20% / T 50% / no re-entry | −Rs 29,450 | −Rs 147,722 … Rs 101,116 | 6/20 | Rs 101,932 | -0.08 | -0.1 | 36.1 | 4.0 | 15.6 |
| SL 20% / no target / re-entry | Rs 20,001 | −Rs 136,742 … Rs 144,046 | 15/20 | Rs 103,186 | +0.58 | +0.6 | 44.3 | 3.2 | 11.8 |
| SL 20% / no target / no re-entry | −Rs 6,737 | −Rs 137,959 … Rs 126,581 | 9/20 | Rs 106,913 | +0.25 | +0.3 | 34.8 | 3.5 | 16.6 |
| SL 30% / T 50% / re-entry | Rs 35,735 | −Rs 98,755 … Rs 140,853 | 15/20 | Rs 104,711 | +0.51 | +0.6 | 48.7 | 3.1 | 10.6 |
| SL 30% / T 50% / no re-entry | −Rs 13,441 | −Rs 184,921 … Rs 118,417 | 8/20 | Rs 108,656 | +0.01 | +0.0 | 44.6 | 3.5 | 11.6 |
| SL 30% / no target / re-entry | Rs 62,148 | −Rs 72,950 … Rs 186,821 | 16/20 | Rs 110,512 | +0.96 | +1.0 | 47.5 | 3.2 | 9.8 |
| SL 30% / no target / no re-entry | Rs 9,882 | −Rs 166,522 … Rs 148,806 | 10/20 | Rs 113,345 | +0.39 | +0.4 | 43.2 | 3.5 | 12.2 |
| SL 40% / T 50% / re-entry | Rs 57,562 | −Rs 127,110 … Rs 211,362 | 14/20 | Rs 96,213 | +0.50 | +0.5 | 51.9 | 3.0 | 8.9 |
| SL 40% / T 50% / no re-entry | Rs 6,435 | −Rs 198,984 … Rs 156,913 | 10/20 | Rs 107,997 | +0.02 | +0.0 | 50.0 | 3.4 | 8.9 |
| SL 40% / no target / re-entry | Rs 93,126 | −Rs 89,418 … Rs 250,772 | 18/20 | Rs 95,551 | +1.00 | +0.9 | 51.1 | 2.8 | 9.2 |
| SL 40% / no target / no re-entry | Rs 36,826 | −Rs 169,513 … Rs 185,692 | 11/20 | Rs 102,568 | +0.45 | +0.4 | 48.7 | 3.0 | 9.2 |
| SL 50% / T 50% / re-entry | Rs 13,397 | −Rs 172,900 … Rs 129,902 | 12/20 | Rs 121,498 | +0.15 | +0.1 | 53.7 | 3.1 | 8.0 |
| SL 50% / T 50% / no re-entry | −Rs 3,565 | −Rs 199,385 … Rs 128,202 | 11/20 | Rs 124,738 | -0.04 | -0.0 | 53.3 | 3.2 | 8.0 |
| SL 50% / no target / re-entry | Rs 52,821 | −Rs 132,314 … Rs 182,445 | 13/20 | Rs 115,422 | +0.65 | +0.6 | 52.5 | 3.0 | 8.1 |
| SL 50% / no target / no re-entry | Rs 27,491 | −Rs 169,948 … Rs 175,488 | 12/20 | Rs 117,934 | +0.37 | +0.3 | 51.8 | 3.0 | 8.1 |

## SL 20% / T 50% / re-entry

### By weekday and era (seed mean)

| Weekday | Era | Sessions | Typical DTE | Net | Mean bps |
|---|---|---:|---:|---:|---:|
| Mon | Thu expiry (to Aug 2025) | 277 | 3 | −Rs 23,483 | -0.52 |
| Mon | Tue expiry (Sep 2025 on) | 38 | 1 | Rs 4,410 | +0.70 |
| Wed | Thu expiry (to Aug 2025) | 281 | 1 | Rs 13,945 | +0.87 |
| Wed | Tue expiry (Sep 2025 on) | 37 | 4 | −Rs 21,225 | -3.37 |
| Fri | Thu expiry (to Aug 2025) | 272 | 4 | Rs 9,379 | +0.39 |
| Fri | Tue expiry (Sep 2025 on) | 37 | 2 | Rs 10,932 | +1.65 |

### By sessions to NIFTY expiry (seed mean)

| DTE | Sessions | Net | Mean bps |
|---|---:|---:|---:|
| 0 (expiry) | 15 | −Rs 889 | -0.21 |
| 1 | 303 | Rs 20,885 | +0.93 |
| 2 | 71 | Rs 15,816 | +1.71 |
| 3 | 298 | −Rs 25,400 | -0.66 |
| 4+ | 255 | −Rs 16,456 | -0.12 |

### By year (seed mean; 1 lot)

| Year | Net | Seeds > 0 |
|---|---:|---:|
| 2020 | −Rs 2,841 | 10/20 |
| 2021 | Rs 13,572 | 16/20 |
| 2022 | Rs 26,878 | 18/20 |
| 2023 | −Rs 12,708 | 4/20 |
| 2024 | Rs 17,452 | 17/20 |
| 2025 | −Rs 42,058 | 2/20 |
| 2026 | −Rs 6,339 | 11/20 |

### Plain days only (no NIFTY or SENSEX expiry)

912 sessions: mean net −Rs 16,386, mean DD Rs 101,024, mean bps +0.11.

## SL 40% / no target / re-entry

### By weekday and era (seed mean)

| Weekday | Era | Sessions | Typical DTE | Net | Mean bps |
|---|---|---:|---:|---:|---:|
| Mon | Thu expiry (to Aug 2025) | 277 | 3 | −Rs 7,320 | -0.12 |
| Mon | Tue expiry (Sep 2025 on) | 38 | 1 | Rs 18,933 | +2.88 |
| Wed | Thu expiry (to Aug 2025) | 281 | 1 | Rs 44,892 | +1.75 |
| Wed | Tue expiry (Sep 2025 on) | 37 | 4 | −Rs 11,850 | -2.10 |
| Fri | Thu expiry (to Aug 2025) | 272 | 4 | Rs 47,061 | +1.63 |
| Fri | Tue expiry (Sep 2025 on) | 37 | 2 | Rs 1,410 | +0.30 |

### By sessions to NIFTY expiry (seed mean)

| DTE | Sessions | Net | Mean bps |
|---|---:|---:|---:|
| 0 (expiry) | 15 | −Rs 449 | +1.07 |
| 1 | 303 | Rs 66,414 | +1.97 |
| 2 | 71 | Rs 20,055 | +2.84 |
| 3 | 298 | −Rs 7,389 | -0.14 |
| 4+ | 255 | Rs 14,495 | +0.68 |

### By year (seed mean; 1 lot)

| Year | Net | Seeds > 0 |
|---|---:|---:|
| 2020 | Rs 22,771 | 14/20 |
| 2021 | Rs 56,763 | 19/20 |
| 2022 | Rs 11,467 | 14/20 |
| 2023 | −Rs 17,334 | 4/20 |
| 2024 | −Rs 10,322 | 7/20 |
| 2025 | Rs 31,245 | 15/20 |
| 2026 | −Rs 1,465 | 12/20 |

### Plain days only (no NIFTY or SENSEX expiry)

912 sessions: mean net Rs 105,066, mean DD Rs 84,203, mean bps +1.11.
