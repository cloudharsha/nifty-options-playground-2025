# Bullish patterns on NIFTY / SENSEX spot, traded with index options

- Indices: NIFTY, SENSEX. NIFTY options from 2020, SENSEX from Oct 2024; spot to Jun 2026.
- Signals on 1h / 4h / 1d spot bars; entry at the bar's close (next session 09:20 after 15:15); nearest expiry after the entry date; spot stop / R4 / breakeven / hold, and an exit at 15:15 on expiry day.
- Fixed qty: NIFTY 65, SENSEX 20. Full statutory costs plus 0.5 pt slippage per order side. Rupees are per 1 lot; drawdown on the daily-marked equity. H1 = before 2023-01-01.
- Random = the same instrument, stop % and exit on random bars of the same timeframe and trend state. Edge = average net per trade − random average.

## Headline: atr1 stop, every index × timeframe × scan × instrument (near10)

| Index | TF | Scan | Trend | Stop | Exit | Instrument | Trades | Win % | Avg net | Random avg | Edge | H1 / H2 avg | Net (0 / 0.5 / 1 pt slip) | Max DD | Losing yrs | By year (Rs k) |
|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---|---|---:|---:|---|
| NIFTY | 1h | morning_star | near10 | atr1 | R4be | buy_call | 6 | 33 | +5,977 | +20 | +5,957 | +9,304 / +4,314 | +0.36L / +0.36L / +0.35L | 0.08L | 3 | 21: +20 · 22: -1 · 23: -1 · 24: +26 · 25: -8 |
| NIFTY | 1h | morning_star | near10 | atr1 | R4be | sell_put | 6 | 50 | +802 | +215 | +587 | +4,412 / -1,002 | +0.05L / +0.05L / +0.04L | 0.10L | 2 | 21: +7 · 22: +2 · 23: -2 · 24: +8 · 25: -10 |
| NIFTY | 1h | morning_star | near10 | atr1 | R4be | sell_put_stop | 6 | 50 | +181 | +841 | -660 | +2,019 / -738 | +0.01L / +0.01L / +0.01L | 0.05L | 2 | 21: +3 · 22: +1 · 23: -1 · 24: +3 · 25: -5 |
| NIFTY | 1h | morning_star | near10 | atr1 | R4be | put_spread | 6 | 50 | +121 | +443 | -322 | +2,278 / -958 | +0.02L / +0.01L / -0.00L | 0.07L | 2 | 21: +4 · 22: +0 · 23: -1 · 24: +4 · 25: -7 |
| NIFTY | 1h | morning_star | near10 | atr1 | hold | buy_call | 6 | 33 | +5,206 | -791 | +5,997 | +6,988 / +4,314 | +0.32L / +0.31L / +0.31L | 0.09L | 3 | 21: +20 · 22: -6 · 23: -1 · 24: +26 · 25: -8 |
| NIFTY | 1h | morning_star | near10 | atr1 | hold | sell_put | 6 | 50 | +677 | -1,236 | +1,912 | +4,034 / -1,002 | +0.04L / +0.04L / +0.04L | 0.10L | 2 | 21: +7 · 22: +1 · 23: -2 · 24: +8 · 25: -10 |
| NIFTY | 1h | morning_star | near10 | atr1 | hold | sell_put_stop | 6 | 50 | +347 | +1,773 | -1,426 | +2,518 / -738 | +0.02L / +0.02L / +0.02L | 0.05L | 2 | 21: +3 · 22: +2 · 23: -1 · 24: +3 · 25: -5 |
| NIFTY | 1h | morning_star | near10 | atr1 | hold | put_spread | 6 | 33 | -106 | +746 | -852 | +1,597 / -958 | +0.00L / -0.01L / -0.01L | 0.07L | 3 | 21: +4 · 22: -1 · 23: -1 · 24: +4 · 25: -7 |
| NIFTY | 1h | bullish_harami | near10 | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | R4be | buy_call | 54 | 22 | -937 | -120 | -817 | -1,416 / -492 | -0.47L / -0.51L / -0.54L | 0.62L | 5 | 20: -12 · 21: -5 · 22: -20 · 23: +16 · 24: +20 · 25: -43 · 26: -6 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put | 54 | 46 | -587 | -278 | -309 | -492 / -676 | -0.28L / -0.32L / -0.35L | 0.47L | 4 | 20: -0 · 21: +3 · 22: -15 · 23: +1 · 24: -26 · 25: +10 · 26: -3 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put_stop | 54 | 48 | -415 | +337 | -753 | -52 / -753 | -0.19L / -0.22L / -0.26L | 0.36L | 3 | 20: +1 · 21: +3 · 22: -5 · 23: +2 · 24: -25 · 25: +5 · 26: -2 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | R4be | put_spread | 54 | 44 | -551 | -591 | +40 | -631 / -477 | -0.23L / -0.30L / -0.37L | 0.32L | 7 | 20: -3 · 21: -4 · 22: -10 · 23: -4 · 24: -6 · 25: -2 · 26: -1 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | hold | buy_call | 54 | 24 | -759 | -530 | -229 | -1,739 / +151 | -0.37L / -0.41L / -0.44L | 0.54L | 5 | 20: -14 · 21: -12 · 22: -20 · 23: +26 · 24: +20 · 25: -31 · 26: -10 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put | 54 | 44 | -393 | -82 | -311 | -623 / -179 | -0.18L / -0.21L / -0.25L | 0.47L | 4 | 20: +1 · 21: -3 · 22: -15 · 23: +3 · 24: -26 · 25: +20 · 26: -2 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put_stop | 54 | 48 | -348 | +576 | -923 | -80 / -596 | -0.15L / -0.19L / -0.22L | 0.32L | 3 | 20: +1 · 21: +2 · 22: -5 · 23: +2 · 24: -25 · 25: +8 · 26: -2 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | hold | put_spread | 54 | 43 | -436 | -272 | -164 | -757 / -138 | -0.17L / -0.24L / -0.31L | 0.34L | 5 | 20: -1 · 21: -9 · 22: -10 · 23: -2 · 24: -6 · 25: +4 · 26: +0 |
| NIFTY | 4h | morning_star | near10 | atr1 | R4be | buy_call | 7 | 29 | -3,031 | -1,862 | -1,169 | +3,057 / -4,045 | -0.21L / -0.21L / -0.22L | 0.33L | 3 | 22: +3 · 23: -5 · 24: -12 · 25: +12 · 26: -19 |
| NIFTY | 4h | morning_star | near10 | atr1 | R4be | sell_put | 7 | 57 | -3,519 | -1,617 | -1,903 | +11,256 / -5,982 | -0.24L / -0.25L / -0.25L | 0.42L | 3 | 22: +11 · 23: -4 · 24: -15 · 25: +12 · 26: -28 |
| NIFTY | 4h | morning_star | near10 | atr1 | R4be | sell_put_stop | 7 | 57 | -813 | -208 | -605 | +5,080 / -1,795 | -0.05L / -0.06L / -0.06L | 0.16L | 3 | 22: +5 · 23: -1 · 24: -4 · 25: +4 · 26: -10 |
| NIFTY | 4h | morning_star | near10 | atr1 | R4be | put_spread | 7 | 29 | -1,759 | -687 | -1,073 | +4,335 / -2,775 | -0.11L / -0.12L / -0.13L | 0.18L | 3 | 22: +4 · 23: -4 · 24: -7 · 25: +2 · 26: -7 |
| NIFTY | 4h | morning_star | near10 | atr1 | hold | buy_call | 7 | 29 | -3,777 | +2,816 | -6,593 | +3,057 / -4,916 | -0.26L / -0.26L / -0.27L | 0.33L | 3 | 22: +3 · 23: -5 · 24: -18 · 25: +12 · 26: -19 |
| NIFTY | 4h | morning_star | near10 | atr1 | hold | sell_put | 7 | 43 | -5,102 | +2,983 | -8,085 | +11,256 / -7,829 | -0.35L / -0.36L / -0.36L | 0.49L | 3 | 22: +11 · 23: -4 · 24: -26 · 25: +12 · 26: -28 |
| NIFTY | 4h | morning_star | near10 | atr1 | hold | sell_put_stop | 7 | 43 | -1,047 | +228 | -1,276 | +5,080 / -2,069 | -0.07L / -0.07L / -0.08L | 0.16L | 3 | 22: +5 · 23: -1 · 24: -6 · 25: +4 · 26: -10 |
| NIFTY | 4h | morning_star | near10 | atr1 | hold | put_spread | 7 | 29 | -2,709 | +885 | -3,594 | +4,335 / -3,883 | -0.18L / -0.19L / -0.20L | 0.25L | 3 | 22: +4 · 23: -4 · 24: -13 · 25: +2 · 26: -7 |
| NIFTY | 4h | bullish_harami | near10 | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | buy_call | 22 | 45 | +5,487 | -229 | +5,716 | +6,059 / +5,221 | +1.22L / +1.21L / +1.19L | 0.37L | 2 | 20: +14 · 21: +18 · 22: +11 · 23: -14 · 24: +26 · 25: +72 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put | 22 | 77 | +4,131 | -1,323 | +5,454 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put_stop | 22 | 82 | +1,103 | +953 | +151 | +975 / +1,163 | +0.26L / +0.24L / +0.23L | 0.05L | 1 | 20: +2 · 21: +4 · 22: +0 · 23: -4 · 24: +5 · 25: +16 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | put_spread | 22 | 73 | +1,629 | -620 | +2,249 | +2,418 / +1,261 | +0.39L / +0.36L / +0.33L | 0.15L | 1 | 20: +1 · 21: +13 · 22: +3 · 23: -9 · 24: +13 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | buy_call | 22 | 45 | +5,487 | -2,535 | +8,023 | +6,059 / +5,221 | +1.22L / +1.21L / +1.19L | 0.37L | 2 | 20: +14 · 21: +18 · 22: +11 · 23: -14 · 24: +26 · 25: +72 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put | 22 | 77 | +4,131 | -299 | +4,431 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put_stop | 22 | 82 | +1,103 | -288 | +1,391 | +975 / +1,163 | +0.26L / +0.24L / +0.23L | 0.05L | 1 | 20: +2 · 21: +4 · 22: +0 · 23: -4 · 24: +5 · 25: +16 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | put_spread | 22 | 73 | +1,629 | -672 | +2,301 | +2,418 / +1,261 | +0.39L / +0.36L / +0.33L | 0.15L | 1 | 20: +1 · 21: +13 · 22: +3 · 23: -9 · 24: +13 · 25: +12 · 26: +4 |
| NIFTY | 1d | morning_star | near10 | atr1 | R4be | buy_call | 4 | 25 | -6,230 | +2,094 | -8,324 | +0 / -6,230 | -0.25L / -0.25L / -0.25L | 0.25L | 2 | 24: -13 · 25: +0 · 26: -12 |
| NIFTY | 1d | morning_star | near10 | atr1 | R4be | sell_put | 4 | 75 | +150 | +3,691 | -3,541 | +0 / +150 | +0.01L / +0.01L / +0.00L | 0.19L | 1 | 24: -9 · 25: +4 · 26: +5 |
| NIFTY | 1d | morning_star | near10 | atr1 | R4be | sell_put_stop | 4 | 75 | -1,164 | -1,824 | +660 | +0 / -1,164 | -0.04L / -0.05L / -0.05L | 0.06L | 1 | 24: -6 · 25: +0 · 26: +1 |
| NIFTY | 1d | morning_star | near10 | atr1 | R4be | put_spread | 4 | 50 | +113 | -187 | +301 | +0 / +113 | +0.01L / +0.00L / -0.00L | 0.08L | 2 | 24: -2 · 25: +3 · 26: -0 |
| NIFTY | 1d | morning_star | near10 | atr1 | hold | buy_call | 4 | 25 | -6,230 | -1,938 | -4,292 | +0 / -6,230 | -0.25L / -0.25L / -0.25L | 0.25L | 2 | 24: -13 · 25: +0 · 26: -12 |
| NIFTY | 1d | morning_star | near10 | atr1 | hold | sell_put | 4 | 75 | +150 | -646 | +796 | +0 / +150 | +0.01L / +0.01L / +0.00L | 0.19L | 1 | 24: -9 · 25: +4 · 26: +5 |
| NIFTY | 1d | morning_star | near10 | atr1 | hold | sell_put_stop | 4 | 75 | -1,164 | +729 | -1,893 | +0 / -1,164 | -0.04L / -0.05L / -0.05L | 0.06L | 1 | 24: -6 · 25: +0 · 26: +1 |
| NIFTY | 1d | morning_star | near10 | atr1 | hold | put_spread | 4 | 50 | +113 | +2,031 | -1,918 | +0 / +113 | +0.01L / +0.00L / -0.00L | 0.08L | 2 | 24: -2 · 25: +3 · 26: -0 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | R4be | buy_call | 1 | 0 | -5,601 | -6,279 | +678 | -5,601 / +0 | -0.06L / -0.06L / -0.06L | 0.06L | 1 | 20: -6 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | R4be | sell_put | 1 | 100 | +4,811 | +9,264 | -4,454 | +4,811 / +0 | +0.05L / +0.05L / +0.05L | 0.00L | 0 | 20: +5 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | R4be | sell_put_stop | 1 | 100 | +1,294 | +525 | +769 | +1,294 / +0 | +0.01L / +0.01L / +0.01L | 0.00L | 0 | 20: +1 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | R4be | put_spread | 1 | 100 | +1,974 | +2,598 | -624 | +1,974 / +0 | +0.02L / +0.02L / +0.02L | 0.01L | 0 | 20: +2 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | hold | buy_call | 1 | 0 | -5,601 | -278 | -5,322 | -5,601 / +0 | -0.06L / -0.06L / -0.06L | 0.06L | 1 | 20: -6 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | hold | sell_put | 1 | 100 | +4,811 | +1,022 | +3,788 | +4,811 / +0 | +0.05L / +0.05L / +0.05L | 0.00L | 0 | 20: +5 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | hold | sell_put_stop | 1 | 100 | +1,294 | +5,673 | -4,380 | +1,294 / +0 | +0.01L / +0.01L / +0.01L | 0.00L | 0 | 20: +1 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | hold | put_spread | 1 | 100 | +1,974 | -2,203 | +4,177 | +1,974 / +0 | +0.02L / +0.02L / +0.02L | 0.01L | 0 | 20: +2 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | R4be | buy_call | 10 | 50 | +877 | -3,223 | +4,100 | -2,597 / +4,351 | +0.09L / +0.09L / +0.08L | 0.19L | 2 | 20: +4 · 21: -11 · 22: -6 · 23: +12 · 24: +10 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put | 10 | 80 | +1,849 | -1,307 | +3,157 | +4,441 / -742 | +0.19L / +0.18L / +0.18L | 0.28L | 1 | 20: +5 · 21: +8 · 22: +9 · 23: +10 · 24: -14 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put_stop | 10 | 100 | +779 | +166 | +613 | +1,044 / +514 | +0.08L / +0.08L / +0.07L | 0.03L | 0 | 20: +0 · 21: +4 · 22: +1 · 23: +1 · 24: +1 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | R4be | put_spread | 10 | 80 | +1,475 | -478 | +1,953 | +1,601 / +1,350 | +0.16L / +0.15L / +0.13L | 0.10L | 2 | 20: +4 · 21: -1 · 22: +6 · 23: +7 · 24: -1 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | hold | buy_call | 10 | 50 | +877 | -2,134 | +3,011 | -2,597 / +4,351 | +0.09L / +0.09L / +0.08L | 0.19L | 2 | 20: +4 · 21: -11 · 22: -6 · 23: +12 · 24: +10 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put | 10 | 80 | +1,849 | +2,141 | -291 | +4,441 / -742 | +0.19L / +0.18L / +0.18L | 0.28L | 1 | 20: +5 · 21: +8 · 22: +9 · 23: +10 · 24: -14 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put_stop | 10 | 100 | +779 | +569 | +210 | +1,044 / +514 | +0.08L / +0.08L / +0.07L | 0.03L | 0 | 20: +0 · 21: +4 · 22: +1 · 23: +1 · 24: +1 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | hold | put_spread | 10 | 80 | +1,475 | +118 | +1,358 | +1,601 / +1,350 | +0.16L / +0.15L / +0.13L | 0.10L | 2 | 20: +4 · 21: -1 · 22: +6 · 23: +7 · 24: -1 |
| SENSEX | 1h | morning_star | near10 | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | R4be | buy_call | 10 | 10 | -3,336 | -605 | -2,731 | +0 / -3,336 | -0.33L / -0.33L / -0.34L | 0.41L | 3 | 24: -5 · 25: -25 · 26: -4 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put | 10 | 30 | -2,473 | -2,941 | +468 | +0 / -2,473 | -0.25L / -0.25L / -0.25L | 0.31L | 3 | 24: -6 · 25: -17 · 26: -2 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put_stop | 10 | 40 | -1,394 | +835 | -2,228 | +0 / -1,394 | -0.14L / -0.14L / -0.14L | 0.19L | 3 | 24: -3 · 25: -9 · 26: -2 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | R4be | put_spread | 10 | 20 | -1,437 | -2,206 | +769 | +0 / -1,437 | -0.14L / -0.14L / -0.15L | 0.16L | 3 | 24: -2 · 25: -11 · 26: -1 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | hold | buy_call | 10 | 10 | -3,643 | -1,474 | -2,170 | +0 / -3,643 | -0.36L / -0.36L / -0.37L | 0.44L | 3 | 24: -5 · 25: -25 · 26: -7 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put | 10 | 20 | -2,738 | -2,738 | +0 | +0 / -2,738 | -0.27L / -0.27L / -0.28L | 0.34L | 3 | 24: -6 · 25: -17 · 26: -5 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put_stop | 10 | 30 | -1,479 | +129 | -1,608 | +0 / -1,479 | -0.15L / -0.15L / -0.15L | 0.19L | 3 | 24: -3 · 25: -9 · 26: -3 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | hold | put_spread | 10 | 20 | -1,640 | -1,569 | -71 | +0 / -1,640 | -0.16L / -0.16L / -0.17L | 0.18L | 3 | 24: -2 · 25: -11 · 26: -4 |
| SENSEX | 4h | morning_star | near10 | atr1 | R4be | buy_call | 3 | 67 | +3,061 | -776 | +3,837 | +0 / +3,061 | +0.09L / +0.09L / +0.09L | 0.25L | 0 | 25: +9 |
| SENSEX | 4h | morning_star | near10 | atr1 | R4be | sell_put | 3 | 100 | +11,870 | +7,631 | +4,239 | +0 / +11,870 | +0.36L / +0.36L / +0.36L | 0.02L | 0 | 25: +36 |
| SENSEX | 4h | morning_star | near10 | atr1 | R4be | sell_put_stop | 3 | 100 | +5,711 | +493 | +5,218 | +0 / +5,711 | +0.17L / +0.17L / +0.17L | 0.01L | 0 | 25: +17 |
| SENSEX | 4h | morning_star | near10 | atr1 | R4be | put_spread | 3 | 100 | +4,515 | -1,677 | +6,192 | +0 / +4,515 | +0.14L / +0.14L / +0.13L | 0.01L | 0 | 25: +14 |
| SENSEX | 4h | morning_star | near10 | atr1 | hold | buy_call | 3 | 67 | +3,061 | +3,406 | -345 | +0 / +3,061 | +0.09L / +0.09L / +0.09L | 0.25L | 0 | 25: +9 |
| SENSEX | 4h | morning_star | near10 | atr1 | hold | sell_put | 3 | 100 | +11,870 | -7,736 | +19,605 | +0 / +11,870 | +0.36L / +0.36L / +0.36L | 0.02L | 0 | 25: +36 |
| SENSEX | 4h | morning_star | near10 | atr1 | hold | sell_put_stop | 3 | 100 | +5,711 | -1,217 | +6,929 | +0 / +5,711 | +0.17L / +0.17L / +0.17L | 0.01L | 0 | 25: +17 |
| SENSEX | 4h | morning_star | near10 | atr1 | hold | put_spread | 3 | 100 | +4,515 | -3,857 | +8,372 | +0 / +4,515 | +0.14L / +0.14L / +0.13L | 0.01L | 0 | 25: +14 |
| SENSEX | 4h | bullish_harami | near10 | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | buy_call | 7 | 43 | +944 | -1,864 | +2,808 | +0 / +944 | +0.07L / +0.07L / +0.06L | 0.19L | 1 | 25: +10 · 26: -3 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put | 7 | 86 | +3,785 | -2,965 | +6,750 | +0 / +3,785 | +0.27L / +0.26L / +0.26L | 0.09L | 0 | 25: +25 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put_stop | 7 | 100 | +1,500 | +20 | +1,479 | +0 / +1,500 | +0.11L / +0.10L / +0.10L | 0.01L | 0 | 25: +10 · 26: +0 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | put_spread | 7 | 71 | +999 | +1 | +998 | +0 / +999 | +0.07L / +0.07L / +0.07L | 0.09L | 0 | 25: +6 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | buy_call | 7 | 43 | +944 | +1,529 | -585 | +0 / +944 | +0.07L / +0.07L / +0.06L | 0.19L | 1 | 25: +10 · 26: -3 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put | 7 | 86 | +3,785 | -2,456 | +6,241 | +0 / +3,785 | +0.27L / +0.26L / +0.26L | 0.09L | 0 | 25: +25 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put_stop | 7 | 100 | +1,500 | +1,337 | +162 | +0 / +1,500 | +0.11L / +0.10L / +0.10L | 0.01L | 0 | 25: +10 · 26: +0 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | put_spread | 7 | 71 | +999 | -3,180 | +4,179 | +0 / +999 | +0.07L / +0.07L / +0.07L | 0.09L | 0 | 25: +6 · 26: +1 |
| SENSEX | 1d | morning_star | near10 | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |

## Top 30 cells by edge over random (≥ 20 trades)

