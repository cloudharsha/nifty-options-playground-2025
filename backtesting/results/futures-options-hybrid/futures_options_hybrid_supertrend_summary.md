# NIFTY futures/options hybrid: supertrend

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
- Supertrend Wilder ATR(10), multiplier 3, on 15-minute spot; first TR high-low, ATR seed mean of N TRs, standard final bands, initial direction down at seed. Available 2019 history warms the indicator.
- First eligible closed bar initializes the warmed direction; subsequent flips reverse at bar stamp + 15 minutes, never the bar start. No trades before 2020-01-02.
- A close at/after 15:30 or outside a session acts at the next session's first observed synthetic option minute >=09:16, never forced to 09:30. Simultaneous queued signals use the latest direction.
- Choose first expiry >= trade date when minute <15:15; otherwise strictly later. At expiry 15:15 close and reopen same direction in next expiry at fresh ATM. A simultaneous flip takes precedence over a redundant roll.
- fut_hedged adds long PE ATM-200 when long, long CE ATM+200 when short. One flip-to-flip holding (all rolls) is one trade. When the next weekly has no quote at the 15:15 expiry-day roll (2020-24 data), the roll re-opens at the next session 09:16, flat overnight; final holding liquidated last in-range session 15:15.

## Variant comparison

| Variant | Trades | Skipped | Net Rs | Gross Rs | Costs Rs | Net points | CAGR | Max DD Rs | Win % | PF | Avg net | Worst | Best |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fut | 1126 | 24 | 771,407.05 | 939,875.30 | 168,468.25 | 11867.80 | 22.27% | 376,469.21 | 38.72 | 1.17 | 685.09 | -36,221.77 | 80,637.61 |
| fut_hedged | 1121 | 29 | -68,942.75 | 171,798.25 | 240,741.00 | -1060.66 | -4.50% | 560,925.33 | 34.34 | 0.98 | -61.50 | -21,496.89 | 61,844.60 |

## By year (exit): net Rs

| Year | fut | fut_hedged |
|---|---:|---:|
| 2020 | 96,117.18 | -382.97 |
| 2021 | 326,257.45 | 191,713.91 |
| 2022 | 21,113.99 | -66,306.69 |
| 2023 | 34,992.38 | -31,720.70 |
| 2024 | -68,473.68 | -159,927.24 |
| 2025 | 190,939.35 | -56,492.77 |
| 2026 | 170,460.37 | 54,173.70 |

## Skip reasons per variant

| Variant | Reason | Count |
|---|---|---:|
| fut | expiry_not_in_calendar | 1 |
| fut | segment0:entry:synthetic_ce:missing_contract_file | 1 |
| fut | segment0:entry:synthetic_ce:missing_same_day_quote | 17 |
| fut | segment0:exit:synthetic_ce:missing_same_day_quote | 2 |
| fut | segment1:entry:synthetic_ce:missing_same_day_quote | 1 |
| fut | segment1:exit:synthetic_ce:missing_same_day_quote | 1 |
| fut | segment1:missing_spot_entry | 1 |
| fut_hedged | expiry_not_in_calendar | 1 |
| fut_hedged | segment0:entry:hedge_put:missing_contract_file | 1 |
| fut_hedged | segment0:entry:synthetic_ce:missing_contract_file | 1 |
| fut_hedged | segment0:entry:synthetic_ce:missing_same_day_quote | 17 |
| fut_hedged | segment0:exit:synthetic_ce:missing_same_day_quote | 2 |
| fut_hedged | segment1:entry:hedge_call:missing_same_day_quote | 1 |
| fut_hedged | segment1:entry:hedge_put:missing_contract_file | 1 |
| fut_hedged | segment1:entry:hedge_put:missing_same_day_quote | 2 |
| fut_hedged | segment1:entry:synthetic_ce:missing_same_day_quote | 1 |
| fut_hedged | segment1:exit:synthetic_ce:missing_same_day_quote | 1 |
| fut_hedged | segment1:missing_spot_entry | 1 |
