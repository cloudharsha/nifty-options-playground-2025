# NIFTY futures/options hybrid: overnight

## Rules

- Range 2020-01-01 through 2026-12-31; weekday sessions from five-minute spot data. Both endpoints of a holding must be in range; covered-call boundary cycles are omitted.
- Fixed quantity 65 shares × 1 lots = 65 per leg in every year; no position compounding; capital Rs 250,000.
- FUTURE is synthetic: long CE and short PE at the same ATM strike/expiry; short reverses both signs. Each option uses its own prices.
- ATM rounds the exact five-minute spot open to nearest 50 (ties up); otherwise use latest fully closed same-day five-minute bar. Before the first close, carry the observed 09:15 open.
- Option fills: exact one-minute open, otherwise latest earlier same-day close, flagged stale; never use later bars or prior-day quotes. Every leg is required at both endpoints.
- Slippage 0.5 points against every option fill; sell floor 0.05. Gross is after slippage, before fees; pre-slippage gross and slippage also appear in CSV.
- Per order: Rs 20 brokerage; exchange 0.0003503, SEBI 0.000001, buy stamp 0.00003 of turnover; 18% GST on brokerage + exchange + SEBI.
- Sell STT by actual fill date: 0.0005 through 2023-03-31, 0.000625 through 2024-09-30, 0.001 through 2026-03-31, then 0.0015.
- Net = gross minus fees; net points = net rupees / fixed quantity. Capital is a reporting base; margin is not simulated.
- CAGR annualizes (capital + total non-compounded net) / capital over the inclusive requested date range; floor -100% after capital exhaustion.
- Max DD uses realized complete-trade equity ordered by exit, including initial zero; no intratrade MTM. PF and win rate use net after all costs.
- Year attribution is by complete-trade exit year (including all roll segments). CSV legs/segments are JSON, with per-leg quotes, fills, timestamps, signs, fees and stale flags.
- If any required entry/exit/roll quote is unavailable, reject the entire simulated holding as SKIPPED with zero P/L and a reason; any partial quote diagnostics are not executed fills.
- Every D with next trading session D+1: enter 15:15, exit 09:20. Use first expiry strictly after D; expiry-morning exits are allowed, never past expiry 15:15.
- fut; fut_put adds long PE ATM-200; _trend requires entry spot > SMA of the previous 20 daily closes, excluding D.
- spot_points is a cost-free spot control; rupees are points × the same fixed quantity. It is independent of option-data availability.

## Variant comparison

| Variant | Trades | Skipped | Net Rs | Gross Rs | Costs Rs | Net points | CAGR | Max DD Rs | Win % | PF | Avg net | Worst | Best |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fut | 1313 | 282 | 87,823.27 | 242,273.85 | 154,450.58 | 1351.13 | 4.39% | 286,841.13 | 54.53 | 1.03 | 66.89 | -62,387.43 | 50,082.60 |
| fut_put | 1310 | 285 | -270,833.83 | -48,580.35 | 222,253.48 | -4166.67 | -100.00% | 423,445.89 | 49.62 | 0.90 | -206.74 | -19,478.50 | 44,801.77 |
| fut_trend | 790 | 805 | 270,656.84 | 361,458.50 | 90,801.66 | 4163.95 | 11.05% | 86,202.65 | 54.68 | 1.18 | 342.60 | -30,248.55 | 37,762.01 |
| fut_put_trend | 788 | 807 | -54,822.05 | 75,836.80 | 130,658.85 | -843.42 | -3.47% | 178,131.58 | 50.38 | 0.96 | -69.57 | -17,415.44 | 27,067.26 |
| spot_points | 1593 | 2 | 1,116,183.25 | 1,116,183.25 | 0.00 | 17172.05 | 27.45% | 226,161.00 | 59.38 | 1.30 | 700.68 | -66,257.75 | 51,259.00 |

## By year (exit): net Rs

| Year | fut | fut_put | fut_trend | fut_put_trend | spot_points |
|---|---:|---:|---:|---:|---:|
| 2020 | 115,210.25 | 8,243.65 | 144,069.76 | 57,030.96 | 214,019.00 |
| 2021 | 172,830.18 | 102,671.76 | 73,418.12 | 31,655.51 | 366,119.00 |
| 2022 | -73,573.05 | -102,361.35 | 8,262.98 | -44,035.33 | 64,460.50 |
| 2023 | 43,456.40 | -2,508.75 | 69,418.66 | 32,655.23 | 196,098.50 |
| 2024 | 37,396.83 | -26,752.46 | -21,905.16 | -47,524.15 | 239,187.00 |
| 2025 | -57,377.50 | -127,342.20 | 14,673.66 | -48,785.28 | 123,145.75 |
| 2026 | -150,119.85 | -122,784.48 | -17,281.20 | -35,819.00 | -86,846.50 |

## Spot control by year

| Year | Trades | Spot points |
|---|---:|---:|
| 2020 | 249 | 3292.60 |
| 2021 | 247 | 5632.60 |
| 2022 | 247 | 991.70 |
| 2023 | 245 | 3016.90 |
| 2024 | 245 | 3679.80 |
| 2025 | 247 | 1894.55 |
| 2026 | 113 | -1336.10 |

## Skip reasons per variant

| Variant | Reason | Count |
|---|---|---:|
| fut | segment0:entry:synthetic_ce:missing_contract_file | 2 |
| fut | segment0:entry:synthetic_ce:missing_same_day_quote | 274 |
| fut | segment0:exit:synthetic_ce:missing_same_day_quote | 4 |
| fut | segment0:exit:synthetic_pe:missing_same_day_quote | 1 |
| fut | segment0:exit_past_expiry | 1 |
| fut_put | segment0:entry:hedge_put:missing_contract_file | 1 |
| fut_put | segment0:entry:hedge_put:missing_same_day_quote | 1 |
| fut_put | segment0:entry:synthetic_ce:missing_contract_file | 2 |
| fut_put | segment0:entry:synthetic_ce:missing_same_day_quote | 274 |
| fut_put | segment0:exit:hedge_put:missing_same_day_quote | 1 |
| fut_put | segment0:exit:synthetic_ce:missing_same_day_quote | 4 |
| fut_put | segment0:exit:synthetic_pe:missing_same_day_quote | 1 |
| fut_put | segment0:exit_past_expiry | 1 |
| fut_put_trend | segment0:entry:hedge_put:missing_contract_file | 1 |
| fut_put_trend | segment0:entry:hedge_put:missing_same_day_quote | 1 |
| fut_put_trend | segment0:entry:synthetic_ce:missing_same_day_quote | 176 |
| fut_put_trend | segment0:exit:synthetic_ce:missing_same_day_quote | 3 |
| fut_put_trend | segment0:exit_past_expiry | 1 |
| fut_put_trend | trend_filter | 625 |
| fut_trend | segment0:entry:synthetic_ce:missing_same_day_quote | 176 |
| fut_trend | segment0:exit:synthetic_ce:missing_same_day_quote | 3 |
| fut_trend | segment0:exit_past_expiry | 1 |
| fut_trend | trend_filter | 625 |
| spot_points | missing_spot_control | 2 |