| Index | TF | Scan | Trend | Stop | Exit | Instrument | Trades | Win % | Avg net | Random avg | Edge | H1 / H2 avg | Net (0 / 0.5 / 1 pt slip) | Max DD | Losing yrs | By year (Rs k) |
|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---|---|---:|---:|---|
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | buy_call | 22 | 45 | +5,487 | -2,535 | +8,023 | +6,059 / +5,221 | +1.22L / +1.21L / +1.19L | 0.37L | 2 | 20: +14 · 21: +18 · 22: +11 · 23: -14 · 24: +26 · 25: +72 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | hold | sell_put | 22 | 77 | +4,847 | -1,996 | +6,844 | +5,118 / +4,721 | +1.08L / +1.07L / +1.05L | 0.12L | 1 | 20: +8 · 21: +23 · 22: +5 · 23: -2 · 24: +30 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4be | buy_call | 22 | 45 | +5,235 | -1,423 | +6,657 | +6,596 / +4,600 | +1.17L / +1.15L / +1.14L | 0.33L | 2 | 20: +17 · 21: +19 · 22: +11 · 23: -12 · 24: +28 · 25: +59 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | buy_call | 22 | 45 | +5,187 | -1,425 | +6,613 | +6,447 / +4,600 | +1.16L / +1.14L / +1.13L | 0.34L | 2 | 20: +17 · 21: +18 · 22: +11 · 23: -12 · 24: +28 · 25: +59 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4 | buy_call | 22 | 45 | +5,187 | -1,164 | +6,352 | +6,447 / +4,600 | +1.16L / +1.14L / +1.13L | 0.34L | 2 | 20: +17 · 21: +18 · 22: +11 · 23: -12 · 24: +28 · 25: +59 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | R4be | buy_call | 22 | 45 | +5,487 | -560 | +6,048 | +6,059 / +5,221 | +1.22L / +1.21L / +1.19L | 0.37L | 2 | 20: +14 · 21: +18 · 22: +11 · 23: -14 · 24: +26 · 25: +72 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | buy_call | 22 | 45 | +5,235 | -645 | +5,879 | +6,596 / +4,600 | +1.17L / +1.15L / +1.14L | 0.33L | 2 | 20: +17 · 21: +19 · 22: +11 · 23: -12 · 24: +28 · 25: +59 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | hold | buy_call | 22 | 45 | +5,775 | -7 | +5,782 | +6,447 / +5,461 | +1.28L / +1.27L / +1.26L | 0.34L | 2 | 20: +17 · 21: +18 · 22: +11 · 23: -12 · 24: +28 · 25: +72 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | buy_call | 22 | 45 | +5,487 | -229 | +5,716 | +6,059 / +5,221 | +1.22L / +1.21L / +1.19L | 0.37L | 2 | 20: +14 · 21: +18 · 22: +11 · 23: -14 · 24: +26 · 25: +72 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | R4 | buy_call | 22 | 45 | +5,487 | -162 | +5,650 | +6,059 / +5,221 | +1.22L / +1.21L / +1.19L | 0.37L | 2 | 20: +14 · 21: +18 · 22: +11 · 23: -14 · 24: +26 · 25: +72 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | hold | buy_call | 22 | 45 | +5,487 | -90 | +5,577 | +6,059 / +5,221 | +1.22L / +1.21L / +1.19L | 0.37L | 2 | 20: +14 · 21: +18 · 22: +11 · 23: -14 · 24: +26 · 25: +72 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put | 22 | 77 | +4,131 | -1,323 | +5,454 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | sell_put | 22 | 77 | +4,839 | -346 | +5,185 | +5,118 / +4,709 | +1.08L / +1.06L / +1.05L | 0.12L | 1 | 20: +8 · 21: +23 · 22: +5 · 23: -2 · 24: +30 · 25: +37 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | R4be | sell_put | 22 | 77 | +4,131 | -906 | +5,037 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4be | sell_put | 22 | 77 | +4,746 | -213 | +4,959 | +4,826 / +4,709 | +1.06L / +1.04L / +1.03L | 0.12L | 1 | 20: +8 · 21: +21 · 22: +5 · 23: -2 · 24: +30 · 25: +37 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | hold | sell_put | 22 | 77 | +4,847 | +379 | +4,469 | +5,118 / +4,721 | +1.08L / +1.07L / +1.05L | 0.12L | 1 | 20: +8 · 21: +23 · 22: +5 · 23: -2 · 24: +30 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put | 22 | 77 | +4,131 | -299 | +4,431 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4 | sell_put | 22 | 77 | +4,131 | -183 | +4,315 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | hold | buy_call | 22 | 45 | +5,775 | +1,524 | +4,251 | +6,447 / +5,461 | +1.28L / +1.27L / +1.26L | 0.34L | 2 | 20: +17 · 21: +18 · 22: +11 · 23: -12 · 24: +28 · 25: +72 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | sell_put | 22 | 77 | +4,746 | +703 | +4,043 | +4,826 / +4,709 | +1.06L / +1.04L / +1.03L | 0.12L | 1 | 20: +8 · 21: +21 · 22: +5 · 23: -2 · 24: +30 · 25: +37 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4 | sell_put | 22 | 77 | +4,839 | +1,110 | +3,729 | +5,118 / +4,709 | +1.08L / +1.06L / +1.05L | 0.12L | 1 | 20: +8 · 21: +23 · 22: +5 · 23: -2 · 24: +30 · 25: +37 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | hold | sell_put | 22 | 77 | +4,131 | +614 | +3,518 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4 | buy_call | 22 | 45 | +5,487 | +2,295 | +3,193 | +6,059 / +5,221 | +1.22L / +1.21L / +1.19L | 0.37L | 2 | 20: +14 · 21: +18 · 22: +11 · 23: -14 · 24: +26 · 25: +72 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | R4 | sell_put | 22 | 77 | +4,131 | +1,194 | +2,938 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | hold | put_spread | 22 | 73 | +2,090 | -523 | +2,613 | +2,753 / +1,781 | +0.49L / +0.46L / +0.43L | 0.09L | 1 | 20: +3 · 21: +13 · 22: +3 · 23: -3 · 24: +14 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4be | put_spread | 22 | 73 | +1,999 | -416 | +2,416 | +2,478 / +1,776 | +0.47L / +0.44L / +0.41L | 0.09L | 1 | 20: +3 · 21: +11 · 22: +3 · 23: -3 · 24: +14 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | R4 | put_spread | 22 | 73 | +1,629 | -731 | +2,360 | +2,418 / +1,261 | +0.39L / +0.36L / +0.33L | 0.15L | 1 | 20: +1 · 21: +13 · 22: +3 · 23: -9 · 24: +13 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | put_spread | 22 | 73 | +1,999 | -356 | +2,356 | +2,478 / +1,776 | +0.47L / +0.44L / +0.41L | 0.09L | 1 | 20: +3 · 21: +11 · 22: +3 · 23: -3 · 24: +14 · 25: +12 · 26: +4 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr0.5 | R4 | buy_call | 63 | 30 | +1,943 | -389 | +2,332 | +2,100 / +1,758 | +1.26L / +1.22L / +1.18L | 0.51L | 2 | 20: +65 · 21: -13 · 22: +20 · 23: +32 · 24: +23 · 25: +5 · 26: -9 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | put_spread | 22 | 73 | +1,629 | -672 | +2,301 | +2,418 / +1,261 | +0.39L / +0.36L / +0.33L | 0.15L | 1 | 20: +1 · 21: +13 · 22: +3 · 23: -9 · 24: +13 · 25: +12 · 26: +4 |

## Top 30 cells by net ÷ max DD (≥ 20 trades)

| Index | TF | Scan | Trend | Stop | Exit | Instrument | Trades | Win % | Avg net | Random avg | Edge | H1 / H2 avg | Net (0 / 0.5 / 1 pt slip) | Max DD | Losing yrs | By year (Rs k) |
|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---|---|---:|---:|---|
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | hold | sell_put_stop | 22 | 82 | +1,951 | +220 | +1,731 | +1,673 / +2,080 | +0.44L / +0.43L / +0.41L | 0.03L | 1 | 20: +5 · 21: +6 · 22: +1 · 23: -0 · 24: +10 · 25: +20 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | hold | sell_put_stop | 22 | 82 | +1,951 | +441 | +1,510 | +1,673 / +2,080 | +0.44L / +0.43L / +0.41L | 0.03L | 1 | 20: +5 · 21: +6 · 22: +1 · 23: -0 · 24: +10 · 25: +20 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | sell_put_stop | 22 | 82 | +1,945 | +586 | +1,359 | +1,673 / +2,072 | +0.44L / +0.43L / +0.41L | 0.03L | 1 | 20: +5 · 21: +6 · 22: +1 · 23: -0 · 24: +10 · 25: +20 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4 | sell_put_stop | 22 | 82 | +1,945 | +818 | +1,126 | +1,673 / +2,072 | +0.44L / +0.43L / +0.41L | 0.03L | 1 | 20: +5 · 21: +6 · 22: +1 · 23: -0 · 24: +10 · 25: +20 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | sell_put_stop | 22 | 82 | +1,940 | +417 | +1,523 | +1,657 / +2,072 | +0.44L / +0.43L / +0.41L | 0.03L | 1 | 20: +5 · 21: +6 · 22: +1 · 23: -0 · 24: +10 · 25: +20 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4be | sell_put_stop | 22 | 82 | +1,940 | +877 | +1,063 | +1,657 / +2,072 | +0.44L / +0.43L / +0.41L | 0.03L | 1 | 20: +5 · 21: +6 · 22: +1 · 23: -0 · 24: +10 · 25: +20 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | hold | sell_put | 22 | 77 | +4,847 | -1,996 | +6,844 | +5,118 / +4,721 | +1.08L / +1.07L / +1.05L | 0.12L | 1 | 20: +8 · 21: +23 · 22: +5 · 23: -2 · 24: +30 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | hold | sell_put | 22 | 77 | +4,847 | +379 | +4,469 | +5,118 / +4,721 | +1.08L / +1.07L / +1.05L | 0.12L | 1 | 20: +8 · 21: +23 · 22: +5 · 23: -2 · 24: +30 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | sell_put | 22 | 77 | +4,839 | -346 | +5,185 | +5,118 / +4,709 | +1.08L / +1.06L / +1.05L | 0.12L | 1 | 20: +8 · 21: +23 · 22: +5 · 23: -2 · 24: +30 · 25: +37 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4 | sell_put | 22 | 77 | +4,839 | +1,110 | +3,729 | +5,118 / +4,709 | +1.08L / +1.06L / +1.05L | 0.12L | 1 | 20: +8 · 21: +23 · 22: +5 · 23: -2 · 24: +30 · 25: +37 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | sell_put | 22 | 77 | +4,746 | +703 | +4,043 | +4,826 / +4,709 | +1.06L / +1.04L / +1.03L | 0.12L | 1 | 20: +8 · 21: +21 · 22: +5 · 23: -2 · 24: +30 · 25: +37 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4be | sell_put | 22 | 77 | +4,746 | -213 | +4,959 | +4,826 / +4,709 | +1.06L / +1.04L / +1.03L | 0.12L | 1 | 20: +8 · 21: +21 · 22: +5 · 23: -2 · 24: +30 · 25: +37 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | hold | put_spread | 22 | 73 | +2,090 | -67 | +2,157 | +2,753 / +1,781 | +0.49L / +0.46L / +0.43L | 0.09L | 1 | 20: +3 · 21: +13 · 22: +3 · 23: -3 · 24: +14 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | hold | put_spread | 22 | 73 | +2,090 | -523 | +2,613 | +2,753 / +1,781 | +0.49L / +0.46L / +0.43L | 0.09L | 1 | 20: +3 · 21: +13 · 22: +3 · 23: -3 · 24: +14 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | put_spread | 22 | 73 | +2,087 | +23 | +2,064 | +2,753 / +1,776 | +0.49L / +0.46L / +0.43L | 0.09L | 1 | 20: +3 · 21: +13 · 22: +3 · 23: -3 · 24: +14 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4 | put_spread | 22 | 73 | +2,087 | +846 | +1,241 | +2,753 / +1,776 | +0.49L / +0.46L / +0.43L | 0.09L | 1 | 20: +3 · 21: +13 · 22: +3 · 23: -3 · 24: +14 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | put_spread | 22 | 73 | +1,999 | -356 | +2,356 | +2,478 / +1,776 | +0.47L / +0.44L / +0.41L | 0.09L | 1 | 20: +3 · 21: +11 · 22: +3 · 23: -3 · 24: +14 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4be | put_spread | 22 | 73 | +1,999 | -416 | +2,416 | +2,478 / +1,776 | +0.47L / +0.44L / +0.41L | 0.09L | 1 | 20: +3 · 21: +11 · 22: +3 · 23: -3 · 24: +14 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4 | sell_put_stop | 22 | 82 | +1,103 | +779 | +324 | +975 / +1,163 | +0.26L / +0.24L / +0.23L | 0.05L | 1 | 20: +2 · 21: +4 · 22: +0 · 23: -4 · 24: +5 · 25: +16 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put_stop | 22 | 82 | +1,103 | +953 | +151 | +975 / +1,163 | +0.26L / +0.24L / +0.23L | 0.05L | 1 | 20: +2 · 21: +4 · 22: +0 · 23: -4 · 24: +5 · 25: +16 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put_stop | 22 | 82 | +1,103 | -288 | +1,391 | +975 / +1,163 | +0.26L / +0.24L / +0.23L | 0.05L | 1 | 20: +2 · 21: +4 · 22: +0 · 23: -4 · 24: +5 · 25: +16 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | R4 | sell_put_stop | 22 | 82 | +1,103 | +1 | +1,102 | +975 / +1,163 | +0.26L / +0.24L / +0.23L | 0.05L | 1 | 20: +2 · 21: +4 · 22: +0 · 23: -4 · 24: +5 · 25: +16 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | R4be | sell_put_stop | 22 | 82 | +1,103 | +110 | +994 | +975 / +1,163 | +0.26L / +0.24L / +0.23L | 0.05L | 1 | 20: +2 · 21: +4 · 22: +0 · 23: -4 · 24: +5 · 25: +16 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | hold | sell_put_stop | 22 | 82 | +1,103 | -361 | +1,464 | +975 / +1,163 | +0.26L / +0.24L / +0.23L | 0.05L | 1 | 20: +2 · 21: +4 · 22: +0 · 23: -4 · 24: +5 · 25: +16 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4 | sell_put | 22 | 77 | +4,131 | -183 | +4,315 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put | 22 | 77 | +4,131 | -1,323 | +5,454 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put | 22 | 77 | +4,131 | -299 | +4,431 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | R4 | sell_put | 22 | 77 | +4,131 | +1,194 | +2,938 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | R4be | sell_put | 22 | 77 | +4,131 | -906 | +5,037 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | hold | sell_put | 22 | 77 | +4,131 | +614 | +3,518 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |

## NIFTY + SENSEX together, top 20 by net ÷ DD (≥ 20 trades)

| TF | Scan | Trend | Stop | Exit | Instrument | Trades | Win % | Net | Max DD | Net ÷ DD | Losing yrs |
|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 4h | ichimoku_cloud_cross | near10 | atr0.5 | hold | sell_put_stop | 29 | 83 | +0.55L | 0.03L | 17.1 | 1 |
| 4h | ichimoku_cloud_cross | none | atr0.5 | hold | sell_put_stop | 29 | 83 | +0.55L | 0.03L | 17.1 | 1 |
| 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | sell_put_stop | 29 | 83 | +0.55L | 0.03L | 17.1 | 1 |
| 4h | ichimoku_cloud_cross | none | atr0.5 | R4 | sell_put_stop | 29 | 83 | +0.55L | 0.03L | 17.1 | 1 |
| 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | sell_put_stop | 29 | 83 | +0.55L | 0.03L | 17.1 | 1 |
| 4h | ichimoku_cloud_cross | none | atr0.5 | R4be | sell_put_stop | 29 | 83 | +0.55L | 0.03L | 17.1 | 1 |
| 4h | ichimoku_cloud_cross | near10 | atr0.5 | hold | sell_put | 29 | 79 | +1.33L | 0.17L | 7.8 | 1 |
| 4h | ichimoku_cloud_cross | none | atr0.5 | hold | sell_put | 29 | 79 | +1.33L | 0.17L | 7.8 | 1 |
| 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | sell_put | 29 | 79 | +1.33L | 0.17L | 7.8 | 1 |
| 4h | ichimoku_cloud_cross | none | atr0.5 | R4 | sell_put | 29 | 79 | +1.33L | 0.17L | 7.8 | 1 |
| 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | sell_put | 29 | 79 | +1.31L | 0.17L | 7.7 | 1 |
| 4h | ichimoku_cloud_cross | none | atr0.5 | R4be | sell_put | 29 | 79 | +1.31L | 0.17L | 7.7 | 1 |
| 4h | ichimoku_cloud_cross | near10 | atr1 | R4 | sell_put_stop | 29 | 86 | +0.35L | 0.05L | 6.5 | 1 |
| 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put_stop | 29 | 86 | +0.35L | 0.05L | 6.5 | 1 |
| 4h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put_stop | 29 | 86 | +0.35L | 0.05L | 6.5 | 1 |
| 4h | ichimoku_cloud_cross | none | atr1 | R4 | sell_put_stop | 29 | 86 | +0.35L | 0.05L | 6.5 | 1 |
| 4h | ichimoku_cloud_cross | none | atr1 | R4be | sell_put_stop | 29 | 86 | +0.35L | 0.05L | 6.5 | 1 |
| 4h | ichimoku_cloud_cross | none | atr1 | hold | sell_put_stop | 29 | 86 | +0.35L | 0.05L | 6.5 | 1 |
| 4h | ichimoku_cloud_cross | near10 | atr1 | R4 | sell_put | 29 | 79 | +1.17L | 0.22L | 5.2 | 1 |
| 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put | 29 | 79 | +1.17L | 0.22L | 5.2 | 1 |

## Every cell

