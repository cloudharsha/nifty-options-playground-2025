# NIFTY futures/options hybrid: covered_call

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
- Each observed weekly expiry: enter first spot session after previous observed expiry at 09:45, exit expiry 15:15; management none.
- fut; covered_call adds short CE ATM+200; collar also adds long PE ATM-200; covered_call_trend requires entry spot > previous-20-day-close SMA.
- A cycle without a known previous expiry is skipped; first-week data is not assumed available on the preceding expiry.

## Variant comparison

| Variant | Trades | Skipped | Net Rs | Gross Rs | Costs Rs | Net points | CAGR | Max DD Rs | Win % | PF | Avg net | Worst | Best |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fut | 325 | 9 | 395,822.98 | 435,775.60 | 39,952.62 | 6089.58 | 14.52% | 322,851.00 | 54.46 | 1.15 | 1,217.92 | -86,928.09 | 66,718.42 |
| covered_call | 325 | 9 | 378,105.85 | 435,619.60 | 57,513.75 | 5817.01 | 14.06% | 211,272.12 | 61.23 | 1.18 | 1,163.40 | -82,783.43 | 42,814.15 |
| collar | 324 | 10 | 918.76 | 75,497.50 | 74,578.74 | 14.13 | 0.05% | 244,250.28 | 54.01 | 1.00 | 2.84 | -16,422.04 | 14,156.86 |
| covered_call_trend | 196 | 138 | 180,839.15 | 214,811.35 | 33,972.20 | 2782.14 | 8.08% | 212,719.31 | 60.20 | 1.15 | 922.65 | -61,440.94 | 28,870.66 |

## By year (exit): net Rs

| Year | fut | covered_call | collar | covered_call_trend |
|---|---:|---:|---:|---:|
| 2020 | 231,689.79 | 180,404.10 | 99,512.05 | 184,819.45 |
| 2021 | 187,034.18 | 158,599.38 | 49,026.69 | 24,085.36 |
| 2022 | -32,025.42 | 24,206.25 | -2,809.93 | 94,815.08 |
| 2023 | 124,330.35 | 64,109.97 | 37,530.45 | 55,517.56 |
| 2024 | -37,427.92 | -40,475.43 | -63,044.56 | -35,924.48 |
| 2025 | -8,735.31 | 18,789.22 | -69,165.25 | -79,243.43 |
| 2026 | -69,042.69 | -27,527.64 | -50,130.69 | -63,230.40 |

## Skip reasons per variant

| Variant | Reason | Count |
|---|---|---:|
| collar | missing_spot_entry | 2 |
| collar | no_previous_expiry | 1 |
| collar | segment0:entry:hedge_put:missing_contract_file | 1 |
| collar | segment0:entry:synthetic_ce:missing_contract_file | 1 |
| collar | segment0:entry:synthetic_ce:missing_same_day_quote | 3 |
| collar | segment0:exit:synthetic_ce:missing_same_day_quote | 2 |
| covered_call | missing_spot_entry | 2 |
| covered_call | no_previous_expiry | 1 |
| covered_call | segment0:entry:synthetic_ce:missing_contract_file | 1 |
| covered_call | segment0:entry:synthetic_ce:missing_same_day_quote | 3 |
| covered_call | segment0:exit:synthetic_ce:missing_same_day_quote | 2 |
| covered_call_trend | missing_spot_entry | 2 |
| covered_call_trend | no_previous_expiry | 1 |
| covered_call_trend | segment0:entry:synthetic_ce:missing_same_day_quote | 1 |
| covered_call_trend | segment0:exit:synthetic_ce:missing_same_day_quote | 1 |
| covered_call_trend | trend_filter | 133 |
| fut | missing_spot_entry | 2 |
| fut | no_previous_expiry | 1 |
| fut | segment0:entry:synthetic_ce:missing_contract_file | 1 |
| fut | segment0:entry:synthetic_ce:missing_same_day_quote | 3 |
| fut | segment0:exit:synthetic_ce:missing_same_day_quote | 2 |
