# VIX Playbook

Which strategy to run at which India VIX level, and a combined book that switches by VIX band. Built from existing results; nothing is re-simulated.

- Script: [`backtesting/python/vix-playbook/`](../../python/vix-playbook/)
- Results: [`backtesting/results/vix-playbook/`](../../results/vix-playbook/)
- Site: run `python -m http.server 8000 -d backtesting`, then open http://localhost:8000/site/vix-playbook/

Back to the [backtesting index](../../README.md).

## Setup

- **Band:** India VIX close of the session before entry: <12, 12-14, 14-16, 16-18, 18-20, 20-24, 24+.
- **Metric:** net P/L per share in bps of the prior-session NIFTY close. This removes the lot-size eras and the change in index level.
- **Book:** one intraday straddle slot (daily adjusted straddle / 50%-SL straddle / expiry-day straddle), the weekly adjusted straddle, Supertrend synthetic future, and 25-SMA overnight ITM 200.
- **Capital base:** Rs 30,03,950, the sum of each sleeve's reference base. This is not SPAN margin.
- **Costs and fills:** each sleeve keeps its own cost model. Fills are at recorded prices.
- **Veto rule (the playbook):** a band is OFF only when it has >= 15 trades, mean < 0 and t <= -1.
- **Evidence rule:** a band is ON only when it has >= 15 trades, mean > 0 and t >= 1.
- **Walk-forward:** rules for year Y are fitted on trades before Y only. 2020 is training only.

## Results, 2021-01-01 to 2026-06-16

| Status | Variant | Net P/L | CAGR | Max DD | Remarks |
|---|---|---:|---:|---:|---|
| Current | Always on (no VIX gate) | Rs 40,55,241 | 16.96% | Rs 4,92,940 | Baseline |
| Current | **VIX-switched, veto rule, walk-forward** | **Rs 38,07,025** | **16.19%** | **Rs 3,82,100** | 6% less profit, 22% smaller drawdown. The honest number |
| Current | VIX-switched, evidence rule, walk-forward | Rs 16,66,858 | 8.43% | Rs 3,09,134 | Too strict: flat 852 of 1,332 sessions; no history for VIX < 12 until 2023 |
| Hindsight | Evidence rule, in-sample | Rs 36,55,032 | 15.72% | Rs 2,55,005 | Rules fitted on all data. Not tradable; measures what hindsight is worth |

**Conclusion.** VIX switching works as a risk filter, not a profit engine. Below VIX 14 no premium strategy shows a real edge. From 14 to 20 most of them do. Above 20, the 2020-22 record is positive, but the 2024-26 spikes lost money for the daily adjusted straddle and the 25-SMA overnight.

## No-monitoring books, 2021-01-01 to 2026-06-16

No monitoring means every exit is placed as an order at entry: one stop per leg and a timed 15:20 square-off. Both straddle backtests fill a stop at the stop price, or at the bar open when the price gaps through. That matches a resting order.

| Book | Net P/L | Max DD | P/DD | Remarks |
|---|---:|---:|---:|---|
| **Expiry-day straddle, 50% leg stops** | **Rs 7,55,843** | **Rs 1,17,680** | **6.4** | Recommended core. Trades once a week; the only losing year is 2023 (-Rs 0.4L) |
| Expiry-day strangle +/-100 | Rs 4,39,980 | Rs 49,800 | 8.8 | Lower-risk version |
| 50%-SL straddle every session | Rs 10,79,092 | Rs 3,50,852 | 3.1 | The 4 extra days per week add Rs 3.2L of profit for Rs 2.3L more drawdown; lost money in 2023 and 2026 |
| Expiry-day straddle, prior VIX >= 14 | Rs 6,77,207 | Rs 72,591 | 9.3 | The 14 floor is hindsight from the band table |

The VIX veto rule changes almost nothing for these books, because no band shows a significant loss. Live risk: index-option stops are usually stop-limit orders, which can skip in a spike and leave a naked leg open. That risk is not modelled.

## Caveats

- **Hindsight in the bands:** the band edges were chosen after looking at the data.
- **Era confound:** 351 of the 392 days with VIX >= 20 fall in 2020-22.
- **Small samples:** expiry-only strategies have about 30-60 trades per band.
- **Capital:** the daily adjusted straddle's Rs 3L base understates the real margin for 300 qty.

## What suits Mondays, Wednesdays and Fridays (Nov 2026)

Script: `python/vix-playbook/weekday_dte_map.py`. It reads existing result CSVs
and buckets every session by days to its index's weekly expiry, then maps the
buckets to today's calendar: NIFTY expires Tue and SENSEX Thu, so Mon = NIFTY
DTE 1, Wed = NIFTY DTE 4 / SENSEX DTE 1, and Fri = NIFTY DTE 2. Output:
`results/vix-playbook/weekday_dte_map_summary.md`.

- **Only expiry day has a clear edge.** Every short straddle earns +4.5 to +6.8
  bps on DTE 0 (t ≈ 3.2–3.7), and that day is already in the live plan.
- **Monday (NIFTY DTE 1) is the only free day that leans positive.** Straddles earn
  +1.5 to +2.1 bps (t 1.1–1.7, positive in only 3–5 of 7 years). That is about
  Rs 230–330 a session at 1 lot today, or roughly Rs 12–16k a year.
- **Wednesday has nothing.** NIFTY DTE 4 is about zero, and SENSEX DTE 1 earns
  +0.6 bps (t 0.3).
- **Friday (NIFTY DTE 2) is negative** for plain straddles: −2.1 to 0 bps. Only the
  adjusted straddle is above zero (+1.2, t 1.0), and that is at 300 qty.
- The directional intraday option trades (ORB, prev-day breakout, gap) and the
  ±800 strangle have no positive DTE bucket worth trading. The coin flip on
  Mon/Wed/Fri is in `docs/results/heads-tails.md`.