| Index | TF | Scan | Trend | Stop | Exit | Instrument | Trades | Win % | Avg net | Random avg | Edge | H1 / H2 avg | Net (0 / 0.5 / 1 pt slip) | Max DD | Losing yrs | By year (Rs k) |
|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---|---|---:|---:|---|
| NIFTY | 1h | morning_star | near10 | atr0.5 | R4 | buy_call | 6 | 33 | +5,245 | +515 | +4,730 | +8,010 / +3,863 | +0.32L / +0.31L / +0.31L | 0.06L | 3 | 21: +20 · 22: -4 · 23: -1 · 24: +22 · 25: -5 |
| NIFTY | 1h | morning_star | near10 | atr0.5 | R4 | sell_put | 6 | 50 | +1,164 | -93 | +1,257 | +3,597 / -53 | +0.07L / +0.07L / +0.07L | 0.07L | 2 | 21: +7 · 22: +0 · 23: -1 · 24: +8 · 25: -7 |
| NIFTY | 1h | morning_star | near10 | atr0.5 | R4 | sell_put_stop | 6 | 50 | +415 | -509 | +924 | +1,919 / -337 | +0.03L / +0.02L / +0.02L | 0.05L | 2 | 21: +3 · 22: +1 · 23: -1 · 24: +4 · 25: -5 |
| NIFTY | 1h | morning_star | near10 | atr0.5 | R4 | put_spread | 6 | 33 | +249 | +619 | -369 | +1,441 / -346 | +0.02L / +0.01L / +0.01L | 0.05L | 3 | 21: +4 · 22: -1 · 23: -1 · 24: +4 · 25: -5 |
| NIFTY | 1h | morning_star | near10 | atr0.5 | R4be | buy_call | 6 | 33 | +5,676 | +525 | +5,152 | +9,304 / +3,863 | +0.34L / +0.34L / +0.34L | 0.05L | 3 | 21: +20 · 22: -1 · 23: -1 · 24: +22 · 25: -5 |
| NIFTY | 1h | morning_star | near10 | atr0.5 | R4be | sell_put | 6 | 50 | +1,435 | -237 | +1,672 | +4,412 / -53 | +0.09L / +0.09L / +0.08L | 0.07L | 2 | 21: +7 · 22: +2 · 23: -1 · 24: +8 · 25: -7 |
| NIFTY | 1h | morning_star | near10 | atr0.5 | R4be | sell_put_stop | 6 | 50 | +488 | -691 | +1,179 | +2,137 / -337 | +0.03L / +0.03L / +0.03L | 0.05L | 2 | 21: +3 · 22: +2 · 23: -1 · 24: +4 · 25: -5 |
| NIFTY | 1h | morning_star | near10 | atr0.5 | R4be | put_spread | 6 | 50 | +528 | -162 | +691 | +2,278 / -346 | +0.04L / +0.03L / +0.02L | 0.05L | 2 | 21: +4 · 22: +0 · 23: -1 · 24: +4 · 25: -5 |
| NIFTY | 1h | morning_star | near10 | atr0.5 | hold | buy_call | 6 | 33 | +6,026 | -668 | +6,694 | +8,010 / +5,035 | +0.37L / +0.36L / +0.36L | 0.06L | 3 | 21: +20 · 22: -4 · 23: -1 · 24: +26 · 25: -5 |
| NIFTY | 1h | morning_star | near10 | atr0.5 | hold | sell_put | 6 | 50 | +1,185 | +2,711 | -1,526 | +3,597 / -21 | +0.07L / +0.07L / +0.07L | 0.07L | 2 | 21: +7 · 22: +0 · 23: -1 · 24: +8 · 25: -7 |
| NIFTY | 1h | morning_star | near10 | atr0.5 | hold | sell_put_stop | 6 | 50 | +425 | -1,244 | +1,669 | +1,919 / -322 | +0.03L / +0.03L / +0.02L | 0.05L | 2 | 21: +3 · 22: +1 · 23: -1 · 24: +4 · 25: -5 |
| NIFTY | 1h | morning_star | near10 | atr0.5 | hold | put_spread | 6 | 33 | +262 | +1,011 | -750 | +1,441 / -328 | +0.02L / +0.02L / +0.01L | 0.05L | 3 | 21: +4 · 22: -1 · 23: -1 · 24: +4 · 25: -5 |
| NIFTY | 1h | morning_star | near10 | atr1 | R4 | buy_call | 6 | 33 | +5,206 | -1,845 | +7,051 | +6,988 / +4,314 | +0.32L / +0.31L / +0.31L | 0.09L | 3 | 21: +20 · 22: -6 · 23: -1 · 24: +26 · 25: -8 |
| NIFTY | 1h | morning_star | near10 | atr1 | R4 | sell_put | 6 | 50 | +677 | -565 | +1,242 | +4,034 / -1,002 | +0.04L / +0.04L / +0.04L | 0.10L | 2 | 21: +7 · 22: +1 · 23: -2 · 24: +8 · 25: -10 |
| NIFTY | 1h | morning_star | near10 | atr1 | R4 | sell_put_stop | 6 | 50 | +347 | +1,187 | -839 | +2,518 / -738 | +0.02L / +0.02L / +0.02L | 0.05L | 2 | 21: +3 · 22: +2 · 23: -1 · 24: +3 · 25: -5 |
| NIFTY | 1h | morning_star | near10 | atr1 | R4 | put_spread | 6 | 33 | -106 | +617 | -724 | +1,597 / -958 | +0.00L / -0.01L / -0.01L | 0.07L | 3 | 21: +4 · 22: -1 · 23: -1 · 24: +4 · 25: -7 |
| NIFTY | 1h | morning_star | near10 | atr1 | R4be | buy_call | 6 | 33 | +5,977 | +20 | +5,957 | +9,304 / +4,314 | +0.36L / +0.36L / +0.35L | 0.08L | 3 | 21: +20 · 22: -1 · 23: -1 · 24: +26 · 25: -8 |
| NIFTY | 1h | morning_star | near10 | atr1 | R4be | sell_put | 6 | 50 | +802 | +215 | +587 | +4,412 / -1,002 | +0.05L / +0.05L / +0.04L | 0.10L | 2 | 21: +7 · 22: +2 · 23: -2 · 24: +8 · 25: -10 |
| NIFTY | 1h | morning_star | near10 | atr1 | R4be | sell_put_stop | 6 | 50 | +181 | +841 | -660 | +2,019 / -738 | +0.01L / +0.01L / +0.01L | 0.05L | 2 | 21: +3 · 22: +1 · 23: -1 · 24: +3 · 25: -5 |
| NIFTY | 1h | morning_star | near10 | atr1 | R4be | put_spread | 6 | 50 | +121 | +443 | -322 | +2,278 / -958 | +0.02L / +0.01L / -0.00L | 0.07L | 2 | 21: +4 · 22: +0 · 23: -1 · 24: +4 · 25: -7 |
| NIFTY | 1h | morning_star | near10 | atr1 | hold | buy_call | 6 | 33 | +5,206 | -791 | +5,997 | +6,988 / +4,314 | +0.32L / +0.31L / +0.31L | 0.09L | 3 | 21: +20 · 22: -6 · 23: -1 · 24: +26 · 25: -8 |
| NIFTY | 1h | morning_star | near10 | atr1 | hold | sell_put | 6 | 50 | +677 | -1,236 | +1,912 | +4,034 / -1,002 | +0.04L / +0.04L / +0.04L | 0.10L | 2 | 21: +7 · 22: +1 · 23: -2 · 24: +8 · 25: -10 |
| NIFTY | 1h | morning_star | near10 | atr1 | hold | sell_put_stop | 6 | 50 | +347 | +1,773 | -1,426 | +2,518 / -738 | +0.02L / +0.02L / +0.02L | 0.05L | 2 | 21: +3 · 22: +2 · 23: -1 · 24: +3 · 25: -5 |
| NIFTY | 1h | morning_star | near10 | atr1 | hold | put_spread | 6 | 33 | -106 | +746 | -852 | +1,597 / -958 | +0.00L / -0.01L / -0.01L | 0.07L | 3 | 21: +4 · 22: -1 · 23: -1 · 24: +4 · 25: -7 |
| NIFTY | 1h | morning_star | none | atr0.5 | R4 | buy_call | 6 | 33 | +5,245 | +1,492 | +3,753 | +8,010 / +3,863 | +0.32L / +0.31L / +0.31L | 0.06L | 3 | 21: +20 · 22: -4 · 23: -1 · 24: +22 · 25: -5 |
| NIFTY | 1h | morning_star | none | atr0.5 | R4 | sell_put | 6 | 50 | +1,164 | -800 | +1,964 | +3,597 / -53 | +0.07L / +0.07L / +0.07L | 0.07L | 2 | 21: +7 · 22: +0 · 23: -1 · 24: +8 · 25: -7 |
| NIFTY | 1h | morning_star | none | atr0.5 | R4 | sell_put_stop | 6 | 50 | +415 | +495 | -80 | +1,919 / -337 | +0.03L / +0.02L / +0.02L | 0.05L | 2 | 21: +3 · 22: +1 · 23: -1 · 24: +4 · 25: -5 |
| NIFTY | 1h | morning_star | none | atr0.5 | R4 | put_spread | 6 | 33 | +249 | -511 | +760 | +1,441 / -346 | +0.02L / +0.01L / +0.01L | 0.05L | 3 | 21: +4 · 22: -1 · 23: -1 · 24: +4 · 25: -5 |
| NIFTY | 1h | morning_star | none | atr0.5 | R4be | buy_call | 6 | 33 | +5,676 | -1,534 | +7,211 | +9,304 / +3,863 | +0.34L / +0.34L / +0.34L | 0.05L | 3 | 21: +20 · 22: -1 · 23: -1 · 24: +22 · 25: -5 |
| NIFTY | 1h | morning_star | none | atr0.5 | R4be | sell_put | 6 | 50 | +1,435 | -661 | +2,097 | +4,412 / -53 | +0.09L / +0.09L / +0.08L | 0.07L | 2 | 21: +7 · 22: +2 · 23: -1 · 24: +8 · 25: -7 |
| NIFTY | 1h | morning_star | none | atr0.5 | R4be | sell_put_stop | 6 | 50 | +488 | +26 | +461 | +2,137 / -337 | +0.03L / +0.03L / +0.03L | 0.05L | 2 | 21: +3 · 22: +2 · 23: -1 · 24: +4 · 25: -5 |
| NIFTY | 1h | morning_star | none | atr0.5 | R4be | put_spread | 6 | 50 | +528 | -170 | +699 | +2,278 / -346 | +0.04L / +0.03L / +0.02L | 0.05L | 2 | 21: +4 · 22: +0 · 23: -1 · 24: +4 · 25: -5 |
| NIFTY | 1h | morning_star | none | atr0.5 | hold | buy_call | 6 | 33 | +6,026 | +226 | +5,800 | +8,010 / +5,035 | +0.37L / +0.36L / +0.36L | 0.06L | 3 | 21: +20 · 22: -4 · 23: -1 · 24: +26 · 25: -5 |
| NIFTY | 1h | morning_star | none | atr0.5 | hold | sell_put | 6 | 50 | +1,185 | +235 | +950 | +3,597 / -21 | +0.07L / +0.07L / +0.07L | 0.07L | 2 | 21: +7 · 22: +0 · 23: -1 · 24: +8 · 25: -7 |
| NIFTY | 1h | morning_star | none | atr0.5 | hold | sell_put_stop | 6 | 50 | +425 | -1,497 | +1,922 | +1,919 / -322 | +0.03L / +0.03L / +0.02L | 0.05L | 2 | 21: +3 · 22: +1 · 23: -1 · 24: +4 · 25: -5 |
| NIFTY | 1h | morning_star | none | atr0.5 | hold | put_spread | 6 | 33 | +262 | -692 | +954 | +1,441 / -328 | +0.02L / +0.02L / +0.01L | 0.05L | 3 | 21: +4 · 22: -1 · 23: -1 · 24: +4 · 25: -5 |
| NIFTY | 1h | morning_star | none | atr1 | R4 | buy_call | 6 | 33 | +5,206 | -2,487 | +7,692 | +6,988 / +4,314 | +0.32L / +0.31L / +0.31L | 0.09L | 3 | 21: +20 · 22: -6 · 23: -1 · 24: +26 · 25: -8 |
| NIFTY | 1h | morning_star | none | atr1 | R4 | sell_put | 6 | 50 | +677 | -62 | +739 | +4,034 / -1,002 | +0.04L / +0.04L / +0.04L | 0.10L | 2 | 21: +7 · 22: +1 · 23: -2 · 24: +8 · 25: -10 |
| NIFTY | 1h | morning_star | none | atr1 | R4 | sell_put_stop | 6 | 50 | +347 | -965 | +1,313 | +2,518 / -738 | +0.02L / +0.02L / +0.02L | 0.05L | 2 | 21: +3 · 22: +2 · 23: -1 · 24: +3 · 25: -5 |
| NIFTY | 1h | morning_star | none | atr1 | R4 | put_spread | 6 | 33 | -106 | -648 | +542 | +1,597 / -958 | +0.00L / -0.01L / -0.01L | 0.07L | 3 | 21: +4 · 22: -1 · 23: -1 · 24: +4 · 25: -7 |
| NIFTY | 1h | morning_star | none | atr1 | R4be | buy_call | 6 | 33 | +5,977 | -1,830 | +7,808 | +9,304 / +4,314 | +0.36L / +0.36L / +0.35L | 0.08L | 3 | 21: +20 · 22: -1 · 23: -1 · 24: +26 · 25: -8 |
| NIFTY | 1h | morning_star | none | atr1 | R4be | sell_put | 6 | 50 | +802 | -827 | +1,630 | +4,412 / -1,002 | +0.05L / +0.05L / +0.04L | 0.10L | 2 | 21: +7 · 22: +2 · 23: -2 · 24: +8 · 25: -10 |
| NIFTY | 1h | morning_star | none | atr1 | R4be | sell_put_stop | 6 | 50 | +181 | -1,048 | +1,229 | +2,019 / -738 | +0.01L / +0.01L / +0.01L | 0.05L | 2 | 21: +3 · 22: +1 · 23: -1 · 24: +3 · 25: -5 |
| NIFTY | 1h | morning_star | none | atr1 | R4be | put_spread | 6 | 50 | +121 | -449 | +569 | +2,278 / -958 | +0.02L / +0.01L / -0.00L | 0.07L | 2 | 21: +4 · 22: +0 · 23: -1 · 24: +4 · 25: -7 |
| NIFTY | 1h | morning_star | none | atr1 | hold | buy_call | 6 | 33 | +5,206 | -811 | +6,017 | +6,988 / +4,314 | +0.32L / +0.31L / +0.31L | 0.09L | 3 | 21: +20 · 22: -6 · 23: -1 · 24: +26 · 25: -8 |
| NIFTY | 1h | morning_star | none | atr1 | hold | sell_put | 6 | 50 | +677 | +1,321 | -645 | +4,034 / -1,002 | +0.04L / +0.04L / +0.04L | 0.10L | 2 | 21: +7 · 22: +1 · 23: -2 · 24: +8 · 25: -10 |
| NIFTY | 1h | morning_star | none | atr1 | hold | sell_put_stop | 6 | 50 | +347 | +41 | +306 | +2,518 / -738 | +0.02L / +0.02L / +0.02L | 0.05L | 2 | 21: +3 · 22: +2 · 23: -1 · 24: +3 · 25: -5 |
| NIFTY | 1h | morning_star | none | atr1 | hold | put_spread | 6 | 33 | -106 | -931 | +824 | +1,597 / -958 | +0.00L / -0.01L / -0.01L | 0.07L | 3 | 21: +4 · 22: -1 · 23: -1 · 24: +4 · 25: -7 |
| NIFTY | 1h | bullish_harami | near10 | atr0.5 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr0.5 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr0.5 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr0.5 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr0.5 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr0.5 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr0.5 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr0.5 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr0.5 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr0.5 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr0.5 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr0.5 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | near10 | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr0.5 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr0.5 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr0.5 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr0.5 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr0.5 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr0.5 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr0.5 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr0.5 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr0.5 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr0.5 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr0.5 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr0.5 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr1 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr1 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr1 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr1 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | bullish_harami | none | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | buy_call | 54 | 22 | -409 | +749 | -1,157 | -1,418 / +529 | -0.19L / -0.22L / -0.26L | 0.51L | 5 | 20: -12 · 21: -13 · 22: -12 · 23: +32 · 24: +23 · 25: -31 · 26: -9 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | sell_put | 54 | 43 | +554 | +85 | +469 | +156 / +924 | +0.33L / +0.30L / +0.26L | 0.27L | 3 | 20: +5 · 21: +1 · 22: -3 · 23: +8 · 24: -2 · 25: +21 · 26: -1 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | sell_put_stop | 54 | 46 | +122 | +522 | -400 | +137 / +108 | +0.10L / +0.07L / +0.03L | 0.21L | 3 | 20: +3 · 21: +3 · 22: -2 · 23: +4 · 24: -9 · 25: +10 · 26: -1 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | put_spread | 54 | 41 | +75 | -155 | +230 | -252 / +378 | +0.11L / +0.04L / -0.03L | 0.18L | 2 | 20: +2 · 21: -7 · 22: -2 · 23: +2 · 24: +3 · 25: +5 · 26: +1 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | buy_call | 54 | 20 | -502 | -417 | -84 | -932 / -103 | -0.24L / -0.27L / -0.31L | 0.59L | 5 | 20: -6 · 21: -9 · 22: -9 · 23: +23 · 24: +22 · 25: -43 · 26: -5 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | sell_put | 54 | 48 | +304 | +790 | -486 | +224 / +379 | +0.20L / +0.16L / +0.13L | 0.28L | 3 | 20: +9 · 21: +5 · 22: -8 · 23: +5 · 24: -3 · 25: +11 · 26: -2 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | sell_put_stop | 54 | 50 | +38 | -10 | +48 | +179 / -93 | +0.06L / +0.02L / -0.01L | 0.22L | 3 | 20: +5 · 21: +4 · 22: -5 · 23: +2 · 24: -9 · 25: +6 · 26: -1 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | put_spread | 54 | 43 | -104 | -364 | +260 | -188 / -26 | +0.01L / -0.06L / -0.13L | 0.18L | 4 | 20: +4 · 21: -4 · 22: -6 · 23: +0 · 24: +1 · 25: -1 · 26: -0 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr0.5 | hold | buy_call | 54 | 22 | -402 | +65 | -468 | -1,418 / +541 | -0.18L / -0.22L / -0.25L | 0.51L | 5 | 20: -12 · 21: -13 · 22: -12 · 23: +28 · 24: +27 · 25: -31 · 26: -9 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr0.5 | hold | sell_put | 54 | 43 | +570 | +324 | +246 | +156 / +955 | +0.34L / +0.31L / +0.27L | 0.26L | 3 | 20: +5 · 21: +1 · 22: -3 · 23: +8 · 24: -2 · 25: +21 · 26: -1 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr0.5 | hold | sell_put_stop | 54 | 46 | +128 | +29 | +99 | +137 / +121 | +0.10L / +0.07L / +0.03L | 0.21L | 3 | 20: +3 · 21: +3 · 22: -2 · 23: +4 · 24: -9 · 25: +10 · 26: -1 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr0.5 | hold | put_spread | 54 | 41 | +87 | -133 | +220 | -252 / +402 | +0.12L / +0.05L / -0.02L | 0.18L | 2 | 20: +2 · 21: -7 · 22: -2 · 23: +3 · 24: +3 · 25: +5 · 26: +1 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | R4 | buy_call | 54 | 24 | -732 | -541 | -191 | -1,683 / +151 | -0.36L / -0.40L / -0.43L | 0.54L | 5 | 20: -14 · 21: -10 · 22: -20 · 23: +26 · 24: +20 · 25: -31 · 26: -10 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | R4 | sell_put | 54 | 44 | -397 | -329 | -68 | -632 / -179 | -0.18L / -0.21L / -0.25L | 0.47L | 4 | 20: +1 · 21: -3 · 22: -15 · 23: +3 · 24: -26 · 25: +20 · 26: -2 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | R4 | sell_put_stop | 54 | 48 | -351 | +79 | -430 | -87 / -596 | -0.15L / -0.19L / -0.22L | 0.32L | 3 | 20: +1 · 21: +2 · 22: -5 · 23: +2 · 24: -25 · 25: +8 · 26: -2 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | R4 | put_spread | 54 | 43 | -439 | +283 | -722 | -763 / -138 | -0.17L / -0.24L / -0.31L | 0.35L | 5 | 20: -1 · 21: -9 · 22: -10 · 23: -2 · 24: -6 · 25: +4 · 26: +0 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | R4be | buy_call | 54 | 22 | -937 | -120 | -817 | -1,416 / -492 | -0.47L / -0.51L / -0.54L | 0.62L | 5 | 20: -12 · 21: -5 · 22: -20 · 23: +16 · 24: +20 · 25: -43 · 26: -6 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put | 54 | 46 | -587 | -278 | -309 | -492 / -676 | -0.28L / -0.32L / -0.35L | 0.47L | 4 | 20: -0 · 21: +3 · 22: -15 · 23: +1 · 24: -26 · 25: +10 · 26: -3 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put_stop | 54 | 48 | -415 | +337 | -753 | -52 / -753 | -0.19L / -0.22L / -0.26L | 0.36L | 3 | 20: +1 · 21: +3 · 22: -5 · 23: +2 · 24: -25 · 25: +5 · 26: -2 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | R4be | put_spread | 54 | 44 | -551 | -591 | +40 | -631 / -477 | -0.23L / -0.30L / -0.37L | 0.32L | 7 | 20: -3 · 21: -4 · 22: -10 · 23: -4 · 24: -6 · 25: -2 · 26: -1 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | hold | buy_call | 54 | 24 | -759 | -530 | -229 | -1,739 / +151 | -0.37L / -0.41L / -0.44L | 0.54L | 5 | 20: -14 · 21: -12 · 22: -20 · 23: +26 · 24: +20 · 25: -31 · 26: -10 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put | 54 | 44 | -393 | -82 | -311 | -623 / -179 | -0.18L / -0.21L / -0.25L | 0.47L | 4 | 20: +1 · 21: -3 · 22: -15 · 23: +3 · 24: -26 · 25: +20 · 26: -2 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put_stop | 54 | 48 | -348 | +576 | -923 | -80 / -596 | -0.15L / -0.19L / -0.22L | 0.32L | 3 | 20: +1 · 21: +2 · 22: -5 · 23: +2 · 24: -25 · 25: +8 · 26: -2 |
| NIFTY | 1h | ichimoku_cloud_cross | near10 | atr1 | hold | put_spread | 54 | 43 | -436 | -272 | -164 | -757 / -138 | -0.17L / -0.24L / -0.31L | 0.34L | 5 | 20: -1 · 21: -9 · 22: -10 · 23: -2 · 24: -6 · 25: +4 · 26: +0 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr0.5 | R4 | buy_call | 63 | 30 | +1,943 | -389 | +2,332 | +2,100 / +1,758 | +1.26L / +1.22L / +1.18L | 0.51L | 2 | 20: +65 · 21: -13 · 22: +20 · 23: +32 · 24: +23 · 25: +5 · 26: -9 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr0.5 | R4 | sell_put | 63 | 48 | +1,262 | +65 | +1,197 | +1,384 / +1,118 | +0.84L / +0.79L / +0.75L | 0.26L | 2 | 20: +33 · 21: +1 · 22: +13 · 23: +8 · 24: -2 · 25: +28 · 26: -1 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr0.5 | R4 | sell_put_stop | 63 | 51 | +484 | +237 | +247 | +734 / +192 | +0.35L / +0.31L / +0.26L | 0.19L | 2 | 20: +15 · 21: +3 · 22: +7 · 23: +4 · 24: -9 · 25: +12 · 26: -1 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr0.5 | R4 | put_spread | 63 | 46 | +482 | +155 | +327 | +469 / +497 | +0.39L / +0.30L / +0.22L | 0.18L | 1 | 20: +16 · 21: -7 · 22: +6 · 23: +2 · 24: +3 · 25: +9 · 26: +1 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr0.5 | R4be | buy_call | 63 | 29 | +1,863 | +221 | +1,642 | +2,472 / +1,148 | +1.21L / +1.17L / +1.13L | 0.48L | 3 | 20: +70 · 21: -9 · 22: +23 · 23: +23 · 24: +22 · 25: -7 · 26: -5 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr0.5 | R4be | sell_put | 63 | 52 | +1,048 | -496 | +1,543 | +1,435 / +593 | +0.70L / +0.66L / +0.62L | 0.26L | 2 | 20: +36 · 21: +5 · 22: +8 · 23: +5 · 24: -3 · 25: +17 · 26: -2 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr0.5 | R4be | sell_put_stop | 63 | 54 | +412 | -294 | +706 | +766 / -2 | +0.30L / +0.26L / +0.22L | 0.19L | 2 | 20: +18 · 21: +4 · 22: +4 · 23: +2 · 24: -9 · 25: +8 · 26: -1 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr0.5 | R4be | put_spread | 63 | 48 | +328 | -466 | +794 | +517 / +107 | +0.29L / +0.21L / +0.12L | 0.14L | 2 | 20: +18 · 21: -4 · 22: +3 · 23: +0 · 24: +1 · 25: +2 · 26: -0 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr0.5 | hold | buy_call | 63 | 30 | +2,110 | +852 | +1,258 | +2,400 / +1,770 | +1.37L / +1.33L / +1.29L | 0.51L | 2 | 20: +69 · 21: -13 · 22: +26 · 23: +28 · 24: +27 · 25: +5 · 26: -9 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr0.5 | hold | sell_put | 63 | 48 | +1,295 | +1,063 | +233 | +1,420 / +1,149 | +0.86L / +0.82L / +0.78L | 0.26L | 2 | 20: +34 · 21: +1 · 22: +13 · 23: +8 · 24: -2 · 25: +28 · 26: -1 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr0.5 | hold | sell_put_stop | 63 | 51 | +503 | +208 | +294 | +758 / +203 | +0.36L / +0.32L / +0.28L | 0.19L | 2 | 20: +15 · 21: +3 · 22: +7 · 23: +4 · 24: -9 · 25: +12 · 26: -1 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr0.5 | hold | put_spread | 63 | 46 | +502 | +57 | +445 | +487 / +520 | +0.40L / +0.32L / +0.23L | 0.18L | 1 | 20: +16 · 21: -7 · 22: +7 · 23: +3 · 24: +3 · 25: +9 · 26: +1 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr1 | R4 | buy_call | 63 | 32 | +1,811 | -474 | +2,285 | +2,166 / +1,394 | +1.18L / +1.14L / +1.10L | 0.52L | 2 | 20: +66 · 21: -10 · 22: +18 · 23: +26 · 24: +20 · 25: +5 · 26: -10 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr1 | R4 | sell_put | 63 | 49 | +426 | +33 | +393 | +743 / +54 | +0.31L / +0.27L / +0.23L | 0.31L | 3 | 20: +27 · 21: -3 · 22: +1 · 23: +3 · 24: -26 · 25: +26 · 26: -2 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr1 | R4 | sell_put_stop | 63 | 52 | +16 | +349 | -334 | +463 / -509 | +0.05L / +0.01L / -0.03L | 0.26L | 2 | 20: +10 · 21: +2 · 22: +4 · 23: +2 · 24: -25 · 25: +10 · 26: -2 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr1 | R4 | put_spread | 63 | 48 | +20 | -154 | +174 | +38 / -1 | +0.09L / +0.01L / -0.07L | 0.28L | 4 | 20: +11 · 21: -9 · 22: -1 · 23: -2 · 24: -6 · 25: +8 · 26: +0 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr1 | R4be | buy_call | 63 | 30 | +1,635 | +117 | +1,518 | +2,370 / +773 | +1.07L / +1.03L / +0.99L | 0.49L | 3 | 20: +68 · 21: -5 · 22: +18 · 23: +16 · 24: +20 · 25: -7 · 26: -6 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr1 | R4be | sell_put | 63 | 51 | +263 | +2 | +261 | +850 / -426 | +0.21L / +0.17L / +0.12L | 0.30L | 2 | 20: +25 · 21: +3 · 22: +1 · 23: +1 · 24: -26 · 25: +16 · 26: -3 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr1 | R4be | sell_put_stop | 63 | 52 | -40 | +193 | -233 | +490 / -660 | +0.02L / -0.02L / -0.07L | 0.27L | 2 | 20: +10 · 21: +3 · 22: +4 · 23: +2 · 24: -25 · 25: +7 · 26: -2 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr1 | R4be | put_spread | 63 | 49 | -76 | -190 | +114 | +139 / -328 | +0.03L / -0.05L / -0.13L | 0.23L | 5 | 20: +10 · 21: -4 · 22: -1 · 23: -4 · 24: -6 · 25: +1 · 26: -1 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr1 | hold | buy_call | 63 | 32 | +1,787 | -249 | +2,037 | +2,123 / +1,394 | +1.17L / +1.13L / +1.09L | 0.52L | 2 | 20: +66 · 21: -12 · 22: +18 · 23: +26 · 24: +20 · 25: +5 · 26: -10 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr1 | hold | sell_put | 63 | 49 | +430 | +626 | -197 | +750 / +54 | +0.31L / +0.27L / +0.23L | 0.31L | 3 | 20: +27 · 21: -3 · 22: +1 · 23: +3 · 24: -26 · 25: +26 · 26: -2 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr1 | hold | sell_put_stop | 63 | 52 | +18 | -181 | +200 | +468 / -509 | +0.05L / +0.01L / -0.03L | 0.26L | 2 | 20: +10 · 21: +2 · 22: +4 · 23: +2 · 24: -25 · 25: +10 · 26: -2 |
| NIFTY | 1h | ichimoku_cloud_cross | none | atr1 | hold | put_spread | 63 | 48 | +22 | -524 | +546 | +42 / -1 | +0.10L / +0.01L / -0.07L | 0.28L | 4 | 20: +11 · 21: -9 · 22: -1 · 23: -2 · 24: -6 · 25: +8 · 26: +0 |
| NIFTY | 4h | morning_star | near10 | atr0.5 | R4 | buy_call | 7 | 14 | -3,947 | -2,238 | -1,709 | -7,584 / -3,341 | -0.27L / -0.28L / -0.28L | 0.29L | 4 | 22: -8 · 23: -4 · 24: -13 · 25: +12 · 26: -15 |
| NIFTY | 4h | morning_star | near10 | atr0.5 | R4 | sell_put | 7 | 29 | -3,739 | +939 | -4,677 | -3,473 / -3,783 | -0.26L / -0.26L / -0.27L | 0.30L | 4 | 22: -3 · 23: -1 · 24: -18 · 25: +12 · 26: -16 |
| NIFTY | 4h | morning_star | near10 | atr0.5 | R4 | sell_put_stop | 7 | 43 | -1,685 | +1,542 | -3,226 | -1,490 / -1,717 | -0.11L / -0.12L / -0.12L | 0.15L | 3 | 22: -1 · 23: +1 · 24: -8 · 25: +4 · 26: -8 |
| NIFTY | 4h | morning_star | near10 | atr0.5 | R4 | put_spread | 7 | 14 | -2,061 | -189 | -1,872 | -2,228 / -2,033 | -0.14L / -0.14L / -0.15L | 0.14L | 4 | 22: -2 · 23: -2 · 24: -8 · 25: +2 · 26: -5 |
| NIFTY | 4h | morning_star | near10 | atr0.5 | R4be | buy_call | 7 | 14 | -2,741 | +1,684 | -4,425 | -7,584 / -1,934 | -0.19L / -0.19L / -0.20L | 0.24L | 4 | 22: -8 · 23: -1 · 24: -13 · 25: +12 · 26: -10 |
| NIFTY | 4h | morning_star | near10 | atr0.5 | R4be | sell_put | 7 | 57 | -916 | +3,337 | -4,253 | -3,473 / -490 | -0.06L / -0.06L / -0.07L | 0.20L | 2 | 22: -3 · 23: +2 · 24: -18 · 25: +12 · 26: +1 |
| NIFTY | 4h | morning_star | near10 | atr0.5 | R4be | sell_put_stop | 7 | 57 | -188 | +734 | -921 | -1,490 / +29 | -0.01L / -0.01L / -0.02L | 0.09L | 2 | 22: -1 · 23: +1 · 24: -8 · 25: +4 · 26: +2 |
| NIFTY | 4h | morning_star | near10 | atr0.5 | R4be | put_spread | 7 | 29 | -1,260 | -680 | -580 | -2,228 / -1,099 | -0.08L / -0.09L / -0.10L | 0.09L | 3 | 22: -2 · 23: +1 · 24: -8 · 25: +2 · 26: -1 |
| NIFTY | 4h | morning_star | near10 | atr0.5 | hold | buy_call | 7 | 14 | -3,947 | -2,110 | -1,837 | -7,584 / -3,341 | -0.27L / -0.28L / -0.28L | 0.29L | 4 | 22: -8 · 23: -4 · 24: -13 · 25: +12 · 26: -15 |
| NIFTY | 4h | morning_star | near10 | atr0.5 | hold | sell_put | 7 | 29 | -3,739 | +1,363 | -5,101 | -3,473 / -3,783 | -0.26L / -0.26L / -0.27L | 0.30L | 4 | 22: -3 · 23: -1 · 24: -18 · 25: +12 · 26: -16 |
| NIFTY | 4h | morning_star | near10 | atr0.5 | hold | sell_put_stop | 7 | 43 | -1,685 | +1,102 | -2,787 | -1,490 / -1,717 | -0.11L / -0.12L / -0.12L | 0.15L | 3 | 22: -1 · 23: +1 · 24: -8 · 25: +4 · 26: -8 |
| NIFTY | 4h | morning_star | near10 | atr0.5 | hold | put_spread | 7 | 14 | -2,061 | -261 | -1,799 | -2,228 / -2,033 | -0.14L / -0.14L / -0.15L | 0.14L | 4 | 22: -2 · 23: -2 · 24: -8 · 25: +2 · 26: -5 |
| NIFTY | 4h | morning_star | near10 | atr1 | R4 | buy_call | 7 | 29 | -3,777 | -1,409 | -2,368 | +3,057 / -4,916 | -0.26L / -0.26L / -0.27L | 0.33L | 3 | 22: +3 · 23: -5 · 24: -18 · 25: +12 · 26: -19 |
| NIFTY | 4h | morning_star | near10 | atr1 | R4 | sell_put | 7 | 43 | -5,102 | +3,570 | -8,672 | +11,256 / -7,829 | -0.35L / -0.36L / -0.36L | 0.49L | 3 | 22: +11 · 23: -4 · 24: -26 · 25: +12 · 26: -28 |
| NIFTY | 4h | morning_star | near10 | atr1 | R4 | sell_put_stop | 7 | 43 | -1,047 | +695 | -1,742 | +5,080 / -2,069 | -0.07L / -0.07L / -0.08L | 0.16L | 3 | 22: +5 · 23: -1 · 24: -6 · 25: +4 · 26: -10 |
| NIFTY | 4h | morning_star | near10 | atr1 | R4 | put_spread | 7 | 29 | -2,709 | -55 | -2,654 | +4,335 / -3,883 | -0.18L / -0.19L / -0.20L | 0.25L | 3 | 22: +4 · 23: -4 · 24: -13 · 25: +2 · 26: -7 |
| NIFTY | 4h | morning_star | near10 | atr1 | R4be | buy_call | 7 | 29 | -3,031 | -1,862 | -1,169 | +3,057 / -4,045 | -0.21L / -0.21L / -0.22L | 0.33L | 3 | 22: +3 · 23: -5 · 24: -12 · 25: +12 · 26: -19 |
| NIFTY | 4h | morning_star | near10 | atr1 | R4be | sell_put | 7 | 57 | -3,519 | -1,617 | -1,903 | +11,256 / -5,982 | -0.24L / -0.25L / -0.25L | 0.42L | 3 | 22: +11 · 23: -4 · 24: -15 · 25: +12 · 26: -28 |
| NIFTY | 4h | morning_star | near10 | atr1 | R4be | sell_put_stop | 7 | 57 | -813 | -208 | -605 | +5,080 / -1,795 | -0.05L / -0.06L / -0.06L | 0.16L | 3 | 22: +5 · 23: -1 · 24: -4 · 25: +4 · 26: -10 |
| NIFTY | 4h | morning_star | near10 | atr1 | R4be | put_spread | 7 | 29 | -1,759 | -687 | -1,073 | +4,335 / -2,775 | -0.11L / -0.12L / -0.13L | 0.18L | 3 | 22: +4 · 23: -4 · 24: -7 · 25: +2 · 26: -7 |
| NIFTY | 4h | morning_star | near10 | atr1 | hold | buy_call | 7 | 29 | -3,777 | +2,816 | -6,593 | +3,057 / -4,916 | -0.26L / -0.26L / -0.27L | 0.33L | 3 | 22: +3 · 23: -5 · 24: -18 · 25: +12 · 26: -19 |
| NIFTY | 4h | morning_star | near10 | atr1 | hold | sell_put | 7 | 43 | -5,102 | +2,983 | -8,085 | +11,256 / -7,829 | -0.35L / -0.36L / -0.36L | 0.49L | 3 | 22: +11 · 23: -4 · 24: -26 · 25: +12 · 26: -28 |
| NIFTY | 4h | morning_star | near10 | atr1 | hold | sell_put_stop | 7 | 43 | -1,047 | +228 | -1,276 | +5,080 / -2,069 | -0.07L / -0.07L / -0.08L | 0.16L | 3 | 22: +5 · 23: -1 · 24: -6 · 25: +4 · 26: -10 |
| NIFTY | 4h | morning_star | near10 | atr1 | hold | put_spread | 7 | 29 | -2,709 | +885 | -3,594 | +4,335 / -3,883 | -0.18L / -0.19L / -0.20L | 0.25L | 3 | 22: +4 · 23: -4 · 24: -13 · 25: +2 · 26: -7 |
| NIFTY | 4h | morning_star | none | atr0.5 | R4 | buy_call | 8 | 25 | -830 | +3,568 | -4,398 | -7,584 / +135 | -0.06L / -0.07L / -0.07L | 0.29L | 4 | 22: -8 · 23: -4 · 24: -13 · 25: +33 · 26: -15 |
| NIFTY | 4h | morning_star | none | atr0.5 | R4 | sell_put | 8 | 38 | -2,507 | +2,907 | -5,414 | -3,473 / -2,369 | -0.20L / -0.20L / -0.21L | 0.30L | 4 | 22: -3 · 23: -1 · 24: -18 · 25: +18 · 26: -16 |
| NIFTY | 4h | morning_star | none | atr0.5 | R4 | sell_put_stop | 8 | 50 | -1,270 | +746 | -2,017 | -1,490 / -1,239 | -0.10L / -0.10L / -0.11L | 0.15L | 3 | 22: -1 · 23: +1 · 24: -8 · 25: +6 · 26: -8 |
| NIFTY | 4h | morning_star | none | atr0.5 | R4 | put_spread | 8 | 25 | -1,271 | +1,566 | -2,837 | -2,228 / -1,134 | -0.09L / -0.10L / -0.11L | 0.12L | 4 | 22: -2 · 23: -2 · 24: -8 · 25: +6 · 26: -5 |
| NIFTY | 4h | morning_star | none | atr0.5 | R4be | buy_call | 8 | 25 | +225 | -1,215 | +1,440 | -7,584 / +1,341 | +0.02L / +0.02L / +0.01L | 0.24L | 4 | 22: -8 · 23: -1 · 24: -13 · 25: +33 · 26: -10 |
| NIFTY | 4h | morning_star | none | atr0.5 | R4be | sell_put | 8 | 62 | -37 | +1,326 | -1,363 | -3,473 / +454 | +0.00L / -0.00L / -0.01L | 0.20L | 2 | 22: -3 · 23: +2 · 24: -18 · 25: +18 · 26: +1 |
| NIFTY | 4h | morning_star | none | atr0.5 | R4be | sell_put_stop | 8 | 62 | +39 | +1,305 | -1,266 | -1,490 / +258 | +0.01L / +0.00L / -0.00L | 0.09L | 2 | 22: -1 · 23: +1 · 24: -8 · 25: +6 · 26: +2 |
| NIFTY | 4h | morning_star | none | atr0.5 | R4be | put_spread | 8 | 38 | -570 | +24 | -594 | -2,228 / -334 | -0.04L / -0.05L / -0.06L | 0.09L | 3 | 22: -2 · 23: +1 · 24: -8 · 25: +6 · 26: -1 |
| NIFTY | 4h | morning_star | none | atr0.5 | hold | buy_call | 8 | 25 | -830 | -3,604 | +2,774 | -7,584 / +135 | -0.06L / -0.07L / -0.07L | 0.29L | 4 | 22: -8 · 23: -4 · 24: -13 · 25: +33 · 26: -15 |
| NIFTY | 4h | morning_star | none | atr0.5 | hold | sell_put | 8 | 38 | -2,507 | +104 | -2,611 | -3,473 / -2,369 | -0.20L / -0.20L / -0.21L | 0.30L | 4 | 22: -3 · 23: -1 · 24: -18 · 25: +18 · 26: -16 |
| NIFTY | 4h | morning_star | none | atr0.5 | hold | sell_put_stop | 8 | 50 | -1,270 | +245 | -1,515 | -1,490 / -1,239 | -0.10L / -0.10L / -0.11L | 0.15L | 3 | 22: -1 · 23: +1 · 24: -8 · 25: +6 · 26: -8 |
| NIFTY | 4h | morning_star | none | atr0.5 | hold | put_spread | 8 | 25 | -1,271 | +23 | -1,294 | -2,228 / -1,134 | -0.09L / -0.10L / -0.11L | 0.12L | 4 | 22: -2 · 23: -2 · 24: -8 · 25: +6 · 26: -5 |
| NIFTY | 4h | morning_star | none | atr1 | R4 | buy_call | 8 | 38 | -681 | -2,336 | +1,656 | +3,057 / -1,215 | -0.05L / -0.05L / -0.06L | 0.33L | 3 | 22: +3 · 23: -5 · 24: -18 · 25: +33 · 26: -19 |
| NIFTY | 4h | morning_star | none | atr1 | R4 | sell_put | 8 | 50 | -3,700 | +2,112 | -5,812 | +11,256 / -5,837 | -0.29L / -0.30L / -0.30L | 0.43L | 3 | 22: +11 · 23: -4 · 24: -26 · 25: +18 · 26: -28 |
| NIFTY | 4h | morning_star | none | atr1 | R4 | sell_put_stop | 8 | 50 | -821 | -1,054 | +233 | +5,080 / -1,664 | -0.06L / -0.07L / -0.07L | 0.16L | 3 | 22: +5 · 23: -1 · 24: -6 · 25: +4 · 26: -10 |
| NIFTY | 4h | morning_star | none | atr1 | R4 | put_spread | 8 | 38 | -1,838 | +32 | -1,870 | +4,335 / -2,720 | -0.14L / -0.15L / -0.16L | 0.20L | 3 | 22: +4 · 23: -4 · 24: -13 · 25: +6 · 26: -7 |
| NIFTY | 4h | morning_star | none | atr1 | R4be | buy_call | 8 | 38 | -28 | -3,554 | +3,526 | +3,057 / -469 | +0.00L / -0.00L / -0.01L | 0.33L | 3 | 22: +3 · 23: -5 · 24: -12 · 25: +33 · 26: -19 |
| NIFTY | 4h | morning_star | none | atr1 | R4be | sell_put | 8 | 62 | -2,315 | -1,652 | -663 | +11,256 / -4,254 | -0.18L / -0.19L / -0.19L | 0.42L | 3 | 22: +11 · 23: -4 · 24: -15 · 25: +18 · 26: -28 |
| NIFTY | 4h | morning_star | none | atr1 | R4be | sell_put_stop | 8 | 62 | -616 | +1,631 | -2,247 | +5,080 / -1,430 | -0.04L / -0.05L / -0.05L | 0.16L | 3 | 22: +5 · 23: -1 · 24: -4 · 25: +4 · 26: -10 |
| NIFTY | 4h | morning_star | none | atr1 | R4be | put_spread | 8 | 38 | -1,007 | +292 | -1,300 | +4,335 / -1,771 | -0.07L / -0.08L / -0.09L | 0.14L | 3 | 22: +4 · 23: -4 · 24: -7 · 25: +6 · 26: -7 |
| NIFTY | 4h | morning_star | none | atr1 | hold | buy_call | 8 | 38 | -681 | +1,813 | -2,494 | +3,057 / -1,215 | -0.05L / -0.05L / -0.06L | 0.33L | 3 | 22: +3 · 23: -5 · 24: -18 · 25: +33 · 26: -19 |
| NIFTY | 4h | morning_star | none | atr1 | hold | sell_put | 8 | 50 | -3,700 | +1,129 | -4,829 | +11,256 / -5,837 | -0.29L / -0.30L / -0.30L | 0.43L | 3 | 22: +11 · 23: -4 · 24: -26 · 25: +18 · 26: -28 |
| NIFTY | 4h | morning_star | none | atr1 | hold | sell_put_stop | 8 | 50 | -821 | +1,071 | -1,893 | +5,080 / -1,664 | -0.06L / -0.07L / -0.07L | 0.16L | 3 | 22: +5 · 23: -1 · 24: -6 · 25: +4 · 26: -10 |
| NIFTY | 4h | morning_star | none | atr1 | hold | put_spread | 8 | 38 | -1,838 | +7 | -1,845 | +4,335 / -2,720 | -0.14L / -0.15L / -0.16L | 0.20L | 3 | 22: +4 · 23: -4 · 24: -13 · 25: +6 · 26: -7 |
| NIFTY | 4h | bullish_harami | near10 | atr0.5 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr0.5 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr0.5 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr0.5 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr0.5 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr0.5 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr0.5 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr0.5 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr0.5 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr0.5 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr0.5 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr0.5 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | near10 | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr0.5 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr0.5 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr0.5 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr0.5 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr0.5 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr0.5 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr0.5 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr0.5 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr0.5 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr0.5 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr0.5 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr0.5 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr1 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr1 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr1 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr1 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | bullish_harami | none | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | buy_call | 22 | 45 | +5,187 | -1,425 | +6,613 | +6,447 / +4,600 | +1.16L / +1.14L / +1.13L | 0.34L | 2 | 20: +17 · 21: +18 · 22: +11 · 23: -12 · 24: +28 · 25: +59 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | sell_put | 22 | 77 | +4,839 | -346 | +5,185 | +5,118 / +4,709 | +1.08L / +1.06L / +1.05L | 0.12L | 1 | 20: +8 · 21: +23 · 22: +5 · 23: -2 · 24: +30 · 25: +37 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | sell_put_stop | 22 | 82 | +1,945 | +586 | +1,359 | +1,673 / +2,072 | +0.44L / +0.43L / +0.41L | 0.03L | 1 | 20: +5 · 21: +6 · 22: +1 · 23: -0 · 24: +10 · 25: +20 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | put_spread | 22 | 73 | +2,087 | +23 | +2,064 | +2,753 / +1,776 | +0.49L / +0.46L / +0.43L | 0.09L | 1 | 20: +3 · 21: +13 · 22: +3 · 23: -3 · 24: +14 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | buy_call | 22 | 45 | +5,235 | -645 | +5,879 | +6,596 / +4,600 | +1.17L / +1.15L / +1.14L | 0.33L | 2 | 20: +17 · 21: +19 · 22: +11 · 23: -12 · 24: +28 · 25: +59 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | sell_put | 22 | 77 | +4,746 | +703 | +4,043 | +4,826 / +4,709 | +1.06L / +1.04L / +1.03L | 0.12L | 1 | 20: +8 · 21: +21 · 22: +5 · 23: -2 · 24: +30 · 25: +37 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | sell_put_stop | 22 | 82 | +1,940 | +417 | +1,523 | +1,657 / +2,072 | +0.44L / +0.43L / +0.41L | 0.03L | 1 | 20: +5 · 21: +6 · 22: +1 · 23: -0 · 24: +10 · 25: +20 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | put_spread | 22 | 73 | +1,999 | -356 | +2,356 | +2,478 / +1,776 | +0.47L / +0.44L / +0.41L | 0.09L | 1 | 20: +3 · 21: +11 · 22: +3 · 23: -3 · 24: +14 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | hold | buy_call | 22 | 45 | +5,775 | +1,524 | +4,251 | +6,447 / +5,461 | +1.28L / +1.27L / +1.26L | 0.34L | 2 | 20: +17 · 21: +18 · 22: +11 · 23: -12 · 24: +28 · 25: +72 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | hold | sell_put | 22 | 77 | +4,847 | -1,996 | +6,844 | +5,118 / +4,721 | +1.08L / +1.07L / +1.05L | 0.12L | 1 | 20: +8 · 21: +23 · 22: +5 · 23: -2 · 24: +30 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | hold | sell_put_stop | 22 | 82 | +1,951 | +220 | +1,731 | +1,673 / +2,080 | +0.44L / +0.43L / +0.41L | 0.03L | 1 | 20: +5 · 21: +6 · 22: +1 · 23: -0 · 24: +10 · 25: +20 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr0.5 | hold | put_spread | 22 | 73 | +2,090 | -67 | +2,157 | +2,753 / +1,781 | +0.49L / +0.46L / +0.43L | 0.09L | 1 | 20: +3 · 21: +13 · 22: +3 · 23: -3 · 24: +14 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4 | buy_call | 22 | 45 | +5,487 | +2,295 | +3,193 | +6,059 / +5,221 | +1.22L / +1.21L / +1.19L | 0.37L | 2 | 20: +14 · 21: +18 · 22: +11 · 23: -14 · 24: +26 · 25: +72 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4 | sell_put | 22 | 77 | +4,131 | -183 | +4,315 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4 | sell_put_stop | 22 | 82 | +1,103 | +779 | +324 | +975 / +1,163 | +0.26L / +0.24L / +0.23L | 0.05L | 1 | 20: +2 · 21: +4 · 22: +0 · 23: -4 · 24: +5 · 25: +16 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4 | put_spread | 22 | 73 | +1,629 | -359 | +1,988 | +2,418 / +1,261 | +0.39L / +0.36L / +0.33L | 0.15L | 1 | 20: +1 · 21: +13 · 22: +3 · 23: -9 · 24: +13 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | buy_call | 22 | 45 | +5,487 | -229 | +5,716 | +6,059 / +5,221 | +1.22L / +1.21L / +1.19L | 0.37L | 2 | 20: +14 · 21: +18 · 22: +11 · 23: -14 · 24: +26 · 25: +72 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put | 22 | 77 | +4,131 | -1,323 | +5,454 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put_stop | 22 | 82 | +1,103 | +953 | +151 | +975 / +1,163 | +0.26L / +0.24L / +0.23L | 0.05L | 1 | 20: +2 · 21: +4 · 22: +0 · 23: -4 · 24: +5 · 25: +16 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | put_spread | 22 | 73 | +1,629 | -620 | +2,249 | +2,418 / +1,261 | +0.39L / +0.36L / +0.33L | 0.15L | 1 | 20: +1 · 21: +13 · 22: +3 · 23: -9 · 24: +13 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | buy_call | 22 | 45 | +5,487 | -2,535 | +8,023 | +6,059 / +5,221 | +1.22L / +1.21L / +1.19L | 0.37L | 2 | 20: +14 · 21: +18 · 22: +11 · 23: -14 · 24: +26 · 25: +72 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put | 22 | 77 | +4,131 | -299 | +4,431 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put_stop | 22 | 82 | +1,103 | -288 | +1,391 | +975 / +1,163 | +0.26L / +0.24L / +0.23L | 0.05L | 1 | 20: +2 · 21: +4 · 22: +0 · 23: -4 · 24: +5 · 25: +16 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | put_spread | 22 | 73 | +1,629 | -672 | +2,301 | +2,418 / +1,261 | +0.39L / +0.36L / +0.33L | 0.15L | 1 | 20: +1 · 21: +13 · 22: +3 · 23: -9 · 24: +13 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4 | buy_call | 22 | 45 | +5,187 | -1,164 | +6,352 | +6,447 / +4,600 | +1.16L / +1.14L / +1.13L | 0.34L | 2 | 20: +17 · 21: +18 · 22: +11 · 23: -12 · 24: +28 · 25: +59 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4 | sell_put | 22 | 77 | +4,839 | +1,110 | +3,729 | +5,118 / +4,709 | +1.08L / +1.06L / +1.05L | 0.12L | 1 | 20: +8 · 21: +23 · 22: +5 · 23: -2 · 24: +30 · 25: +37 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4 | sell_put_stop | 22 | 82 | +1,945 | +818 | +1,126 | +1,673 / +2,072 | +0.44L / +0.43L / +0.41L | 0.03L | 1 | 20: +5 · 21: +6 · 22: +1 · 23: -0 · 24: +10 · 25: +20 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4 | put_spread | 22 | 73 | +2,087 | +846 | +1,241 | +2,753 / +1,776 | +0.49L / +0.46L / +0.43L | 0.09L | 1 | 20: +3 · 21: +13 · 22: +3 · 23: -3 · 24: +14 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4be | buy_call | 22 | 45 | +5,235 | -1,423 | +6,657 | +6,596 / +4,600 | +1.17L / +1.15L / +1.14L | 0.33L | 2 | 20: +17 · 21: +19 · 22: +11 · 23: -12 · 24: +28 · 25: +59 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4be | sell_put | 22 | 77 | +4,746 | -213 | +4,959 | +4,826 / +4,709 | +1.06L / +1.04L / +1.03L | 0.12L | 1 | 20: +8 · 21: +21 · 22: +5 · 23: -2 · 24: +30 · 25: +37 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4be | sell_put_stop | 22 | 82 | +1,940 | +877 | +1,063 | +1,657 / +2,072 | +0.44L / +0.43L / +0.41L | 0.03L | 1 | 20: +5 · 21: +6 · 22: +1 · 23: -0 · 24: +10 · 25: +20 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | R4be | put_spread | 22 | 73 | +1,999 | -416 | +2,416 | +2,478 / +1,776 | +0.47L / +0.44L / +0.41L | 0.09L | 1 | 20: +3 · 21: +11 · 22: +3 · 23: -3 · 24: +14 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | hold | buy_call | 22 | 45 | +5,775 | -7 | +5,782 | +6,447 / +5,461 | +1.28L / +1.27L / +1.26L | 0.34L | 2 | 20: +17 · 21: +18 · 22: +11 · 23: -12 · 24: +28 · 25: +72 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | hold | sell_put | 22 | 77 | +4,847 | +379 | +4,469 | +5,118 / +4,721 | +1.08L / +1.07L / +1.05L | 0.12L | 1 | 20: +8 · 21: +23 · 22: +5 · 23: -2 · 24: +30 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | hold | sell_put_stop | 22 | 82 | +1,951 | +441 | +1,510 | +1,673 / +2,080 | +0.44L / +0.43L / +0.41L | 0.03L | 1 | 20: +5 · 21: +6 · 22: +1 · 23: -0 · 24: +10 · 25: +20 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr0.5 | hold | put_spread | 22 | 73 | +2,090 | -523 | +2,613 | +2,753 / +1,781 | +0.49L / +0.46L / +0.43L | 0.09L | 1 | 20: +3 · 21: +13 · 22: +3 · 23: -3 · 24: +14 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | R4 | buy_call | 22 | 45 | +5,487 | -162 | +5,650 | +6,059 / +5,221 | +1.22L / +1.21L / +1.19L | 0.37L | 2 | 20: +14 · 21: +18 · 22: +11 · 23: -14 · 24: +26 · 25: +72 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | R4 | sell_put | 22 | 77 | +4,131 | +1,194 | +2,938 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | R4 | sell_put_stop | 22 | 82 | +1,103 | +1 | +1,102 | +975 / +1,163 | +0.26L / +0.24L / +0.23L | 0.05L | 1 | 20: +2 · 21: +4 · 22: +0 · 23: -4 · 24: +5 · 25: +16 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | R4 | put_spread | 22 | 73 | +1,629 | -731 | +2,360 | +2,418 / +1,261 | +0.39L / +0.36L / +0.33L | 0.15L | 1 | 20: +1 · 21: +13 · 22: +3 · 23: -9 · 24: +13 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | R4be | buy_call | 22 | 45 | +5,487 | -560 | +6,048 | +6,059 / +5,221 | +1.22L / +1.21L / +1.19L | 0.37L | 2 | 20: +14 · 21: +18 · 22: +11 · 23: -14 · 24: +26 · 25: +72 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | R4be | sell_put | 22 | 77 | +4,131 | -906 | +5,037 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | R4be | sell_put_stop | 22 | 82 | +1,103 | +110 | +994 | +975 / +1,163 | +0.26L / +0.24L / +0.23L | 0.05L | 1 | 20: +2 · 21: +4 · 22: +0 · 23: -4 · 24: +5 · 25: +16 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | R4be | put_spread | 22 | 73 | +1,629 | -422 | +2,051 | +2,418 / +1,261 | +0.39L / +0.36L / +0.33L | 0.15L | 1 | 20: +1 · 21: +13 · 22: +3 · 23: -9 · 24: +13 · 25: +12 · 26: +4 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | hold | buy_call | 22 | 45 | +5,487 | -90 | +5,577 | +6,059 / +5,221 | +1.22L / +1.21L / +1.19L | 0.37L | 2 | 20: +14 · 21: +18 · 22: +11 · 23: -14 · 24: +26 · 25: +72 · 26: -6 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | hold | sell_put | 22 | 77 | +4,131 | +614 | +3,518 | +4,651 / +3,889 | +0.92L / +0.91L / +0.89L | 0.22L | 1 | 20: +5 · 21: +23 · 22: +5 · 23: -13 · 24: +27 · 25: +38 · 26: +5 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | hold | sell_put_stop | 22 | 82 | +1,103 | -361 | +1,464 | +975 / +1,163 | +0.26L / +0.24L / +0.23L | 0.05L | 1 | 20: +2 · 21: +4 · 22: +0 · 23: -4 · 24: +5 · 25: +16 · 26: +1 |
| NIFTY | 4h | ichimoku_cloud_cross | none | atr1 | hold | put_spread | 22 | 73 | +1,629 | -370 | +1,999 | +2,418 / +1,261 | +0.39L / +0.36L / +0.33L | 0.15L | 1 | 20: +1 · 21: +13 · 22: +3 · 23: -9 · 24: +13 · 25: +12 · 26: +4 |
| NIFTY | 1d | morning_star | near10 | atr0.5 | R4 | buy_call | 4 | 25 | -5,932 | +4,904 | -10,837 | +0 / -5,932 | -0.23L / -0.24L / -0.24L | 0.24L | 2 | 24: -11 · 25: +0 · 26: -12 |
| NIFTY | 1d | morning_star | near10 | atr0.5 | R4 | sell_put | 4 | 75 | +1,677 | +472 | +1,205 | +0 / +1,677 | +0.07L / +0.07L / +0.06L | 0.13L | 1 | 24: -2 · 25: +4 · 26: +5 |
| NIFTY | 1d | morning_star | near10 | atr0.5 | R4 | sell_put_stop | 4 | 75 | -501 | +81 | -582 | +0 / -501 | -0.02L / -0.02L / -0.02L | 0.05L | 1 | 24: -5 · 25: +0 · 26: +2 |
| NIFTY | 1d | morning_star | near10 | atr0.5 | R4 | put_spread | 4 | 50 | +532 | +1,142 | -610 | +0 / +532 | +0.03L / +0.02L / +0.02L | 0.06L | 2 | 24: -0 · 25: +3 · 26: -0 |
| NIFTY | 1d | morning_star | near10 | atr0.5 | R4be | buy_call | 4 | 25 | -5,932 | +2,534 | -8,466 | +0 / -5,932 | -0.23L / -0.24L / -0.24L | 0.24L | 2 | 24: -11 · 25: +0 · 26: -12 |
| NIFTY | 1d | morning_star | near10 | atr0.5 | R4be | sell_put | 4 | 75 | +1,677 | -2,304 | +3,981 | +0 / +1,677 | +0.07L / +0.07L / +0.06L | 0.13L | 1 | 24: -2 · 25: +4 · 26: +5 |
| NIFTY | 1d | morning_star | near10 | atr0.5 | R4be | sell_put_stop | 4 | 75 | -501 | +1,423 | -1,924 | +0 / -501 | -0.02L / -0.02L / -0.02L | 0.05L | 1 | 24: -5 · 25: +0 · 26: +2 |
| NIFTY | 1d | morning_star | near10 | atr0.5 | R4be | put_spread | 4 | 50 | +532 | +1,136 | -604 | +0 / +532 | +0.03L / +0.02L / +0.02L | 0.06L | 2 | 24: -0 · 25: +3 · 26: -0 |
| NIFTY | 1d | morning_star | near10 | atr0.5 | hold | buy_call | 4 | 25 | -5,932 | +1,845 | -7,777 | +0 / -5,932 | -0.23L / -0.24L / -0.24L | 0.24L | 2 | 24: -11 · 25: +0 · 26: -12 |
| NIFTY | 1d | morning_star | near10 | atr0.5 | hold | sell_put | 4 | 75 | +1,677 | +143 | +1,535 | +0 / +1,677 | +0.07L / +0.07L / +0.06L | 0.13L | 1 | 24: -2 · 25: +4 · 26: +5 |
| NIFTY | 1d | morning_star | near10 | atr0.5 | hold | sell_put_stop | 4 | 75 | -501 | +1,914 | -2,415 | +0 / -501 | -0.02L / -0.02L / -0.02L | 0.05L | 1 | 24: -5 · 25: +0 · 26: +2 |
| NIFTY | 1d | morning_star | near10 | atr0.5 | hold | put_spread | 4 | 50 | +532 | -405 | +937 | +0 / +532 | +0.03L / +0.02L / +0.02L | 0.06L | 2 | 24: -0 · 25: +3 · 26: -0 |
| NIFTY | 1d | morning_star | near10 | atr1 | R4 | buy_call | 4 | 25 | -6,230 | -710 | -5,520 | +0 / -6,230 | -0.25L / -0.25L / -0.25L | 0.25L | 2 | 24: -13 · 25: +0 · 26: -12 |
| NIFTY | 1d | morning_star | near10 | atr1 | R4 | sell_put | 4 | 75 | +150 | -4,293 | +4,443 | +0 / +150 | +0.01L / +0.01L / +0.00L | 0.19L | 1 | 24: -9 · 25: +4 · 26: +5 |
| NIFTY | 1d | morning_star | near10 | atr1 | R4 | sell_put_stop | 4 | 75 | -1,164 | -366 | -798 | +0 / -1,164 | -0.04L / -0.05L / -0.05L | 0.06L | 1 | 24: -6 · 25: +0 · 26: +1 |
| NIFTY | 1d | morning_star | near10 | atr1 | R4 | put_spread | 4 | 50 | +113 | -675 | +789 | +0 / +113 | +0.01L / +0.00L / -0.00L | 0.08L | 2 | 24: -2 · 25: +3 · 26: -0 |
| NIFTY | 1d | morning_star | near10 | atr1 | R4be | buy_call | 4 | 25 | -6,230 | +2,094 | -8,324 | +0 / -6,230 | -0.25L / -0.25L / -0.25L | 0.25L | 2 | 24: -13 · 25: +0 · 26: -12 |
| NIFTY | 1d | morning_star | near10 | atr1 | R4be | sell_put | 4 | 75 | +150 | +3,691 | -3,541 | +0 / +150 | +0.01L / +0.01L / +0.00L | 0.19L | 1 | 24: -9 · 25: +4 · 26: +5 |
| NIFTY | 1d | morning_star | near10 | atr1 | R4be | sell_put_stop | 4 | 75 | -1,164 | -1,824 | +660 | +0 / -1,164 | -0.04L / -0.05L / -0.05L | 0.06L | 1 | 24: -6 · 25: +0 · 26: +1 |
| NIFTY | 1d | morning_star | near10 | atr1 | R4be | put_spread | 4 | 50 | +113 | -187 | +301 | +0 / +113 | +0.01L / +0.00L / -0.00L | 0.08L | 2 | 24: -2 · 25: +3 · 26: -0 |
| NIFTY | 1d | morning_star | near10 | atr1 | hold | buy_call | 4 | 25 | -6,230 | -1,938 | -4,292 | +0 / -6,230 | -0.25L / -0.25L / -0.25L | 0.25L | 2 | 24: -13 · 25: +0 · 26: -12 |
| NIFTY | 1d | morning_star | near10 | atr1 | hold | sell_put | 4 | 75 | +150 | -646 | +796 | +0 / +150 | +0.01L / +0.01L / +0.00L | 0.19L | 1 | 24: -9 · 25: +4 · 26: +5 |
| NIFTY | 1d | morning_star | near10 | atr1 | hold | sell_put_stop | 4 | 75 | -1,164 | +729 | -1,893 | +0 / -1,164 | -0.04L / -0.05L / -0.05L | 0.06L | 1 | 24: -6 · 25: +0 · 26: +1 |
| NIFTY | 1d | morning_star | near10 | atr1 | hold | put_spread | 4 | 50 | +113 | +2,031 | -1,918 | +0 / +113 | +0.01L / +0.00L / -0.00L | 0.08L | 2 | 24: -2 · 25: +3 · 26: -0 |
| NIFTY | 1d | morning_star | none | atr0.5 | R4 | buy_call | 4 | 25 | -5,932 | -189 | -5,743 | +0 / -5,932 | -0.23L / -0.24L / -0.24L | 0.24L | 2 | 24: -11 · 25: +0 · 26: -12 |
| NIFTY | 1d | morning_star | none | atr0.5 | R4 | sell_put | 4 | 75 | +1,677 | +1,448 | +230 | +0 / +1,677 | +0.07L / +0.07L / +0.06L | 0.13L | 1 | 24: -2 · 25: +4 · 26: +5 |
| NIFTY | 1d | morning_star | none | atr0.5 | R4 | sell_put_stop | 4 | 75 | -501 | +38 | -539 | +0 / -501 | -0.02L / -0.02L / -0.02L | 0.05L | 1 | 24: -5 · 25: +0 · 26: +2 |
| NIFTY | 1d | morning_star | none | atr0.5 | R4 | put_spread | 4 | 50 | +532 | -2,876 | +3,408 | +0 / +532 | +0.03L / +0.02L / +0.02L | 0.06L | 2 | 24: -0 · 25: +3 · 26: -0 |
| NIFTY | 1d | morning_star | none | atr0.5 | R4be | buy_call | 4 | 25 | -5,932 | -1,849 | -4,083 | +0 / -5,932 | -0.23L / -0.24L / -0.24L | 0.24L | 2 | 24: -11 · 25: +0 · 26: -12 |
| NIFTY | 1d | morning_star | none | atr0.5 | R4be | sell_put | 4 | 75 | +1,677 | -184 | +1,861 | +0 / +1,677 | +0.07L / +0.07L / +0.06L | 0.13L | 1 | 24: -2 · 25: +4 · 26: +5 |
| NIFTY | 1d | morning_star | none | atr0.5 | R4be | sell_put_stop | 4 | 75 | -501 | +915 | -1,417 | +0 / -501 | -0.02L / -0.02L / -0.02L | 0.05L | 1 | 24: -5 · 25: +0 · 26: +2 |
| NIFTY | 1d | morning_star | none | atr0.5 | R4be | put_spread | 4 | 50 | +532 | -2,133 | +2,665 | +0 / +532 | +0.03L / +0.02L / +0.02L | 0.06L | 2 | 24: -0 · 25: +3 · 26: -0 |
| NIFTY | 1d | morning_star | none | atr0.5 | hold | buy_call | 4 | 25 | -5,932 | -3,517 | -2,415 | +0 / -5,932 | -0.23L / -0.24L / -0.24L | 0.24L | 2 | 24: -11 · 25: +0 · 26: -12 |
| NIFTY | 1d | morning_star | none | atr0.5 | hold | sell_put | 4 | 75 | +1,677 | -446 | +2,123 | +0 / +1,677 | +0.07L / +0.07L / +0.06L | 0.13L | 1 | 24: -2 · 25: +4 · 26: +5 |
| NIFTY | 1d | morning_star | none | atr0.5 | hold | sell_put_stop | 4 | 75 | -501 | -162 | -339 | +0 / -501 | -0.02L / -0.02L / -0.02L | 0.05L | 1 | 24: -5 · 25: +0 · 26: +2 |
| NIFTY | 1d | morning_star | none | atr0.5 | hold | put_spread | 4 | 50 | +532 | -1,434 | +1,966 | +0 / +532 | +0.03L / +0.02L / +0.02L | 0.06L | 2 | 24: -0 · 25: +3 · 26: -0 |
| NIFTY | 1d | morning_star | none | atr1 | R4 | buy_call | 4 | 25 | -6,230 | -2,085 | -4,145 | +0 / -6,230 | -0.25L / -0.25L / -0.25L | 0.25L | 2 | 24: -13 · 25: +0 · 26: -12 |
| NIFTY | 1d | morning_star | none | atr1 | R4 | sell_put | 4 | 75 | +150 | +4,738 | -4,588 | +0 / +150 | +0.01L / +0.01L / +0.00L | 0.19L | 1 | 24: -9 · 25: +4 · 26: +5 |
| NIFTY | 1d | morning_star | none | atr1 | R4 | sell_put_stop | 4 | 75 | -1,164 | +1,389 | -2,553 | +0 / -1,164 | -0.04L / -0.05L / -0.05L | 0.06L | 1 | 24: -6 · 25: +0 · 26: +1 |
| NIFTY | 1d | morning_star | none | atr1 | R4 | put_spread | 4 | 50 | +113 | +1,926 | -1,813 | +0 / +113 | +0.01L / +0.00L / -0.00L | 0.08L | 2 | 24: -2 · 25: +3 · 26: -0 |
| NIFTY | 1d | morning_star | none | atr1 | R4be | buy_call | 4 | 25 | -6,230 | +2,662 | -8,892 | +0 / -6,230 | -0.25L / -0.25L / -0.25L | 0.25L | 2 | 24: -13 · 25: +0 · 26: -12 |
| NIFTY | 1d | morning_star | none | atr1 | R4be | sell_put | 4 | 75 | +150 | -1,600 | +1,750 | +0 / +150 | +0.01L / +0.01L / +0.00L | 0.19L | 1 | 24: -9 · 25: +4 · 26: +5 |
| NIFTY | 1d | morning_star | none | atr1 | R4be | sell_put_stop | 4 | 75 | -1,164 | +1,147 | -2,311 | +0 / -1,164 | -0.04L / -0.05L / -0.05L | 0.06L | 1 | 24: -6 · 25: +0 · 26: +1 |
| NIFTY | 1d | morning_star | none | atr1 | R4be | put_spread | 4 | 50 | +113 | -370 | +484 | +0 / +113 | +0.01L / +0.00L / -0.00L | 0.08L | 2 | 24: -2 · 25: +3 · 26: -0 |
| NIFTY | 1d | morning_star | none | atr1 | hold | buy_call | 4 | 25 | -6,230 | -628 | -5,602 | +0 / -6,230 | -0.25L / -0.25L / -0.25L | 0.25L | 2 | 24: -13 · 25: +0 · 26: -12 |
| NIFTY | 1d | morning_star | none | atr1 | hold | sell_put | 4 | 75 | +150 | -5,577 | +5,727 | +0 / +150 | +0.01L / +0.01L / +0.00L | 0.19L | 1 | 24: -9 · 25: +4 · 26: +5 |
| NIFTY | 1d | morning_star | none | atr1 | hold | sell_put_stop | 4 | 75 | -1,164 | +181 | -1,345 | +0 / -1,164 | -0.04L / -0.05L / -0.05L | 0.06L | 1 | 24: -6 · 25: +0 · 26: +1 |
| NIFTY | 1d | morning_star | none | atr1 | hold | put_spread | 4 | 50 | +113 | -472 | +586 | +0 / +113 | +0.01L / +0.00L / -0.00L | 0.08L | 2 | 24: -2 · 25: +3 · 26: -0 |
| NIFTY | 1d | bullish_harami | near10 | atr0.5 | R4 | buy_call | 1 | 0 | -5,601 | -5,817 | +216 | -5,601 / +0 | -0.06L / -0.06L / -0.06L | 0.06L | 1 | 20: -6 |
| NIFTY | 1d | bullish_harami | near10 | atr0.5 | R4 | sell_put | 1 | 100 | +4,811 | +2,975 | +1,836 | +4,811 / +0 | +0.05L / +0.05L / +0.05L | 0.00L | 0 | 20: +5 |
| NIFTY | 1d | bullish_harami | near10 | atr0.5 | R4 | sell_put_stop | 1 | 100 | +2,073 | +335 | +1,738 | +2,073 / +0 | +0.02L / +0.02L / +0.02L | 0.00L | 0 | 20: +2 |
| NIFTY | 1d | bullish_harami | near10 | atr0.5 | R4 | put_spread | 1 | 100 | +1,974 | -4,908 | +6,882 | +1,974 / +0 | +0.02L / +0.02L / +0.02L | 0.01L | 0 | 20: +2 |
| NIFTY | 1d | bullish_harami | near10 | atr0.5 | R4be | buy_call | 1 | 0 | -5,601 | -6,704 | +1,104 | -5,601 / +0 | -0.06L / -0.06L / -0.06L | 0.06L | 1 | 20: -6 |
| NIFTY | 1d | bullish_harami | near10 | atr0.5 | R4be | sell_put | 1 | 100 | +4,811 | -6,372 | +11,183 | +4,811 / +0 | +0.05L / +0.05L / +0.05L | 0.00L | 0 | 20: +5 |
| NIFTY | 1d | bullish_harami | near10 | atr0.5 | R4be | sell_put_stop | 1 | 100 | +2,073 | -1,045 | +3,118 | +2,073 / +0 | +0.02L / +0.02L / +0.02L | 0.00L | 0 | 20: +2 |
| NIFTY | 1d | bullish_harami | near10 | atr0.5 | R4be | put_spread | 1 | 100 | +1,974 | -2,479 | +4,453 | +1,974 / +0 | +0.02L / +0.02L / +0.02L | 0.01L | 0 | 20: +2 |
| NIFTY | 1d | bullish_harami | near10 | atr0.5 | hold | buy_call | 1 | 0 | -5,601 | -6,118 | +517 | -5,601 / +0 | -0.06L / -0.06L / -0.06L | 0.06L | 1 | 20: -6 |
| NIFTY | 1d | bullish_harami | near10 | atr0.5 | hold | sell_put | 1 | 100 | +4,811 | -2,561 | +7,372 | +4,811 / +0 | +0.05L / +0.05L / +0.05L | 0.00L | 0 | 20: +5 |
| NIFTY | 1d | bullish_harami | near10 | atr0.5 | hold | sell_put_stop | 1 | 100 | +2,073 | +1,702 | +371 | +2,073 / +0 | +0.02L / +0.02L / +0.02L | 0.00L | 0 | 20: +2 |
| NIFTY | 1d | bullish_harami | near10 | atr0.5 | hold | put_spread | 1 | 100 | +1,974 | +1,899 | +75 | +1,974 / +0 | +0.02L / +0.02L / +0.02L | 0.01L | 0 | 20: +2 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | R4 | buy_call | 1 | 0 | -5,601 | -5,449 | -151 | -5,601 / +0 | -0.06L / -0.06L / -0.06L | 0.06L | 1 | 20: -6 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | R4 | sell_put | 1 | 100 | +4,811 | -4,461 | +9,272 | +4,811 / +0 | +0.05L / +0.05L / +0.05L | 0.00L | 0 | 20: +5 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | R4 | sell_put_stop | 1 | 100 | +1,294 | +997 | +297 | +1,294 / +0 | +0.01L / +0.01L / +0.01L | 0.00L | 0 | 20: +1 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | R4 | put_spread | 1 | 100 | +1,974 | -1,065 | +3,039 | +1,974 / +0 | +0.02L / +0.02L / +0.02L | 0.01L | 0 | 20: +2 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | R4be | buy_call | 1 | 0 | -5,601 | -6,279 | +678 | -5,601 / +0 | -0.06L / -0.06L / -0.06L | 0.06L | 1 | 20: -6 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | R4be | sell_put | 1 | 100 | +4,811 | +9,264 | -4,454 | +4,811 / +0 | +0.05L / +0.05L / +0.05L | 0.00L | 0 | 20: +5 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | R4be | sell_put_stop | 1 | 100 | +1,294 | +525 | +769 | +1,294 / +0 | +0.01L / +0.01L / +0.01L | 0.00L | 0 | 20: +1 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | R4be | put_spread | 1 | 100 | +1,974 | +2,598 | -624 | +1,974 / +0 | +0.02L / +0.02L / +0.02L | 0.01L | 0 | 20: +2 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | hold | buy_call | 1 | 0 | -5,601 | -278 | -5,322 | -5,601 / +0 | -0.06L / -0.06L / -0.06L | 0.06L | 1 | 20: -6 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | hold | sell_put | 1 | 100 | +4,811 | +1,022 | +3,788 | +4,811 / +0 | +0.05L / +0.05L / +0.05L | 0.00L | 0 | 20: +5 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | hold | sell_put_stop | 1 | 100 | +1,294 | +5,673 | -4,380 | +1,294 / +0 | +0.01L / +0.01L / +0.01L | 0.00L | 0 | 20: +1 |
| NIFTY | 1d | bullish_harami | near10 | atr1 | hold | put_spread | 1 | 100 | +1,974 | -2,203 | +4,177 | +1,974 / +0 | +0.02L / +0.02L / +0.02L | 0.01L | 0 | 20: +2 |
| NIFTY | 1d | bullish_harami | none | atr0.5 | R4 | buy_call | 1 | 0 | -5,601 | -8,598 | +2,998 | -5,601 / +0 | -0.06L / -0.06L / -0.06L | 0.06L | 1 | 20: -6 |
| NIFTY | 1d | bullish_harami | none | atr0.5 | R4 | sell_put | 1 | 100 | +4,811 | +3,174 | +1,637 | +4,811 / +0 | +0.05L / +0.05L / +0.05L | 0.00L | 0 | 20: +5 |
| NIFTY | 1d | bullish_harami | none | atr0.5 | R4 | sell_put_stop | 1 | 100 | +2,073 | +711 | +1,362 | +2,073 / +0 | +0.02L / +0.02L / +0.02L | 0.00L | 0 | 20: +2 |
| NIFTY | 1d | bullish_harami | none | atr0.5 | R4 | put_spread | 1 | 100 | +1,974 | +2,101 | -127 | +1,974 / +0 | +0.02L / +0.02L / +0.02L | 0.01L | 0 | 20: +2 |
| NIFTY | 1d | bullish_harami | none | atr0.5 | R4be | buy_call | 1 | 0 | -5,601 | -311 | -5,290 | -5,601 / +0 | -0.06L / -0.06L / -0.06L | 0.06L | 1 | 20: -6 |
| NIFTY | 1d | bullish_harami | none | atr0.5 | R4be | sell_put | 1 | 100 | +4,811 | -2,645 | +7,456 | +4,811 / +0 | +0.05L / +0.05L / +0.05L | 0.00L | 0 | 20: +5 |
| NIFTY | 1d | bullish_harami | none | atr0.5 | R4be | sell_put_stop | 1 | 100 | +2,073 | -1,323 | +3,396 | +2,073 / +0 | +0.02L / +0.02L / +0.02L | 0.00L | 0 | 20: +2 |
| NIFTY | 1d | bullish_harami | none | atr0.5 | R4be | put_spread | 1 | 100 | +1,974 | +2,700 | -726 | +1,974 / +0 | +0.02L / +0.02L / +0.02L | 0.01L | 0 | 20: +2 |
| NIFTY | 1d | bullish_harami | none | atr0.5 | hold | buy_call | 1 | 0 | -5,601 | +911 | -6,511 | -5,601 / +0 | -0.06L / -0.06L / -0.06L | 0.06L | 1 | 20: -6 |
| NIFTY | 1d | bullish_harami | none | atr0.5 | hold | sell_put | 1 | 100 | +4,811 | -1,581 | +6,392 | +4,811 / +0 | +0.05L / +0.05L / +0.05L | 0.00L | 0 | 20: +5 |
| NIFTY | 1d | bullish_harami | none | atr0.5 | hold | sell_put_stop | 1 | 100 | +2,073 | +499 | +1,574 | +2,073 / +0 | +0.02L / +0.02L / +0.02L | 0.00L | 0 | 20: +2 |
| NIFTY | 1d | bullish_harami | none | atr0.5 | hold | put_spread | 1 | 100 | +1,974 | +4,692 | -2,718 | +1,974 / +0 | +0.02L / +0.02L / +0.02L | 0.01L | 0 | 20: +2 |
| NIFTY | 1d | bullish_harami | none | atr1 | R4 | buy_call | 1 | 0 | -5,601 | -3,199 | -2,402 | -5,601 / +0 | -0.06L / -0.06L / -0.06L | 0.06L | 1 | 20: -6 |
| NIFTY | 1d | bullish_harami | none | atr1 | R4 | sell_put | 1 | 100 | +4,811 | +3,861 | +950 | +4,811 / +0 | +0.05L / +0.05L / +0.05L | 0.00L | 0 | 20: +5 |
| NIFTY | 1d | bullish_harami | none | atr1 | R4 | sell_put_stop | 1 | 100 | +1,294 | +182 | +1,112 | +1,294 / +0 | +0.01L / +0.01L / +0.01L | 0.00L | 0 | 20: +1 |
| NIFTY | 1d | bullish_harami | none | atr1 | R4 | put_spread | 1 | 100 | +1,974 | +1,235 | +739 | +1,974 / +0 | +0.02L / +0.02L / +0.02L | 0.01L | 0 | 20: +2 |
| NIFTY | 1d | bullish_harami | none | atr1 | R4be | buy_call | 1 | 0 | -5,601 | -8,930 | +3,329 | -5,601 / +0 | -0.06L / -0.06L / -0.06L | 0.06L | 1 | 20: -6 |
| NIFTY | 1d | bullish_harami | none | atr1 | R4be | sell_put | 1 | 100 | +4,811 | -2,600 | +7,411 | +4,811 / +0 | +0.05L / +0.05L / +0.05L | 0.00L | 0 | 20: +5 |
| NIFTY | 1d | bullish_harami | none | atr1 | R4be | sell_put_stop | 1 | 100 | +1,294 | +571 | +723 | +1,294 / +0 | +0.01L / +0.01L / +0.01L | 0.00L | 0 | 20: +1 |
| NIFTY | 1d | bullish_harami | none | atr1 | R4be | put_spread | 1 | 100 | +1,974 | -1,683 | +3,657 | +1,974 / +0 | +0.02L / +0.02L / +0.02L | 0.01L | 0 | 20: +2 |
| NIFTY | 1d | bullish_harami | none | atr1 | hold | buy_call | 1 | 0 | -5,601 | -6,298 | +698 | -5,601 / +0 | -0.06L / -0.06L / -0.06L | 0.06L | 1 | 20: -6 |
| NIFTY | 1d | bullish_harami | none | atr1 | hold | sell_put | 1 | 100 | +4,811 | -6,081 | +10,892 | +4,811 / +0 | +0.05L / +0.05L / +0.05L | 0.00L | 0 | 20: +5 |
| NIFTY | 1d | bullish_harami | none | atr1 | hold | sell_put_stop | 1 | 100 | +1,294 | +138 | +1,156 | +1,294 / +0 | +0.01L / +0.01L / +0.01L | 0.00L | 0 | 20: +1 |
| NIFTY | 1d | bullish_harami | none | atr1 | hold | put_spread | 1 | 100 | +1,974 | -2,616 | +4,590 | +1,974 / +0 | +0.02L / +0.02L / +0.02L | 0.01L | 0 | 20: +2 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr0.5 | R4 | buy_call | 10 | 50 | +648 | +2,437 | -1,789 | -3,188 / +4,484 | +0.07L / +0.06L / +0.06L | 0.22L | 2 | 20: +4 · 21: -14 · 22: -6 · 23: +12 · 24: +10 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr0.5 | R4 | sell_put | 10 | 70 | +908 | +2,178 | -1,270 | +1,123 / +694 | +0.10L / +0.09L / +0.08L | 0.23L | 2 | 20: +5 · 21: -9 · 22: +9 · 23: +10 · 24: -7 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr0.5 | R4 | sell_put_stop | 10 | 80 | -2 | +21 | -23 | -108 / +103 | +0.01L / -0.00L / -0.01L | 0.05L | 2 | 20: +1 · 21: -3 · 22: +2 · 23: +3 · 24: -2 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr0.5 | R4 | put_spread | 10 | 70 | +900 | -479 | +1,380 | +157 / +1,644 | +0.10L / +0.09L / +0.08L | 0.11L | 1 | 20: +4 · 21: -9 · 22: +6 · 23: +7 · 24: +1 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr0.5 | R4be | buy_call | 10 | 50 | +648 | -1,273 | +1,922 | -3,188 / +4,484 | +0.07L / +0.06L / +0.06L | 0.22L | 2 | 20: +4 · 21: -14 · 22: -6 · 23: +12 · 24: +10 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr0.5 | R4be | sell_put | 10 | 70 | +908 | +573 | +335 | +1,123 / +694 | +0.10L / +0.09L / +0.08L | 0.23L | 2 | 20: +5 · 21: -9 · 22: +9 · 23: +10 · 24: -7 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr0.5 | R4be | sell_put_stop | 10 | 80 | -2 | +202 | -204 | -108 / +103 | +0.01L / -0.00L / -0.01L | 0.05L | 2 | 20: +1 · 21: -3 · 22: +2 · 23: +3 · 24: -2 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr0.5 | R4be | put_spread | 10 | 70 | +900 | +497 | +403 | +157 / +1,644 | +0.10L / +0.09L / +0.08L | 0.11L | 1 | 20: +4 · 21: -9 · 22: +6 · 23: +7 · 24: +1 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr0.5 | hold | buy_call | 10 | 50 | +648 | -811 | +1,459 | -3,188 / +4,484 | +0.07L / +0.06L / +0.06L | 0.22L | 2 | 20: +4 · 21: -14 · 22: -6 · 23: +12 · 24: +10 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr0.5 | hold | sell_put | 10 | 70 | +908 | +1,254 | -346 | +1,123 / +694 | +0.10L / +0.09L / +0.08L | 0.23L | 2 | 20: +5 · 21: -9 · 22: +9 · 23: +10 · 24: -7 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr0.5 | hold | sell_put_stop | 10 | 80 | -2 | +1,042 | -1,044 | -108 / +103 | +0.01L / -0.00L / -0.01L | 0.05L | 2 | 20: +1 · 21: -3 · 22: +2 · 23: +3 · 24: -2 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr0.5 | hold | put_spread | 10 | 70 | +900 | -503 | +1,403 | +157 / +1,644 | +0.10L / +0.09L / +0.08L | 0.11L | 1 | 20: +4 · 21: -9 · 22: +6 · 23: +7 · 24: +1 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | R4 | buy_call | 10 | 50 | +877 | -2,812 | +3,689 | -2,597 / +4,351 | +0.09L / +0.09L / +0.08L | 0.19L | 2 | 20: +4 · 21: -11 · 22: -6 · 23: +12 · 24: +10 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | R4 | sell_put | 10 | 80 | +1,849 | +1,820 | +29 | +4,441 / -742 | +0.19L / +0.18L / +0.18L | 0.28L | 1 | 20: +5 · 21: +8 · 22: +9 · 23: +10 · 24: -14 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | R4 | sell_put_stop | 10 | 100 | +779 | -102 | +881 | +1,044 / +514 | +0.08L / +0.08L / +0.07L | 0.03L | 0 | 20: +0 · 21: +4 · 22: +1 · 23: +1 · 24: +1 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | R4 | put_spread | 10 | 80 | +1,475 | -1,608 | +3,083 | +1,601 / +1,350 | +0.16L / +0.15L / +0.13L | 0.10L | 2 | 20: +4 · 21: -1 · 22: +6 · 23: +7 · 24: -1 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | R4be | buy_call | 10 | 50 | +877 | -3,223 | +4,100 | -2,597 / +4,351 | +0.09L / +0.09L / +0.08L | 0.19L | 2 | 20: +4 · 21: -11 · 22: -6 · 23: +12 · 24: +10 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put | 10 | 80 | +1,849 | -1,307 | +3,157 | +4,441 / -742 | +0.19L / +0.18L / +0.18L | 0.28L | 1 | 20: +5 · 21: +8 · 22: +9 · 23: +10 · 24: -14 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put_stop | 10 | 100 | +779 | +166 | +613 | +1,044 / +514 | +0.08L / +0.08L / +0.07L | 0.03L | 0 | 20: +0 · 21: +4 · 22: +1 · 23: +1 · 24: +1 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | R4be | put_spread | 10 | 80 | +1,475 | -478 | +1,953 | +1,601 / +1,350 | +0.16L / +0.15L / +0.13L | 0.10L | 2 | 20: +4 · 21: -1 · 22: +6 · 23: +7 · 24: -1 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | hold | buy_call | 10 | 50 | +877 | -2,134 | +3,011 | -2,597 / +4,351 | +0.09L / +0.09L / +0.08L | 0.19L | 2 | 20: +4 · 21: -11 · 22: -6 · 23: +12 · 24: +10 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put | 10 | 80 | +1,849 | +2,141 | -291 | +4,441 / -742 | +0.19L / +0.18L / +0.18L | 0.28L | 1 | 20: +5 · 21: +8 · 22: +9 · 23: +10 · 24: -14 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put_stop | 10 | 100 | +779 | +569 | +210 | +1,044 / +514 | +0.08L / +0.08L / +0.07L | 0.03L | 0 | 20: +0 · 21: +4 · 22: +1 · 23: +1 · 24: +1 |
| NIFTY | 1d | ichimoku_cloud_cross | near10 | atr1 | hold | put_spread | 10 | 80 | +1,475 | +118 | +1,358 | +1,601 / +1,350 | +0.16L / +0.15L / +0.13L | 0.10L | 2 | 20: +4 · 21: -1 · 22: +6 · 23: +7 · 24: -1 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr0.5 | R4 | buy_call | 10 | 50 | +648 | -766 | +1,414 | -3,188 / +4,484 | +0.07L / +0.06L / +0.06L | 0.22L | 2 | 20: +4 · 21: -14 · 22: -6 · 23: +12 · 24: +10 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr0.5 | R4 | sell_put | 10 | 70 | +908 | +2,260 | -1,352 | +1,123 / +694 | +0.10L / +0.09L / +0.08L | 0.23L | 2 | 20: +5 · 21: -9 · 22: +9 · 23: +10 · 24: -7 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr0.5 | R4 | sell_put_stop | 10 | 80 | -2 | -1,217 | +1,215 | -108 / +103 | +0.01L / -0.00L / -0.01L | 0.05L | 2 | 20: +1 · 21: -3 · 22: +2 · 23: +3 · 24: -2 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr0.5 | R4 | put_spread | 10 | 70 | +900 | +276 | +625 | +157 / +1,644 | +0.10L / +0.09L / +0.08L | 0.11L | 1 | 20: +4 · 21: -9 · 22: +6 · 23: +7 · 24: +1 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr0.5 | R4be | buy_call | 10 | 50 | +648 | -14 | +662 | -3,188 / +4,484 | +0.07L / +0.06L / +0.06L | 0.22L | 2 | 20: +4 · 21: -14 · 22: -6 · 23: +12 · 24: +10 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr0.5 | R4be | sell_put | 10 | 70 | +908 | +1,361 | -453 | +1,123 / +694 | +0.10L / +0.09L / +0.08L | 0.23L | 2 | 20: +5 · 21: -9 · 22: +9 · 23: +10 · 24: -7 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr0.5 | R4be | sell_put_stop | 10 | 80 | -2 | -143 | +141 | -108 / +103 | +0.01L / -0.00L / -0.01L | 0.05L | 2 | 20: +1 · 21: -3 · 22: +2 · 23: +3 · 24: -2 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr0.5 | R4be | put_spread | 10 | 70 | +900 | -600 | +1,501 | +157 / +1,644 | +0.10L / +0.09L / +0.08L | 0.11L | 1 | 20: +4 · 21: -9 · 22: +6 · 23: +7 · 24: +1 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr0.5 | hold | buy_call | 10 | 50 | +648 | -2,932 | +3,580 | -3,188 / +4,484 | +0.07L / +0.06L / +0.06L | 0.22L | 2 | 20: +4 · 21: -14 · 22: -6 · 23: +12 · 24: +10 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr0.5 | hold | sell_put | 10 | 70 | +908 | -903 | +1,811 | +1,123 / +694 | +0.10L / +0.09L / +0.08L | 0.23L | 2 | 20: +5 · 21: -9 · 22: +9 · 23: +10 · 24: -7 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr0.5 | hold | sell_put_stop | 10 | 80 | -2 | -17 | +15 | -108 / +103 | +0.01L / -0.00L / -0.01L | 0.05L | 2 | 20: +1 · 21: -3 · 22: +2 · 23: +3 · 24: -2 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr0.5 | hold | put_spread | 10 | 70 | +900 | +45 | +855 | +157 / +1,644 | +0.10L / +0.09L / +0.08L | 0.11L | 1 | 20: +4 · 21: -9 · 22: +6 · 23: +7 · 24: +1 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr1 | R4 | buy_call | 10 | 50 | +877 | -1,959 | +2,836 | -2,597 / +4,351 | +0.09L / +0.09L / +0.08L | 0.19L | 2 | 20: +4 · 21: -11 · 22: -6 · 23: +12 · 24: +10 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr1 | R4 | sell_put | 10 | 80 | +1,849 | +1,787 | +62 | +4,441 / -742 | +0.19L / +0.18L / +0.18L | 0.28L | 1 | 20: +5 · 21: +8 · 22: +9 · 23: +10 · 24: -14 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr1 | R4 | sell_put_stop | 10 | 100 | +779 | -89 | +868 | +1,044 / +514 | +0.08L / +0.08L / +0.07L | 0.03L | 0 | 20: +0 · 21: +4 · 22: +1 · 23: +1 · 24: +1 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr1 | R4 | put_spread | 10 | 80 | +1,475 | -2,632 | +4,107 | +1,601 / +1,350 | +0.16L / +0.15L / +0.13L | 0.10L | 2 | 20: +4 · 21: -1 · 22: +6 · 23: +7 · 24: -1 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr1 | R4be | buy_call | 10 | 50 | +877 | -1,511 | +2,388 | -2,597 / +4,351 | +0.09L / +0.09L / +0.08L | 0.19L | 2 | 20: +4 · 21: -11 · 22: -6 · 23: +12 · 24: +10 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr1 | R4be | sell_put | 10 | 80 | +1,849 | -687 | +2,536 | +4,441 / -742 | +0.19L / +0.18L / +0.18L | 0.28L | 1 | 20: +5 · 21: +8 · 22: +9 · 23: +10 · 24: -14 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr1 | R4be | sell_put_stop | 10 | 100 | +779 | -375 | +1,154 | +1,044 / +514 | +0.08L / +0.08L / +0.07L | 0.03L | 0 | 20: +0 · 21: +4 · 22: +1 · 23: +1 · 24: +1 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr1 | R4be | put_spread | 10 | 80 | +1,475 | -891 | +2,366 | +1,601 / +1,350 | +0.16L / +0.15L / +0.13L | 0.10L | 2 | 20: +4 · 21: -1 · 22: +6 · 23: +7 · 24: -1 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr1 | hold | buy_call | 10 | 50 | +877 | -2,602 | +3,478 | -2,597 / +4,351 | +0.09L / +0.09L / +0.08L | 0.19L | 2 | 20: +4 · 21: -11 · 22: -6 · 23: +12 · 24: +10 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr1 | hold | sell_put | 10 | 80 | +1,849 | +1,760 | +89 | +4,441 / -742 | +0.19L / +0.18L / +0.18L | 0.28L | 1 | 20: +5 · 21: +8 · 22: +9 · 23: +10 · 24: -14 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr1 | hold | sell_put_stop | 10 | 100 | +779 | -556 | +1,336 | +1,044 / +514 | +0.08L / +0.08L / +0.07L | 0.03L | 0 | 20: +0 · 21: +4 · 22: +1 · 23: +1 · 24: +1 |
| NIFTY | 1d | ichimoku_cloud_cross | none | atr1 | hold | put_spread | 10 | 80 | +1,475 | -664 | +2,140 | +1,601 / +1,350 | +0.16L / +0.15L / +0.13L | 0.10L | 2 | 20: +4 · 21: -1 · 22: +6 · 23: +7 · 24: -1 |
| SENSEX | 1h | morning_star | near10 | atr0.5 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr0.5 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr0.5 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr0.5 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr0.5 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr0.5 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr0.5 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr0.5 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr0.5 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr0.5 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr0.5 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr0.5 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | near10 | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr0.5 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr0.5 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr0.5 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr0.5 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr0.5 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr0.5 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr0.5 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr0.5 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr0.5 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr0.5 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr0.5 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr0.5 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr1 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr1 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr1 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr1 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | morning_star | none | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr0.5 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr0.5 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr0.5 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr0.5 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr0.5 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr0.5 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr0.5 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr0.5 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr0.5 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr0.5 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr0.5 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr0.5 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | near10 | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr0.5 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr0.5 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr0.5 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr0.5 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr0.5 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr0.5 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr0.5 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr0.5 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr0.5 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr0.5 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr0.5 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr0.5 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr1 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr1 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr1 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr1 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | bullish_harami | none | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | buy_call | 10 | 10 | -3,785 | -154 | -3,630 | +0 / -3,785 | -0.38L / -0.38L / -0.38L | 0.45L | 3 | 24: -6 · 25: -30 · 26: -2 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | sell_put | 10 | 20 | -3,082 | -423 | -2,659 | +0 / -3,082 | -0.31L / -0.31L / -0.31L | 0.38L | 3 | 24: -7 · 25: -24 · 26: -0 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | sell_put_stop | 9 | 33 | -1,556 | -391 | -1,165 | +0 / -1,556 | -0.14L / -0.14L / -0.14L | 0.19L | 3 | 24: -4 · 25: -10 · 26: -0 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | put_spread | 10 | 10 | -1,910 | -1,898 | -12 | +0 / -1,910 | -0.19L / -0.19L / -0.20L | 0.21L | 3 | 24: -3 · 25: -16 · 26: -1 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | buy_call | 10 | 10 | -3,785 | -2,489 | -1,295 | +0 / -3,785 | -0.38L / -0.38L / -0.38L | 0.45L | 3 | 24: -6 · 25: -30 · 26: -2 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | sell_put | 10 | 20 | -3,082 | -2,935 | -147 | +0 / -3,082 | -0.31L / -0.31L / -0.31L | 0.38L | 3 | 24: -7 · 25: -24 · 26: -0 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | sell_put_stop | 9 | 33 | -1,556 | +792 | -2,348 | +0 / -1,556 | -0.14L / -0.14L / -0.14L | 0.19L | 3 | 24: -4 · 25: -10 · 26: -0 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | put_spread | 10 | 10 | -1,910 | +411 | -2,321 | +0 / -1,910 | -0.19L / -0.19L / -0.20L | 0.21L | 3 | 24: -3 · 25: -16 · 26: -1 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr0.5 | hold | buy_call | 10 | 10 | -3,785 | -602 | -3,182 | +0 / -3,785 | -0.38L / -0.38L / -0.38L | 0.45L | 3 | 24: -6 · 25: -30 · 26: -2 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr0.5 | hold | sell_put | 10 | 20 | -3,082 | +1,968 | -5,050 | +0 / -3,082 | -0.31L / -0.31L / -0.31L | 0.38L | 3 | 24: -7 · 25: -24 · 26: -0 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr0.5 | hold | sell_put_stop | 9 | 33 | -1,556 | -663 | -893 | +0 / -1,556 | -0.14L / -0.14L / -0.14L | 0.19L | 3 | 24: -4 · 25: -10 · 26: -0 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr0.5 | hold | put_spread | 10 | 10 | -1,910 | -702 | -1,208 | +0 / -1,910 | -0.19L / -0.19L / -0.20L | 0.21L | 3 | 24: -3 · 25: -16 · 26: -1 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | R4 | buy_call | 10 | 10 | -3,643 | -2,108 | -1,535 | +0 / -3,643 | -0.36L / -0.36L / -0.37L | 0.44L | 3 | 24: -5 · 25: -25 · 26: -7 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | R4 | sell_put | 10 | 20 | -2,738 | -908 | -1,830 | +0 / -2,738 | -0.27L / -0.27L / -0.28L | 0.34L | 3 | 24: -6 · 25: -17 · 26: -5 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | R4 | sell_put_stop | 10 | 30 | -1,479 | -6 | -1,473 | +0 / -1,479 | -0.15L / -0.15L / -0.15L | 0.19L | 3 | 24: -3 · 25: -9 · 26: -3 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | R4 | put_spread | 10 | 20 | -1,640 | -269 | -1,371 | +0 / -1,640 | -0.16L / -0.16L / -0.17L | 0.18L | 3 | 24: -2 · 25: -11 · 26: -4 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | R4be | buy_call | 10 | 10 | -3,336 | -605 | -2,731 | +0 / -3,336 | -0.33L / -0.33L / -0.34L | 0.41L | 3 | 24: -5 · 25: -25 · 26: -4 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put | 10 | 30 | -2,473 | -2,941 | +468 | +0 / -2,473 | -0.25L / -0.25L / -0.25L | 0.31L | 3 | 24: -6 · 25: -17 · 26: -2 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put_stop | 10 | 40 | -1,394 | +835 | -2,228 | +0 / -1,394 | -0.14L / -0.14L / -0.14L | 0.19L | 3 | 24: -3 · 25: -9 · 26: -2 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | R4be | put_spread | 10 | 20 | -1,437 | -2,206 | +769 | +0 / -1,437 | -0.14L / -0.14L / -0.15L | 0.16L | 3 | 24: -2 · 25: -11 · 26: -1 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | hold | buy_call | 10 | 10 | -3,643 | -1,474 | -2,170 | +0 / -3,643 | -0.36L / -0.36L / -0.37L | 0.44L | 3 | 24: -5 · 25: -25 · 26: -7 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put | 10 | 20 | -2,738 | -2,738 | +0 | +0 / -2,738 | -0.27L / -0.27L / -0.28L | 0.34L | 3 | 24: -6 · 25: -17 · 26: -5 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put_stop | 10 | 30 | -1,479 | +129 | -1,608 | +0 / -1,479 | -0.15L / -0.15L / -0.15L | 0.19L | 3 | 24: -3 · 25: -9 · 26: -3 |
| SENSEX | 1h | ichimoku_cloud_cross | near10 | atr1 | hold | put_spread | 10 | 20 | -1,640 | -1,569 | -71 | +0 / -1,640 | -0.16L / -0.16L / -0.17L | 0.18L | 3 | 24: -2 · 25: -11 · 26: -4 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr0.5 | R4 | buy_call | 11 | 18 | -1,898 | +2,370 | -4,268 | +0 / -1,898 | -0.21L / -0.21L / -0.21L | 0.45L | 3 | 24: -6 · 25: -13 · 26: -2 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr0.5 | R4 | sell_put | 11 | 27 | -2,409 | +1,122 | -3,531 | +0 / -2,409 | -0.26L / -0.27L / -0.27L | 0.33L | 3 | 24: -7 · 25: -19 · 26: -0 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr0.5 | R4 | sell_put_stop | 10 | 40 | -1,294 | -76 | -1,218 | +0 / -1,294 | -0.13L / -0.13L / -0.13L | 0.18L | 3 | 24: -4 · 25: -9 · 26: -0 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr0.5 | R4 | put_spread | 11 | 18 | -1,452 | -797 | -655 | +0 / -1,452 | -0.16L / -0.16L / -0.16L | 0.19L | 3 | 24: -3 · 25: -13 · 26: -1 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr0.5 | R4be | buy_call | 11 | 18 | -1,898 | -67 | -1,831 | +0 / -1,898 | -0.21L / -0.21L / -0.21L | 0.45L | 3 | 24: -6 · 25: -13 · 26: -2 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr0.5 | R4be | sell_put | 11 | 27 | -2,409 | -1,042 | -1,367 | +0 / -2,409 | -0.26L / -0.27L / -0.27L | 0.33L | 3 | 24: -7 · 25: -19 · 26: -0 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr0.5 | R4be | sell_put_stop | 10 | 40 | -1,294 | +534 | -1,829 | +0 / -1,294 | -0.13L / -0.13L / -0.13L | 0.18L | 3 | 24: -4 · 25: -9 · 26: -0 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr0.5 | R4be | put_spread | 11 | 18 | -1,452 | -982 | -471 | +0 / -1,452 | -0.16L / -0.16L / -0.16L | 0.19L | 3 | 24: -3 · 25: -13 · 26: -1 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr0.5 | hold | buy_call | 11 | 18 | -1,898 | -1,637 | -260 | +0 / -1,898 | -0.21L / -0.21L / -0.21L | 0.45L | 3 | 24: -6 · 25: -13 · 26: -2 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr0.5 | hold | sell_put | 11 | 27 | -2,409 | +553 | -2,963 | +0 / -2,409 | -0.26L / -0.27L / -0.27L | 0.33L | 3 | 24: -7 · 25: -19 · 26: -0 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr0.5 | hold | sell_put_stop | 10 | 40 | -1,294 | -391 | -903 | +0 / -1,294 | -0.13L / -0.13L / -0.13L | 0.18L | 3 | 24: -4 · 25: -9 · 26: -0 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr0.5 | hold | put_spread | 11 | 18 | -1,452 | +641 | -2,093 | +0 / -1,452 | -0.16L / -0.16L / -0.16L | 0.19L | 3 | 24: -3 · 25: -13 · 26: -1 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr1 | R4 | buy_call | 11 | 18 | -1,769 | -3,011 | +1,241 | +0 / -1,769 | -0.19L / -0.19L / -0.20L | 0.44L | 3 | 24: -5 · 25: -8 · 26: -7 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr1 | R4 | sell_put | 11 | 27 | -2,096 | +404 | -2,500 | +0 / -2,096 | -0.23L / -0.23L / -0.23L | 0.29L | 3 | 24: -6 · 25: -12 · 26: -5 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr1 | R4 | sell_put_stop | 11 | 36 | -1,270 | +1,369 | -2,639 | +0 / -1,270 | -0.14L / -0.14L / -0.14L | 0.19L | 3 | 24: -3 · 25: -8 · 26: -3 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr1 | R4 | put_spread | 11 | 27 | -1,207 | -1,539 | +332 | +0 / -1,207 | -0.13L / -0.13L / -0.14L | 0.17L | 3 | 24: -2 · 25: -8 · 26: -4 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr1 | R4be | buy_call | 11 | 18 | -1,490 | -1,990 | +501 | +0 / -1,490 | -0.16L / -0.16L / -0.17L | 0.41L | 3 | 24: -5 · 25: -8 · 26: -4 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr1 | R4be | sell_put | 11 | 36 | -1,855 | -1,870 | +15 | +0 / -1,855 | -0.20L / -0.20L / -0.21L | 0.27L | 3 | 24: -6 · 25: -12 · 26: -2 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr1 | R4be | sell_put_stop | 11 | 45 | -1,192 | +304 | -1,496 | +0 / -1,192 | -0.13L / -0.13L / -0.13L | 0.18L | 3 | 24: -3 · 25: -8 · 26: -2 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr1 | R4be | put_spread | 11 | 27 | -1,022 | -520 | -502 | +0 / -1,022 | -0.11L / -0.11L / -0.12L | 0.15L | 3 | 24: -2 · 25: -8 · 26: -1 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr1 | hold | buy_call | 11 | 18 | -1,769 | -3,754 | +1,985 | +0 / -1,769 | -0.19L / -0.19L / -0.20L | 0.44L | 3 | 24: -5 · 25: -8 · 26: -7 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr1 | hold | sell_put | 11 | 27 | -2,096 | +595 | -2,691 | +0 / -2,096 | -0.23L / -0.23L / -0.23L | 0.29L | 3 | 24: -6 · 25: -12 · 26: -5 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr1 | hold | sell_put_stop | 11 | 36 | -1,270 | -119 | -1,151 | +0 / -1,270 | -0.14L / -0.14L / -0.14L | 0.19L | 3 | 24: -3 · 25: -8 · 26: -3 |
| SENSEX | 1h | ichimoku_cloud_cross | none | atr1 | hold | put_spread | 11 | 27 | -1,207 | -684 | -522 | +0 / -1,207 | -0.13L / -0.13L / -0.14L | 0.17L | 3 | 24: -2 · 25: -8 · 26: -4 |
| SENSEX | 4h | morning_star | near10 | atr0.5 | R4 | buy_call | 3 | 33 | +633 | -7,495 | +8,128 | +0 / +633 | +0.02L / +0.02L / +0.02L | 0.21L | 0 | 25: +2 |
| SENSEX | 4h | morning_star | near10 | atr0.5 | R4 | sell_put | 3 | 67 | +3,632 | +1,620 | +2,011 | +0 / +3,632 | +0.11L / +0.11L / +0.11L | 0.06L | 0 | 25: +11 |
| SENSEX | 4h | morning_star | near10 | atr0.5 | R4 | sell_put_stop | 3 | 67 | +768 | -103 | +871 | +0 / +768 | +0.02L / +0.02L / +0.02L | 0.05L | 0 | 25: +2 |
| SENSEX | 4h | morning_star | near10 | atr0.5 | R4 | put_spread | 3 | 67 | +2,290 | -2,010 | +4,300 | +0 / +2,290 | +0.07L / +0.07L / +0.07L | 0.01L | 0 | 25: +7 |
| SENSEX | 4h | morning_star | near10 | atr0.5 | R4be | buy_call | 3 | 33 | +633 | -706 | +1,339 | +0 / +633 | +0.02L / +0.02L / +0.02L | 0.21L | 0 | 25: +2 |
| SENSEX | 4h | morning_star | near10 | atr0.5 | R4be | sell_put | 3 | 67 | +3,632 | +4,228 | -597 | +0 / +3,632 | +0.11L / +0.11L / +0.11L | 0.06L | 0 | 25: +11 |
| SENSEX | 4h | morning_star | near10 | atr0.5 | R4be | sell_put_stop | 3 | 67 | +768 | -1,177 | +1,946 | +0 / +768 | +0.02L / +0.02L / +0.02L | 0.05L | 0 | 25: +2 |
| SENSEX | 4h | morning_star | near10 | atr0.5 | R4be | put_spread | 3 | 67 | +2,290 | +263 | +2,027 | +0 / +2,290 | +0.07L / +0.07L / +0.07L | 0.01L | 0 | 25: +7 |
| SENSEX | 4h | morning_star | near10 | atr0.5 | hold | buy_call | 3 | 33 | +633 | +3,139 | -2,506 | +0 / +633 | +0.02L / +0.02L / +0.02L | 0.21L | 0 | 25: +2 |
| SENSEX | 4h | morning_star | near10 | atr0.5 | hold | sell_put | 3 | 67 | +3,632 | +2,894 | +738 | +0 / +3,632 | +0.11L / +0.11L / +0.11L | 0.06L | 0 | 25: +11 |
| SENSEX | 4h | morning_star | near10 | atr0.5 | hold | sell_put_stop | 3 | 67 | +768 | -60 | +829 | +0 / +768 | +0.02L / +0.02L / +0.02L | 0.05L | 0 | 25: +2 |
| SENSEX | 4h | morning_star | near10 | atr0.5 | hold | put_spread | 3 | 67 | +2,290 | -807 | +3,096 | +0 / +2,290 | +0.07L / +0.07L / +0.07L | 0.01L | 0 | 25: +7 |
| SENSEX | 4h | morning_star | near10 | atr1 | R4 | buy_call | 3 | 67 | +3,061 | +16,743 | -13,683 | +0 / +3,061 | +0.09L / +0.09L / +0.09L | 0.25L | 0 | 25: +9 |
| SENSEX | 4h | morning_star | near10 | atr1 | R4 | sell_put | 3 | 100 | +11,870 | +4,933 | +6,936 | +0 / +11,870 | +0.36L / +0.36L / +0.36L | 0.02L | 0 | 25: +36 |
| SENSEX | 4h | morning_star | near10 | atr1 | R4 | sell_put_stop | 3 | 100 | +5,711 | -23 | +5,734 | +0 / +5,711 | +0.17L / +0.17L / +0.17L | 0.01L | 0 | 25: +17 |
| SENSEX | 4h | morning_star | near10 | atr1 | R4 | put_spread | 3 | 100 | +4,515 | +786 | +3,729 | +0 / +4,515 | +0.14L / +0.14L / +0.13L | 0.01L | 0 | 25: +14 |
| SENSEX | 4h | morning_star | near10 | atr1 | R4be | buy_call | 3 | 67 | +3,061 | -776 | +3,837 | +0 / +3,061 | +0.09L / +0.09L / +0.09L | 0.25L | 0 | 25: +9 |
| SENSEX | 4h | morning_star | near10 | atr1 | R4be | sell_put | 3 | 100 | +11,870 | +7,631 | +4,239 | +0 / +11,870 | +0.36L / +0.36L / +0.36L | 0.02L | 0 | 25: +36 |
| SENSEX | 4h | morning_star | near10 | atr1 | R4be | sell_put_stop | 3 | 100 | +5,711 | +493 | +5,218 | +0 / +5,711 | +0.17L / +0.17L / +0.17L | 0.01L | 0 | 25: +17 |
| SENSEX | 4h | morning_star | near10 | atr1 | R4be | put_spread | 3 | 100 | +4,515 | -1,677 | +6,192 | +0 / +4,515 | +0.14L / +0.14L / +0.13L | 0.01L | 0 | 25: +14 |
| SENSEX | 4h | morning_star | near10 | atr1 | hold | buy_call | 3 | 67 | +3,061 | +3,406 | -345 | +0 / +3,061 | +0.09L / +0.09L / +0.09L | 0.25L | 0 | 25: +9 |
| SENSEX | 4h | morning_star | near10 | atr1 | hold | sell_put | 3 | 100 | +11,870 | -7,736 | +19,605 | +0 / +11,870 | +0.36L / +0.36L / +0.36L | 0.02L | 0 | 25: +36 |
| SENSEX | 4h | morning_star | near10 | atr1 | hold | sell_put_stop | 3 | 100 | +5,711 | -1,217 | +6,929 | +0 / +5,711 | +0.17L / +0.17L / +0.17L | 0.01L | 0 | 25: +17 |
| SENSEX | 4h | morning_star | near10 | atr1 | hold | put_spread | 3 | 100 | +4,515 | -3,857 | +8,372 | +0 / +4,515 | +0.14L / +0.14L / +0.13L | 0.01L | 0 | 25: +14 |
| SENSEX | 4h | morning_star | none | atr0.5 | R4 | buy_call | 4 | 50 | +2,522 | -4,475 | +6,997 | +0 / +2,522 | +0.10L / +0.10L / +0.10L | 0.14L | 0 | 25: +10 |
| SENSEX | 4h | morning_star | none | atr0.5 | R4 | sell_put | 4 | 75 | +5,046 | +296 | +4,751 | +0 / +5,046 | +0.20L / +0.20L / +0.20L | 0.06L | 0 | 25: +20 |
| SENSEX | 4h | morning_star | none | atr0.5 | R4 | sell_put_stop | 4 | 75 | +1,788 | +73 | +1,715 | +0 / +1,788 | +0.07L / +0.07L / +0.07L | 0.05L | 0 | 25: +7 |
| SENSEX | 4h | morning_star | none | atr0.5 | R4 | put_spread | 4 | 75 | +2,792 | -1,905 | +4,697 | +0 / +2,792 | +0.11L / +0.11L / +0.11L | 0.01L | 0 | 25: +11 |
| SENSEX | 4h | morning_star | none | atr0.5 | R4be | buy_call | 4 | 50 | +2,522 | +480 | +2,042 | +0 / +2,522 | +0.10L / +0.10L / +0.10L | 0.14L | 0 | 25: +10 |
| SENSEX | 4h | morning_star | none | atr0.5 | R4be | sell_put | 4 | 75 | +5,046 | -1,165 | +6,211 | +0 / +5,046 | +0.20L / +0.20L / +0.20L | 0.06L | 0 | 25: +20 |
| SENSEX | 4h | morning_star | none | atr0.5 | R4be | sell_put_stop | 4 | 75 | +1,788 | +1,138 | +650 | +0 / +1,788 | +0.07L / +0.07L / +0.07L | 0.05L | 0 | 25: +7 |
| SENSEX | 4h | morning_star | none | atr0.5 | R4be | put_spread | 4 | 75 | +2,792 | -1,314 | +4,106 | +0 / +2,792 | +0.11L / +0.11L / +0.11L | 0.01L | 0 | 25: +11 |
| SENSEX | 4h | morning_star | none | atr0.5 | hold | buy_call | 4 | 50 | +2,522 | -2,519 | +5,041 | +0 / +2,522 | +0.10L / +0.10L / +0.10L | 0.14L | 0 | 25: +10 |
| SENSEX | 4h | morning_star | none | atr0.5 | hold | sell_put | 4 | 75 | +5,046 | +1,104 | +3,942 | +0 / +5,046 | +0.20L / +0.20L / +0.20L | 0.06L | 0 | 25: +20 |
| SENSEX | 4h | morning_star | none | atr0.5 | hold | sell_put_stop | 4 | 75 | +1,788 | +30 | +1,758 | +0 / +1,788 | +0.07L / +0.07L / +0.07L | 0.05L | 0 | 25: +7 |
| SENSEX | 4h | morning_star | none | atr0.5 | hold | put_spread | 4 | 75 | +2,792 | +283 | +2,510 | +0 / +2,792 | +0.11L / +0.11L / +0.11L | 0.01L | 0 | 25: +11 |
| SENSEX | 4h | morning_star | none | atr1 | R4 | buy_call | 4 | 75 | +4,343 | +4,769 | -426 | +0 / +4,343 | +0.17L / +0.17L / +0.17L | 0.17L | 0 | 25: +17 |
| SENSEX | 4h | morning_star | none | atr1 | R4 | sell_put | 4 | 100 | +11,225 | -2,973 | +14,198 | +0 / +11,225 | +0.45L / +0.45L / +0.45L | 0.02L | 0 | 25: +45 |
| SENSEX | 4h | morning_star | none | atr1 | R4 | sell_put_stop | 4 | 100 | +5,140 | -1,537 | +6,677 | +0 / +5,140 | +0.21L / +0.21L / +0.20L | 0.01L | 0 | 25: +21 |
| SENSEX | 4h | morning_star | none | atr1 | R4 | put_spread | 4 | 100 | +4,461 | -393 | +4,854 | +0 / +4,461 | +0.18L / +0.18L / +0.18L | 0.01L | 0 | 25: +18 |
| SENSEX | 4h | morning_star | none | atr1 | R4be | buy_call | 4 | 75 | +4,343 | -2,624 | +6,967 | +0 / +4,343 | +0.17L / +0.17L / +0.17L | 0.17L | 0 | 25: +17 |
| SENSEX | 4h | morning_star | none | atr1 | R4be | sell_put | 4 | 100 | +11,225 | -806 | +12,031 | +0 / +11,225 | +0.45L / +0.45L / +0.45L | 0.02L | 0 | 25: +45 |
| SENSEX | 4h | morning_star | none | atr1 | R4be | sell_put_stop | 4 | 100 | +5,140 | -95 | +5,235 | +0 / +5,140 | +0.21L / +0.21L / +0.20L | 0.01L | 0 | 25: +21 |
| SENSEX | 4h | morning_star | none | atr1 | R4be | put_spread | 4 | 100 | +4,461 | -1,562 | +6,023 | +0 / +4,461 | +0.18L / +0.18L / +0.18L | 0.01L | 0 | 25: +18 |
| SENSEX | 4h | morning_star | none | atr1 | hold | buy_call | 4 | 75 | +4,343 | -7,270 | +11,613 | +0 / +4,343 | +0.17L / +0.17L / +0.17L | 0.17L | 0 | 25: +17 |
| SENSEX | 4h | morning_star | none | atr1 | hold | sell_put | 4 | 100 | +11,225 | -502 | +11,727 | +0 / +11,225 | +0.45L / +0.45L / +0.45L | 0.02L | 0 | 25: +45 |
| SENSEX | 4h | morning_star | none | atr1 | hold | sell_put_stop | 4 | 100 | +5,140 | +110 | +5,029 | +0 / +5,140 | +0.21L / +0.21L / +0.20L | 0.01L | 0 | 25: +21 |
| SENSEX | 4h | morning_star | none | atr1 | hold | put_spread | 4 | 100 | +4,461 | -430 | +4,891 | +0 / +4,461 | +0.18L / +0.18L / +0.18L | 0.01L | 0 | 25: +18 |
| SENSEX | 4h | bullish_harami | near10 | atr0.5 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr0.5 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr0.5 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr0.5 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr0.5 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr0.5 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr0.5 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr0.5 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr0.5 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr0.5 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr0.5 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr0.5 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | near10 | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr0.5 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr0.5 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr0.5 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr0.5 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr0.5 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr0.5 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr0.5 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr0.5 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr0.5 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr0.5 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr0.5 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr0.5 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr1 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr1 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr1 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr1 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | bullish_harami | none | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | buy_call | 7 | 43 | +1,028 | -1,027 | +2,055 | +0 / +1,028 | +0.07L / +0.07L / +0.07L | 0.18L | 1 | 25: +10 · 26: -3 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | sell_put | 7 | 86 | +3,765 | -1,955 | +5,721 | +0 / +3,765 | +0.26L / +0.26L / +0.26L | 0.09L | 0 | 25: +25 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | sell_put_stop | 7 | 86 | +1,727 | -1,026 | +2,752 | +0 / +1,727 | +0.12L / +0.12L / +0.12L | 0.02L | 0 | 25: +12 · 26: +0 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4 | put_spread | 7 | 71 | +1,370 | -2,497 | +3,867 | +0 / +1,370 | +0.10L / +0.10L / +0.09L | 0.06L | 0 | 25: +9 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | buy_call | 7 | 43 | +1,028 | -2,348 | +3,377 | +0 / +1,028 | +0.07L / +0.07L / +0.07L | 0.18L | 1 | 25: +10 · 26: -3 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | sell_put | 7 | 86 | +3,765 | +1,027 | +2,739 | +0 / +3,765 | +0.26L / +0.26L / +0.26L | 0.09L | 0 | 25: +25 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | sell_put_stop | 7 | 86 | +1,727 | +878 | +849 | +0 / +1,727 | +0.12L / +0.12L / +0.12L | 0.02L | 0 | 25: +12 · 26: +0 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr0.5 | R4be | put_spread | 7 | 71 | +1,370 | +778 | +592 | +0 / +1,370 | +0.10L / +0.10L / +0.09L | 0.06L | 0 | 25: +9 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr0.5 | hold | buy_call | 7 | 43 | +1,028 | -5,494 | +6,522 | +0 / +1,028 | +0.07L / +0.07L / +0.07L | 0.18L | 1 | 25: +10 · 26: -3 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr0.5 | hold | sell_put | 7 | 86 | +3,765 | +2,204 | +1,562 | +0 / +3,765 | +0.26L / +0.26L / +0.26L | 0.09L | 0 | 25: +25 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr0.5 | hold | sell_put_stop | 7 | 86 | +1,727 | -1,407 | +3,133 | +0 / +1,727 | +0.12L / +0.12L / +0.12L | 0.02L | 0 | 25: +12 · 26: +0 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr0.5 | hold | put_spread | 7 | 71 | +1,370 | -1,243 | +2,612 | +0 / +1,370 | +0.10L / +0.10L / +0.09L | 0.06L | 0 | 25: +9 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | R4 | buy_call | 7 | 43 | +944 | -6,121 | +7,065 | +0 / +944 | +0.07L / +0.07L / +0.06L | 0.19L | 1 | 25: +10 · 26: -3 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | R4 | sell_put | 7 | 86 | +3,785 | -6,307 | +10,092 | +0 / +3,785 | +0.27L / +0.26L / +0.26L | 0.09L | 0 | 25: +25 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | R4 | sell_put_stop | 7 | 100 | +1,500 | -617 | +2,117 | +0 / +1,500 | +0.11L / +0.10L / +0.10L | 0.01L | 0 | 25: +10 · 26: +0 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | R4 | put_spread | 7 | 71 | +999 | +46 | +953 | +0 / +999 | +0.07L / +0.07L / +0.07L | 0.09L | 0 | 25: +6 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | buy_call | 7 | 43 | +944 | -1,864 | +2,808 | +0 / +944 | +0.07L / +0.07L / +0.06L | 0.19L | 1 | 25: +10 · 26: -3 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put | 7 | 86 | +3,785 | -2,965 | +6,750 | +0 / +3,785 | +0.27L / +0.26L / +0.26L | 0.09L | 0 | 25: +25 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put_stop | 7 | 100 | +1,500 | +20 | +1,479 | +0 / +1,500 | +0.11L / +0.10L / +0.10L | 0.01L | 0 | 25: +10 · 26: +0 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | R4be | put_spread | 7 | 71 | +999 | +1 | +998 | +0 / +999 | +0.07L / +0.07L / +0.07L | 0.09L | 0 | 25: +6 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | buy_call | 7 | 43 | +944 | +1,529 | -585 | +0 / +944 | +0.07L / +0.07L / +0.06L | 0.19L | 1 | 25: +10 · 26: -3 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put | 7 | 86 | +3,785 | -2,456 | +6,241 | +0 / +3,785 | +0.27L / +0.26L / +0.26L | 0.09L | 0 | 25: +25 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put_stop | 7 | 100 | +1,500 | +1,337 | +162 | +0 / +1,500 | +0.11L / +0.10L / +0.10L | 0.01L | 0 | 25: +10 · 26: +0 |
| SENSEX | 4h | ichimoku_cloud_cross | near10 | atr1 | hold | put_spread | 7 | 71 | +999 | -3,180 | +4,179 | +0 / +999 | +0.07L / +0.07L / +0.07L | 0.09L | 0 | 25: +6 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr0.5 | R4 | buy_call | 7 | 43 | +1,028 | -3,064 | +4,093 | +0 / +1,028 | +0.07L / +0.07L / +0.07L | 0.18L | 1 | 25: +10 · 26: -3 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr0.5 | R4 | sell_put | 7 | 86 | +3,765 | -1,988 | +5,754 | +0 / +3,765 | +0.26L / +0.26L / +0.26L | 0.09L | 0 | 25: +25 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr0.5 | R4 | sell_put_stop | 7 | 86 | +1,727 | -477 | +2,204 | +0 / +1,727 | +0.12L / +0.12L / +0.12L | 0.02L | 0 | 25: +12 · 26: +0 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr0.5 | R4 | put_spread | 7 | 71 | +1,370 | -1,327 | +2,697 | +0 / +1,370 | +0.10L / +0.10L / +0.09L | 0.06L | 0 | 25: +9 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr0.5 | R4be | buy_call | 7 | 43 | +1,028 | -2,716 | +3,744 | +0 / +1,028 | +0.07L / +0.07L / +0.07L | 0.18L | 1 | 25: +10 · 26: -3 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr0.5 | R4be | sell_put | 7 | 86 | +3,765 | -2,225 | +5,990 | +0 / +3,765 | +0.26L / +0.26L / +0.26L | 0.09L | 0 | 25: +25 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr0.5 | R4be | sell_put_stop | 7 | 86 | +1,727 | -1,523 | +3,249 | +0 / +1,727 | +0.12L / +0.12L / +0.12L | 0.02L | 0 | 25: +12 · 26: +0 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr0.5 | R4be | put_spread | 7 | 71 | +1,370 | -632 | +2,002 | +0 / +1,370 | +0.10L / +0.10L / +0.09L | 0.06L | 0 | 25: +9 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr0.5 | hold | buy_call | 7 | 43 | +1,028 | -1,941 | +2,969 | +0 / +1,028 | +0.07L / +0.07L / +0.07L | 0.18L | 1 | 25: +10 · 26: -3 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr0.5 | hold | sell_put | 7 | 86 | +3,765 | -121 | +3,886 | +0 / +3,765 | +0.26L / +0.26L / +0.26L | 0.09L | 0 | 25: +25 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr0.5 | hold | sell_put_stop | 7 | 86 | +1,727 | +2,155 | -428 | +0 / +1,727 | +0.12L / +0.12L / +0.12L | 0.02L | 0 | 25: +12 · 26: +0 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr0.5 | hold | put_spread | 7 | 71 | +1,370 | -1,039 | +2,409 | +0 / +1,370 | +0.10L / +0.10L / +0.09L | 0.06L | 0 | 25: +9 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr1 | R4 | buy_call | 7 | 43 | +944 | -5,917 | +6,861 | +0 / +944 | +0.07L / +0.07L / +0.06L | 0.19L | 1 | 25: +10 · 26: -3 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr1 | R4 | sell_put | 7 | 86 | +3,785 | +1,574 | +2,212 | +0 / +3,785 | +0.27L / +0.26L / +0.26L | 0.09L | 0 | 25: +25 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr1 | R4 | sell_put_stop | 7 | 100 | +1,500 | +1,094 | +406 | +0 / +1,500 | +0.11L / +0.10L / +0.10L | 0.01L | 0 | 25: +10 · 26: +0 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr1 | R4 | put_spread | 7 | 71 | +999 | +598 | +401 | +0 / +999 | +0.07L / +0.07L / +0.07L | 0.09L | 0 | 25: +6 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr1 | R4be | buy_call | 7 | 43 | +944 | -2,258 | +3,202 | +0 / +944 | +0.07L / +0.07L / +0.06L | 0.19L | 1 | 25: +10 · 26: -3 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr1 | R4be | sell_put | 7 | 86 | +3,785 | -2,718 | +6,503 | +0 / +3,785 | +0.27L / +0.26L / +0.26L | 0.09L | 0 | 25: +25 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr1 | R4be | sell_put_stop | 7 | 100 | +1,500 | -1,361 | +2,860 | +0 / +1,500 | +0.11L / +0.10L / +0.10L | 0.01L | 0 | 25: +10 · 26: +0 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr1 | R4be | put_spread | 7 | 71 | +999 | -1,300 | +2,299 | +0 / +999 | +0.07L / +0.07L / +0.07L | 0.09L | 0 | 25: +6 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr1 | hold | buy_call | 7 | 43 | +944 | -4,440 | +5,383 | +0 / +944 | +0.07L / +0.07L / +0.06L | 0.19L | 1 | 25: +10 · 26: -3 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr1 | hold | sell_put | 7 | 86 | +3,785 | -2,255 | +6,040 | +0 / +3,785 | +0.27L / +0.26L / +0.26L | 0.09L | 0 | 25: +25 · 26: +1 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr1 | hold | sell_put_stop | 7 | 100 | +1,500 | -1,174 | +2,674 | +0 / +1,500 | +0.11L / +0.10L / +0.10L | 0.01L | 0 | 25: +10 · 26: +0 |
| SENSEX | 4h | ichimoku_cloud_cross | none | atr1 | hold | put_spread | 7 | 71 | +999 | -1,460 | +2,459 | +0 / +999 | +0.07L / +0.07L / +0.07L | 0.09L | 0 | 25: +6 · 26: +1 |
| SENSEX | 1d | morning_star | near10 | atr0.5 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr0.5 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr0.5 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr0.5 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr0.5 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr0.5 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr0.5 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr0.5 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr0.5 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr0.5 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr0.5 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr0.5 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | near10 | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | morning_star | none | atr0.5 | R4 | buy_call | 2 | 0 | -8,826 | +799 | -9,624 | +0 / -8,826 | -0.18L / -0.18L / -0.18L | 0.20L | 2 | 25: -8 · 26: -10 |
| SENSEX | 1d | morning_star | none | atr0.5 | R4 | sell_put | 2 | 100 | +7,249 | -8,295 | +15,544 | +0 / +7,249 | +0.15L / +0.14L / +0.14L | 0.02L | 0 | 25: +7 · 26: +7 |
| SENSEX | 1d | morning_star | none | atr0.5 | R4 | sell_put_stop | 2 | 100 | +2,486 | -2,397 | +4,883 | +0 / +2,486 | +0.05L / +0.05L / +0.05L | 0.01L | 0 | 25: +1 · 26: +4 |
| SENSEX | 1d | morning_star | none | atr0.5 | R4 | put_spread | 2 | 100 | +1,945 | -456 | +2,402 | +0 / +1,945 | +0.04L / +0.04L / +0.04L | 0.01L | 0 | 25: +4 · 26: +0 |
| SENSEX | 1d | morning_star | none | atr0.5 | R4be | buy_call | 2 | 0 | -8,826 | -3,538 | -5,288 | +0 / -8,826 | -0.18L / -0.18L / -0.18L | 0.20L | 2 | 25: -8 · 26: -10 |
| SENSEX | 1d | morning_star | none | atr0.5 | R4be | sell_put | 2 | 100 | +7,249 | +283 | +6,966 | +0 / +7,249 | +0.15L / +0.14L / +0.14L | 0.02L | 0 | 25: +7 · 26: +7 |
| SENSEX | 1d | morning_star | none | atr0.5 | R4be | sell_put_stop | 2 | 100 | +2,486 | +1,217 | +1,269 | +0 / +2,486 | +0.05L / +0.05L / +0.05L | 0.01L | 0 | 25: +1 · 26: +4 |
| SENSEX | 1d | morning_star | none | atr0.5 | R4be | put_spread | 2 | 100 | +1,945 | -2,349 | +4,294 | +0 / +1,945 | +0.04L / +0.04L / +0.04L | 0.01L | 0 | 25: +4 · 26: +0 |
| SENSEX | 1d | morning_star | none | atr0.5 | hold | buy_call | 2 | 0 | -8,826 | +2,832 | -11,658 | +0 / -8,826 | -0.18L / -0.18L / -0.18L | 0.20L | 2 | 25: -8 · 26: -10 |
| SENSEX | 1d | morning_star | none | atr0.5 | hold | sell_put | 2 | 100 | +7,249 | -13,891 | +21,140 | +0 / +7,249 | +0.15L / +0.14L / +0.14L | 0.02L | 0 | 25: +7 · 26: +7 |
| SENSEX | 1d | morning_star | none | atr0.5 | hold | sell_put_stop | 2 | 100 | +2,486 | +617 | +1,869 | +0 / +2,486 | +0.05L / +0.05L / +0.05L | 0.01L | 0 | 25: +1 · 26: +4 |
| SENSEX | 1d | morning_star | none | atr0.5 | hold | put_spread | 2 | 100 | +1,945 | +2,266 | -320 | +0 / +1,945 | +0.04L / +0.04L / +0.04L | 0.01L | 0 | 25: +4 · 26: +0 |
| SENSEX | 1d | morning_star | none | atr1 | R4 | buy_call | 2 | 0 | -8,826 | -3,179 | -5,647 | +0 / -8,826 | -0.18L / -0.18L / -0.18L | 0.20L | 2 | 25: -8 · 26: -10 |
| SENSEX | 1d | morning_star | none | atr1 | R4 | sell_put | 2 | 100 | +7,249 | +1,351 | +5,897 | +0 / +7,249 | +0.15L / +0.14L / +0.14L | 0.02L | 0 | 25: +7 · 26: +7 |
| SENSEX | 1d | morning_star | none | atr1 | R4 | sell_put_stop | 2 | 100 | +1,567 | -6,652 | +8,219 | +0 / +1,567 | +0.03L / +0.03L / +0.03L | 0.00L | 0 | 25: +1 · 26: +3 |
| SENSEX | 1d | morning_star | none | atr1 | R4 | put_spread | 2 | 100 | +1,945 | +3,089 | -1,144 | +0 / +1,945 | +0.04L / +0.04L / +0.04L | 0.01L | 0 | 25: +4 · 26: +0 |
| SENSEX | 1d | morning_star | none | atr1 | R4be | buy_call | 2 | 0 | -8,826 | -4,432 | -4,394 | +0 / -8,826 | -0.18L / -0.18L / -0.18L | 0.20L | 2 | 25: -8 · 26: -10 |
| SENSEX | 1d | morning_star | none | atr1 | R4be | sell_put | 2 | 100 | +7,249 | -3,663 | +10,912 | +0 / +7,249 | +0.15L / +0.14L / +0.14L | 0.02L | 0 | 25: +7 · 26: +7 |
| SENSEX | 1d | morning_star | none | atr1 | R4be | sell_put_stop | 2 | 100 | +1,567 | +2,345 | -778 | +0 / +1,567 | +0.03L / +0.03L / +0.03L | 0.00L | 0 | 25: +1 · 26: +3 |
| SENSEX | 1d | morning_star | none | atr1 | R4be | put_spread | 2 | 100 | +1,945 | -5,600 | +7,545 | +0 / +1,945 | +0.04L / +0.04L / +0.04L | 0.01L | 0 | 25: +4 · 26: +0 |
| SENSEX | 1d | morning_star | none | atr1 | hold | buy_call | 2 | 0 | -8,826 | -5,301 | -3,525 | +0 / -8,826 | -0.18L / -0.18L / -0.18L | 0.20L | 2 | 25: -8 · 26: -10 |
| SENSEX | 1d | morning_star | none | atr1 | hold | sell_put | 2 | 100 | +7,249 | +5,334 | +1,915 | +0 / +7,249 | +0.15L / +0.14L / +0.14L | 0.02L | 0 | 25: +7 · 26: +7 |
| SENSEX | 1d | morning_star | none | atr1 | hold | sell_put_stop | 2 | 100 | +1,567 | +989 | +578 | +0 / +1,567 | +0.03L / +0.03L / +0.03L | 0.00L | 0 | 25: +1 · 26: +3 |
| SENSEX | 1d | morning_star | none | atr1 | hold | put_spread | 2 | 100 | +1,945 | -1,820 | +3,765 | +0 / +1,945 | +0.04L / +0.04L / +0.04L | 0.01L | 0 | 25: +4 · 26: +0 |
| SENSEX | 1d | bullish_harami | near10 | atr0.5 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr0.5 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr0.5 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr0.5 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr0.5 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr0.5 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr0.5 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr0.5 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr0.5 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr0.5 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr0.5 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr0.5 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | near10 | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr0.5 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr0.5 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr0.5 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr0.5 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr0.5 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr0.5 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr0.5 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr0.5 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr0.5 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr0.5 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr0.5 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr0.5 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr1 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr1 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr1 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr1 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | bullish_harami | none | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr0.5 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr0.5 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr0.5 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr0.5 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr0.5 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr0.5 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr0.5 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr0.5 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr0.5 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr0.5 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr0.5 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr0.5 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | near10 | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr0.5 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr0.5 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr0.5 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr0.5 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr0.5 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr0.5 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr0.5 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr0.5 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr0.5 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr0.5 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr0.5 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr0.5 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr1 | R4 | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr1 | R4 | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr1 | R4 | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr1 | R4 | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr1 | R4be | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr1 | R4be | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr1 | R4be | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr1 | R4be | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr1 | hold | buy_call | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr1 | hold | sell_put | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr1 | hold | sell_put_stop | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
| SENSEX | 1d | ichimoku_cloud_cross | none | atr1 | hold | put_spread | 0 | 0 | +0 | +0 | +0 | +0 / +0 | +0.00L / +0.00L / +0.00L | 0.00L | 0 |  |
