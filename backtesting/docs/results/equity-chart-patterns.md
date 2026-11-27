# Equity Chart Patterns — Flag & Pole

Bull and bear flag breakouts on 217 NSE F&O stocks. Each trade is 1 futures lot
at the Dec-26 lot size, priced off yfinance cash bars, with full futures costs
(Rs 20/order, exchange, SEBI, stamp, 0.05% STT on sells, GST) plus 2 bps of
slippage per fill. Costs come to about 5.4 bps per trade.

- Script: [`run_flag_pole_scan.py`](../../python/equity-chart-patterns/run_flag_pole_scan.py)
- Results: [`results/equity-chart-patterns/`](../../results/equity-chart-patterns/)

Back to the [backtesting index](../../README.md).

## Rules (from common published definitions)

- **Pole:** a rise of at least 2, 3 or 5% within 7 bars into the pole top.
- **Flag:** 3–12 bars that never exceed the pole top and retrace at most 38% or
  50% of the pole. Published guides put the limit between 38% and 50%; deeper
  pullbacks are "not a flag".
- **Entry:** a buy-stop at the flag high (sell-stop at the flag low for a bear
  flag), placed at a bar's close and active for the next bar.
- **Stop:** the opposite side of the flag.
- **Target:** 1:1, 1:2, 1:3 or 1:4 reward-to-risk, or the measured move (the
  pole height added to the breakout).
- **Time exit:** after 35 bars on 1h (about 5 sessions) or 50 bars on 15m.
- **Control:** each pattern trade is replayed at a random bar of the same stock,
  with the same side, the same stop % and the same exits, over 10 seeds.

**Entry-bar ambiguity.** On 1h bars, 15% of breakouts also touch the stop
inside the entry bar, and the bar cannot show which came first. The default run
counts these as stops (pessimistic). A second run (`_optimistic`) says they are
not stopped. The truth lies between the two. On 15m bars only 4% of trades
are affected.

## Results

### 1h, one year (27 Nov 2025 – 26 Nov 2026): no edge

| Pole / retr | 1:1 | 1:2 | 1:3 | 1:4 | Measured move |
|---|---:|---:|---:|---:|---:|
| 2% / 0.5 (pessimistic) | −13.2 | −12.7 | −11.5 | −12.8 | −12.6 |
| 3% / 0.5 (pessimistic) | −12.5 | −12.3 | −12.3 | −13.2 | −13.8 |
| 5% / 0.5 (pessimistic) | −8.1 | −7.4 | −7.8 | −4.8 | −7.6 |
| 3% / 0.5 (optimistic) | −2.3 | −2.4 | −2.4 | −3.2 | −3.5 |
| 5% / 0.5 (optimistic) | +3.0 | +3.4 | +3.7 | +6.7 | +5.2 |

All figures are net bps per trade, over 2,700–9,400 trades per cell.

- Before costs, the average trade is about −0.05R in every pessimistic cell, so
  there is no edge to pay the costs from.
- Win rates sit right at the breakeven for each reward-to-risk ratio: 45% at 1:1
  (breakeven 50%), 33% at 1:2 (33%), 27% at 1:3 (25%) and 24% at 1:4 (20%).
  Changing the ratio only moves trades between wins and losses. It does not
  create profit.
- Most pessimistic cells do worse than the random-entry control (−4 to −10 bps),
  and only 3 of 12 months are positive at 1:2. Even the optimistic bound is
  roughly zero, except for 5% poles at about +3 to +7 bps, with t below 1.

### 15m, 60 sessions (31 Aug – 26 Nov 2026): positive, but a regime

| Pole / retr | 1:1 | 1:2 | 1:3 | 1:4 | MM | Control at 1:3 |
|---|---:|---:|---:|---:|---:|---:|
| 2% / 0.38 | −4.4 | +2.8 | +5.2 | +6.1 | +6.7 | −5.6 |
| 3% / 0.38 | −3.4 | +8.5 | +10.3 | +9.9 | +9.8 | −6.2 |
| 3% / 0.5 | −3.3 | +7.5 | +9.6 | +8.5 | +7.9 | −2.4 |
| 5% / 0.5 | −13.6 | −1.5 | −4.5 | −3.0 | −2.5 | +1.6 |

- At 1:2 and above, 2–3% poles beat the control by 10–15 bps. The best t-stat
  is only 1.9, and that is after 30 cells were tried.
- **This is the period, not the timeframe.** The 1h pattern over the same
  Sep–Nov window was also positive: at 3% / 0.5 it made +5.8 bps at 1:2 and
  +11.0 at 1:3 (pessimistic), and +17 to +23 bps (optimistic). Over the
  full year the same rules lost money. Sep–Nov 2026 was a good stretch for
  breakouts, and Dec 2025 to Aug 2026 was a bad one.
- 1:1 loses in every 15m cell. With wider targets, the occasional
  continuation pays for the many small stops.

## Verdict

Across the 1h year, flag-and-pole breakouts on F&O stocks are a coin flip that
costs about 5 bps a trade, whatever the reward-to-risk ratio. The last three
months were positive on both timeframes. That is too short, and too clearly a
market phase, to trade on. If it is worth anything, it is a candidate to paper
trade at 1:3 with a 3% pole, re-checked as more 15m history builds up.

## Caveats

- Today's F&O list is applied to the past (survivorship bias). The data is cash
  bars, so there is no futures basis or roll.
- Rupee totals (in the summaries) add up 1 lot of every signal, with lot
  notionals of Rs 5–10L. Read bps per trade instead. The book column caps the
  portfolio at 10 open positions, with 20% margin.
- Fills are assumed at the trigger or the open. Fast breakouts often fill worse.

## Uptrend + dip + pattern (daily, 2012–2026)

Script: [`run_uptrend_dip_patterns.py`](../../python/equity-chart-patterns/run_uptrend_dip_patterns.py).
Summary: [uptrend_dip_patterns_summary.md](../../results/equity-chart-patterns/uptrend_dip_patterns_summary.md).

The idea: trade only stocks in a monthly uptrend, wait for a daily correction,
then buy a daily pattern breakout.

- **Monthly uptrend:** an all-time-high monthly close within the last 3 or 6
  completed months, with at least 36 months of history.
- **Dip:** daily RSI(14) fell to 35 or 40 or lower during the correction.
- **Patterns:**
  - *Flag:* pole of at least 5% or 10%, flag retracing at most 50%.
  - *Cup and handle:* cup 15–130 days long and 10–40% deep, rims within 5% of
    each other, handle of 3–15 days and at most 15% deep.
  - *RSI turn:* a no-pattern baseline that buys when the dip turns up.
- **Entry and exits:** buy-stop at the trigger. Stop at the flag low or handle
  low. Target of 1:1–1:4 or the measured move, with a 60-day time exit.
- **"Has worked on this chart before":** keep a signal only if the stock's
  previous trade in the same setup was a winner.
- **Sizing and costs:** cash delivery at Rs 1L per trade, at most 10 positions
  open, about 37 bps round trip including slippage.
- **Data:** 208 of today's F&O stocks, using the full yfinance daily history in
  `equity/data_max/`.
- **Control:** random entries on the same stock at bars where the same
  ATH + RSI condition holds, with the same stop % and the same exits.

| Setup (ATH 6m, RSI ≤ 40, 1:3) | Trades | Net bps/trade | Random entry, same condition | Last 2 years (n, bps) | Book net, 2012–26 | Book DD |
|---|---:|---:|---:|---|---:|---:|
| Flag, 5% pole | 1,237 | +62 | +37 | 226, −17 | Rs 5.36L | Rs 2.29L |
| Flag, 10% pole | 900 | +77 | +56 | 162, +33 | Rs 5.41L | Rs 2.27L |
| Cup and handle | 847 | +92 | +62 | 132, −66 | Rs 7.49L | Rs 1.69L |
| RSI turn (no pattern) | 4,271 | +137 | +104 | 855, −56 | Rs 21.27L | Rs 2.98L |
| Flag 5%, no filter at all | 6,686 | +39 | — | 1,023, −59 | Rs 10.34L | Rs 5.82L |

- **Most of the return comes from the condition, not the pattern.** Random entries
  in an ATH stock during a dip earn +37 to +104 bps per trade. The patterns
  add +20 to +30 bps in some cells and lose to random in others (flag 10%,
  ATH 3m: +68 vs +91). The plain RSI turn, with no pattern, makes the most
  money because it trades most often.
- **The filter does help.** Compared with the same patterns on every stock, it
  lifts bps per trade and roughly halves the book drawdown. But it filters a
  long-only system over a 2012–2026 bull run, applied to today's F&O list, so
  part of the lift is survivorship.
- **Wider targets win, and 1:1 is about zero everywhere.** Gains come from
  letting the few strong continuations run, which matches the flag study.
- **The last two years are negative in almost every cell** (−17 to −100 bps
  per trade). The exception is flag 10% / ATH 6m at +33 on 162 trades. 2025
  was a losing year for every pattern book.
- **"Has worked before" is noise.** It raises flag bps (for example, +199 vs +77)
  but turns cup and handle negative (−14 vs +79 at ATH 3m / RSI ≤ 40), on
  samples of only 60–300 trades.
- **It is well below buy and hold.** NIFTY went from about 4,700 to about 24,000 over
  2012–2026, roughly 12% a year. The best pattern book made about Rs 7.5L on up
  to Rs 10L deployed over 15 years.

Verdict: buying dips in stocks near all-time highs has carried a real positive
drift, and the patterns add little on top of it. None of these setups worked
over the last two years.

## Trend Pattern Trading Strategy — the 27 Nov 2026 draft, as written

Script: [`run_trend_pattern_strategy.py`](../../python/equity-chart-patterns/run_trend_pattern_strategy.py).
Summary: [trend_pattern_strategy_summary.md](../../results/equity-chart-patterns/trend_pattern_strategy_summary.md).

This run adds the parts of the written draft that the previous run left out:

- **Universe:** indices (NIFTY, BANKNIFTY, SENSEX, NIFTY IT, Midcap 50) and
  commodities (GOLDBEES, SILVERBEES, and COMEX/NYMEX gold, silver, copper, crude
  and natural gas) alongside 208 stocks.
- **"Near" all-time high:** an ATH monthly close in the last 3 months, or the
  monthly close within 5% or 10% of the ATH.
- **Oversold:** daily RSI ≤ 40 or ≤ 35, or weekly RSI ≤ 45.
- **Stop:** pivot low − 1 × daily ATR(14).
- **Exits:** 1:2, 1:3, or an ATR trailing stop (latest pivot low − 1 ATR).
- **Repetition:** "last" (the previous trade on that instrument won) or "rate"
  (at least 2 prior trades, ≥ 50% of them winners).
- **Sizing:** 1% or 2% of equity at risk per trade, notional = risk ÷ stop
  distance, Rs 10L start, compounding, no leverage.

Entries run from 2012 to Nov 2026. The benchmark is NIFTY buy and hold: 12.2% CAGR
with a 38% max drawdown (price index, no dividends).

| Setup | Trades | Win % | Net R/trade | Same-state random R | Last 2y R | 1% risk CAGR / DD | 2% risk CAGR / DD |
|---|---:|---:|---:|---:|---:|---|---|
| Flag, ATH 3m, RSI ≤ 40, trail | 781 | 34.7 | +0.36 | +0.31 | −0.15 | 11.1% / 17.0% | 13.2% / 21.8% |
| Flag, near 10%, RSI ≤ 40, trail | 991 | 33.7 | +0.33 | +0.32 | −0.26 | 9.1% / 15.4% | 10.6% / 28.1% |
| Cup, near 10%, RSI ≤ 40, 1:3 | 1,115 | 42.0 | +0.25 | +0.31 | −0.11 | 10.1% / 26.8% | 15.3% / 27.4% |
| Cup, near 10%, RSI ≤ 40, trail | 1,134 | 38.9 | +0.33 | +0.23 | −0.21 | 10.7% / 19.2% | 10.9% / 31.9% |
| No pattern (RSI turn), near 10%, RSI ≤ 40, 1:2 | 3,084 | 47.1 | +0.18 | +0.21 | −0.11 | 12.6% / 19.8% | 15.7% / 21.9% |

- **The patterns still add nothing over the condition.** Across all 27 settings
  per pattern, flags beat same-state random entries in 2 of 27 (by −0.14R on
  average). Cup and handle beats random in 15 of 27 (by +0.01R on average), and
  the RSI turn in 8 of 27. "Monthly uptrend + daily oversold" is where the edge
  sits, and it is the same edge random entries get.
- **The repetition hypothesis fails.** Keeping only instruments whose past
  setups worked lowers net R in about 3 of every 4 settings ("rate": 19 of 81
  better, "last": 20 of 81). It cuts book CAGR to between −3% and +5% in the
  pattern books.
- **The ATR stop works as intended.** The median stop is 6–8% from entry, and
  the median hold is 24–32 sessions. For NIFTY itself that is about 2%, close to
  the 400–600 points in the draft. The trailing exit helps flags (+0.36R vs
  +0.21R at 1:3); for cups it is a wash.
- **Sizing:** at 1% risk the best books earn 9–12.6% CAGR with 15–20% drawdown.
  That is about NIFTY's return with half its drawdown, but on a survivor
  universe. 2% risk adds 2–5 points of CAGR for 5–12 more points of drawdown.
- **Indices and commodities are too few to judge.** Indices take 20–200 trades
  per setup (mostly positive over the full period, negative over the last 2
  years). Commodities take 4–60.
- **The last 2 years are negative in almost every pattern setup.** 2025 and
  2026 are losing years for every pattern book.
