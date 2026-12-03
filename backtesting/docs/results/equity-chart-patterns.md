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

## Short-term breakout (Chartink scan) + monthly uptrend (daily, 2012–2026)

Script: [`run_short_term_breakout.py`](../../python/equity-chart-patterns/run_short_term_breakout.py).
Summary: [short_term_breakout_summary.md](../../results/equity-chart-patterns/short_term_breakout_summary.md).

- **Scan** (chartink.com/screener/short-term-breakouts, evaluated at the daily close):
  the highest close of the last 5 days exceeds 1.05 × the 120-day highest close
  that ended 6 sessions ago. Volume must beat its 5-day SMA, and the stock must
  close up. `all` takes every scan day. `first` takes only the first hit after 10
  quiet sessions.
- **Monthly trend:** `none`, `ath3` or `near10`, as defined in the previous section.
- **Trade:** buy at the next session's open, with the stop at the signal-day low
  (the trade is skipped if the stock opens below it). Exits are 1:2, 1:3 or 1:4
  (60-session time exit), `trailP` (the stop ratchets to each new 3-bar swing
  low), or `trailC` (highest high − 3 ATR). Costs are the same as above: cash
  delivery plus 5 bps of slippage, about 37 bps round trip.
- **Data:** 208 stocks and 7,715 raw scan hits since 2012. The median stop is
  4.5–4.9% below entry.

| Trend / signals | Exit | Trades | Win % | Net R | Same-state random R | Last 2y R | 1% book CAGR / DD (Rs) |
|---|---|---:|---:|---:|---:|---:|---|
| none / first | 1:4 | 3,314 | 29.4 | +0.11 | +0.18 | −0.06 | 5.0% / 51% (6.13L) |
| none / first | 1:3 | 3,422 | 32.3 | +0.07 | +0.09 | −0.12 | 5.5% / 49% (6.14L) |
| near10 / first | 1:4 | 1,684 | 28.6 | +0.07 | +0.22 | −0.05 | 3.4% / 58% (5.75L) |
| near10 / first | trailP | 1,647 | 28.1 | +0.05 | +0.07 | +0.03 | 2.3% / 59% (5.85L) |
| near10 / first | 1:2 | 1,814 | 36.7 | −0.04 | +0.07 | −0.15 | −0.9% / 51% (5.07L) |
| ath3 / first | 1:4 | 1,358 | 28.0 | +0.07 | +0.17 | −0.15 | 1.4% / 52% (5.18L) |
| any | trailC | 1,363–3,708 | ~28 | −0.08 to −0.11 | +0.04 to +0.12 | ≤ −0.10 | negative / 64–87% |

- **The breakout entry is worse than random.** In all 30 cells, random opens
  on the same stock in the same monthly-trend state, with the same stop % and
  exits, do at least as well. The closest cell is near10 / first / trailP (+0.05 vs
  +0.07, about equal). By this measure, buying the day after a 5% breakout above
  the 4-month high is a worse entry than a coin flip.
- **The monthly-trend filter does not help here.** It lowers R per trade
  (+0.11 → +0.07 at 1:4) and roughly halves the trade count. This is the
  opposite of the dip studies, where the filter carried the edge.
  Breakouts already sit near highs, so the filter adds nothing.
- **The stop is the problem.** The breakout-day low sits right under a large,
  stretched candle. Stops under 2% lose −0.30R per trade, because ~37 bps of
  costs is about 0.2R on its own. Stops of 4–7% make +0.13R, and stops over 7%
  make +0.25R (near10 / 1:3). This was found after the fact, so it is not a
  tested rule.
- **Wide targets help, and 1:2 loses everywhere.** The win rate falls toward
  breakeven as the target widens (37% at 1:2, 29% at 1:4), as in every other
  pattern study. The chandelier trail loses in every cell: 3 ATR gives back too
  much from a breakout entry.
- **The results are regime-driven.** 2012–13, 2015–16 and 2018–19 lose
  −0.3 to −0.7R per trade. 2014, 2021 and 2023 (+0.8 to +1.1R at 1:4 / trailP)
  carry the total. The books have 50–60% drawdowns even at 1% risk, because
  win rates are only 28–37%.

Verdict: as a standalone entry, the Chartink short-term breakout scan has no
edge on F&O stocks, with or without the monthly uptrend filter. It earns less
than random entries in the same trend state, and its books carry 50%+
drawdowns. If kept at all, use it as a watch-list, not a trigger.

## 28 Chartink bullish screeners + monthly uptrend (daily, 2012–2026)

Script: [`run_chartink_screeners.py`](../../python/equity-chart-patterns/run_chartink_screeners.py).
Summary: [chartink_screeners_summary.md](../../results/equity-chart-patterns/chartink_screeners_summary.md).
Grid: [chartink_screeners_grid.csv](../../results/equity-chart-patterns/chartink_screeners_grid.csv).

- **Screeners.** Each screener on chartink.com/screeners embeds its rules in its
  `atlas_query`. The admin lists had 117 scans on 28 Nov 2026. This study keeps
  the 28 that are daily and long-side: momentum, crossovers, candlestick
  reversals, range breakouts and multi-timeframe MACD/RSI. It leaves out
  fundamentals, intraday scans, bearish scans and non-directional ones (doji,
  plain NR7). Each scan is transcribed as written. Absolute price and volume
  floors (close > 50, volume > 1L) are dropped; they are liquidity filters that
  every F&O stock passes, and on split-adjusted history they would cut early bars.
- **Grid.** Signals take the first hit per 10-session episode. Trend is
  none / ath3 / near10. The stop is the signal-day low, or that low − 1 ATR(14).
  Exits are R3 or R4 (60 sessions), or the swing-low trail. Entry is the next
  open. Costs are cash delivery plus 5 bps of slippage. That makes 504 cells.
- **Metric.** The metric is net bps per trade at equal rupee size. Mean R is
  unusable here: signal-day-low stops can be 0.01% wide, and a single such trade
  scored +2,208R. Each cell is compared with random opens on the same stock in
  the same monthly-trend state, with the same stop % and exits. The data is
  split into halves: 2012 to Jun 2019, and Jul 2019 to Nov 2026.

**Overall, it is a coin flip.** 254 of 480 cells (n ≥ 30) beat their control.
At one fixed setting (near10 / ATR stop / R3), 10 screeners beat random and 17
do not.

**The monthly filter usually hurts these scans.** Against no filter, `ath3`
gives higher bps in 48 of 156 cells and `near10` in 30. It improves the edge
over control in only 43–44. The momentum scans (bullish momentum, MA strong
buy, MACD 3-timeframe, strong stocks, wide range) beat random without the
filter (+6 to +21 bps median). With it, they fall below random (−8 to −36).
The filter and these scans measure the same thing, so stacking them adds nothing.

**How consistent each screener is.** The table counts cells (out of 18, with
n ≥ 30 in each half) that beat the control in both halves. It also gives the
median edge in bps.

| Screener (Chartink slug) | Both halves | Median edge | none / ath3 / near10 |
|---|---:|---:|---|
| Ichimoku cloud crossover (`ichimoku-uptrend-cloud-crossover`) | 17 / 18 | +35 | +50 / +32 / +24 |
| Morning star (`morning-star-bullish-pattern`) | 16 / 18 | +82 | +67 / +114 / +94 |
| Bullish harami (`bullish-harami-11`) | 9 / 18 | +60 | +51 / +68 / +31 |
| OHOL long (`ohol-prb`) | 8 / 18 | +4 | +30 / −1 / −4 |
| 4-MA crossover, Technical Indicators, RSI divergence | 3–6 / 18 | +16 to +41 | small samples, mostly first half |
| Short-term breakouts (`short-term-breakouts`) | 3 / 18 | −24 | +45 / −68 / −32 |
| Supertrend, RSI-30 exit, 200 EMA cross, futures crossover | 0–1 / 18 | −27 to −58 | — |

**The morning star is the one candidate.** Rules (`morning-star-bullish-pattern`):
- 3 days ago a red candle, and 2 days ago a lower red close.
- Yesterday a small green candle that opens and closes below the day-2 close.
- Today a green candle that opens above yesterday's open and close, on higher
  volume than yesterday.

| Morning star cell | Trades | Win % | Net bps | Random | H1 / ctrl | H2 / ctrl | Last 2y n / bps | 1% book CAGR / DD |
|---|---:|---:|---:|---:|---|---|---|---|
| none / ATR stop / R4 | 761 | 37.8 | +316 | +130 | 310 / 78 | 320 / 170 | 127 / +302 | 16.0% / 19.5% (Rs 16.3L) |
| none / ATR stop / R3 | 769 | 39.7 | +255 | +161 | 239 / 107 | 268 / 203 | 130 / +254 | 12.8% / 18.1% |
| near10 / ATR stop / R4 | 270 | 38.1 | +291 | +138 | 326 / 167 | 268 / 116 | 41 / +343 | 6.9% / 11.1% |
| ath3 / ATR stop / trailP | 187 | 39.0 | +199 | +79 | 138 / −44 | 242 / 170 | 27 / +275 | 4.4% / 6.0% |

- **The result is broad.** At none / ATR / R4, it is positive in 11 of 15 years
  (losing years: 2015, 2018, 2022, 2024) and spread over 198 stocks. Without its
  top 10 trades it still makes +254 bps. At 10 bps slippage it makes +305 bps.
- **Use the wider stop.** The ATR stop (median 5.5%) beats the bare
  signal-day low (median 2.4%, +35 to +83 bps) in every trend setting.
- **The filter makes it cleaner, not bigger.** near10 and ath3 keep the bps per
  trade and cut the drawdown to 6–11%. They also cut trades from about 760 to
  about 190–270, so the 1% book grows at only 4–7% a year. The book caps each
  position at 20% of equity.
- **Caveats.** It is the best of 28 screeners, so some of its lead is
  selection. Book DD is 19.5% at 1% risk. The universe is today's F&O list. It
  is the only scan here that is a short-term *reversal*, which matches the
  earlier finding that dips in uptrends carry the drift.

**The Ichimoku cloud crossover is steady but small.** It beats random by
+24 to +85 bps in almost every cell, over 1,600–5,400 trades. But the last 2
years are negative in every ath3 / near10 cell (−3 to −105 bps).

**A note on the short-term breakout.** The section above measured it in R.
In bps, with the signal-day-low stop and a trend filter, it still trails random
by 21–85 bps. Without the filter it roughly matches random (−1 to +26 bps), so
that verdict stands.

Verdict: most popular Chartink bullish screeners have no edge over a random
entry on the same stock in the same trend state, and the monthly ATH filter
does not rescue them. The morning star with an ATR-widened stop is the only
scan that beats random across settings, halves and years. It is a candidate to
paper trade with near10 or ath3 for lower drawdown, not a proven system.

## Morning star as 1-lot stock futures (2012–2026)

Script: [`run_morning_star_futures.py`](../../python/equity-chart-patterns/run_morning_star_futures.py).
Summary: [morning_star_futures_summary.md](../../results/equity-chart-patterns/morning_star_futures_summary.md).

- **Signal and exits:** the same as the screener study above, with 1 futures lot
  per trade. Cash prices stand in for futures.
- **Lot size:** a lot is the stock's Dec-26 lot × its latest close (median Rs 6.4L,
  range 2.8–12.6L), held constant in rupees. Today's lots on split-adjusted 2012
  prices would shrink the old lots, so this states every year in today's money.
- **Margin and costs:** margin is 20% of notional. Costs are futures statutory
  charges by STT era plus 5 bps slippage per side, plus a roll at every
  month-end a trade is held across.
- **Books:** A takes every trade. B uses Rs 10L with at most 3 open, first come
  first served. Drawdown is on the daily mark-to-market curve, and P/L is simple
  (always 1 lot).

| Config | Rs risk / trade (median) | A: trades / net / max DD / max open / peak margin | B (Rs 10L, 3 open): trades / net / per year / max DD |
|---|---:|---|---|
| none / ATR stop / R4 | 37k | 761 / Rs 179.5L / Rs 14.1L / 26 / Rs 37.1L | 303 / Rs 67.9L / 45.5% / Rs 6.3L |
| none / ATR stop / R3 | 37k | 769 / Rs 149.3L / Rs 12.5L / 26 / Rs 37.1L | 340 / Rs 59.3L / 39.8% / Rs 6.9L |
| none / signal-low stop / R4 | 16k | 749 / Rs 42.9L / Rs 14.5L / 22 / Rs 30.5L | 549 / Rs 41.3L / 27.7% / Rs 8.5L |
| near10 / ATR stop / R4 | 32k | 270 / Rs 59.3L / Rs 5.4L / 9 / Rs 12.8L | 211 / Rs 47.6L / 32.0% / Rs 4.4L |
| near10 / signal-low stop / R4 | 14k | 263 / Rs 15.7L / Rs 5.6L / 7 / Rs 9.5L | 251 / Rs 15.7L / 10.5% / Rs 5.4L |

- **Every config is profitable,** but the ATR-widened stop matters. The bare
  signal-low stop (about Rs 14–16k at risk) earns a quarter as much with similar
  drawdowns.
- **near10 / ATR / R4 is the cleaner book.** It never needs more than 9 lots
  open (Rs 12.8L margin). In B it has no losing year (2022 +8.5%, 2015 +4.8%)
  and a Rs 4.4L max drawdown. The unfiltered book earns more but loses −26.7%
  in 2018 (B) and has a Rs 14.1L drawdown in Mar 2020 (A).
- **Leverage.** In B, 3 lots are about Rs 19L of notional on Rs 10L, roughly 2×.
  That is why it shows +30–45% a year against the 1%-risk cash book's ~16%.
  The drawdown scales up with it: Rs 4.4–6.3L, or 44–63% of the Rs 10L.
- **Which signals B takes is luck.** Over 50 random same-day tie orders, B's
  net ranges from Rs 60.8L to 87.2L for none / ATR / R4, and Rs 43.8L to 52.0L
  for near10 / ATR / R4.
- **Caveats:** survivorship (today's F&O list), no futures basis, constant
  today's-rupee lots, and selection (morning star is the best of 28 screeners).

## Morning star futures: one lot at a time, and put hedges

Scripts: [`calibrate_atm_put_iv.py`](../../python/equity-chart-patterns/calibrate_atm_put_iv.py),
[`run_morning_star_futures_hedged.py`](../../python/equity-chart-patterns/run_morning_star_futures_hedged.py).
Summaries: [calibration](../../results/equity-chart-patterns/atm_put_iv_calibration_summary.md),
[hedged books](../../results/equity-chart-patterns/morning_star_futures_hedged_summary.md).

- **Put pricing.** There is no stock option data, so puts are Black-Scholes
  estimates. Real NIFTY ATM puts (2,248 day × expiry observations, 2020–2026)
  trade at a median IV of **1.15 × the prior 20-day realised vol**. The ratio
  holds across expiries (1.11–1.20) and years (1.03–1.24). Stock puts are priced
  at IV = 1.15 × the stock's own RV20, with 2% of premium slippage per side and
  STT, exchange and stamp charges.
- **Rolls.** Futures and puts now roll on the real monthly expiry (last
  Thursday, or Tuesday from Sep 2025), not at the calendar month-end. The
  unhedged numbers barely move.

near10 / ATR stop / R4 on Rs 10L, with drawdown on the daily mark-to-market curve:

| Hedge | Max open | Trades | Net | Simple / yr | Max DD | Losing years | Put premium paid / put P/L |
|---|---:|---:|---:|---:|---:|---:|---|
| none | 3 | 211 | Rs 47.6L | 32.0% | Rs 4.39L | 0 | — |
| none | 1 | 93 | Rs 23.4L | 15.7% | Rs 3.70L | 4 | — |
| ATM put + stop | 3 | 211 | Rs 19.5L | 13.1% | Rs 4.02L | 2 | Rs 99.0L / −Rs 24.4L |
| ATM put, no stop | 3 | 146 | Rs 18.4L | 12.3% | Rs 4.86L | 4 | Rs 109.9L / −Rs 27.4L |
| Put at the stop + stop | 3 | 211 | Rs 35.6L | 23.9% | Rs 3.73L | 1 | Rs 35.8L / −Rs 10.6L |
| ATM put + stop | 1 | 93 | Rs 10.7L | 7.2% | Rs 3.99L | 6 | Rs 46.5L / −Rs 10.9L |

- **One lot at a time halves the profit but barely cuts the drawdown**
  (Rs 3.70L vs 4.39L). The drawdown is a run of ordinary stop-outs. Losses are
  Rs 20–95k each at a 38% win rate, and a single lot sees the same runs.
  1 lot also skips 118 of the 211 trades, and it has 4 losing years against 0.
- **The ATM put does not pay for itself.** A month of ATM put costs about as
  much as the ATR stop distance (3–5% of the price). So it replaces the stop
  loss with a premium paid on *every* trade, winners included. The puts lose
  Rs 24–27L in the 3-lot book and leave the drawdown about the same. With
  cheap options (IV = 1.0 × RV) and zero slippage, ATM + stop still nets only
  Rs 33.8L, with a Rs 3.16L drawdown.
- **A put struck at the stop is the least bad hedge.** It pays only on gaps
  through the stop. It cuts the drawdown to Rs 3.73L for −Rs 12L of profit, a
  slightly better profit-to-drawdown ratio with cheap options (Rs 43.4L / 3.59L)
  and slightly worse at default pricing.
- **Capping rupee risk per trade does not help either.** Skipping trades whose
  1-lot risk exceeds Rs 35k leaves Rs 12.2L of profit with a Rs 3.80L drawdown,
  because the wide-stop trades carry the profit.
- **What controls drawdown %: capital per lot.** The rupee drawdown is about
  Rs 3.7–4.4L whatever the hedge or lot count. Running 3 lots on Rs 22L
  (DD ≈ 20%) gives ~14.6% simple a year. On Rs 17.6L (DD ≈ 25%) it gives
  ~18.2%. Both beat 1 lot on Rs 18.5L (DD ≈ 20%, ~8.5% a year).

## Morning star futures: what drives the drawdown, and which exits reduce it

Script: [`run_morning_star_futures_risk.py`](../../python/equity-chart-patterns/run_morning_star_futures_risk.py).
Summary: [morning_star_futures_risk_summary.md](../../results/equity-chart-patterns/morning_star_futures_risk_summary.md).

**Where the drawdown comes from.** In the 3-lot book, 115 normal stop-outs cost
Rs 40.2L and 10 gaps through the stop cost only Rs 3.4L. The drawdown is a run
of ordinary stops, about Rs 35k each at a 38% win rate, on 1 lot of about Rs 6.4L.
Each trade risks about 3.2% of Rs 10L, so a run of 10 losers is about a 32% fall.
Futures are not the cause by themselves. The cause is risk per trade relative
to capital.

The grid covers 128 combinations (near10, Rs 10L, 3 lots; drawdown on the daily
mark-to-market curve). Rows show Net / Max DD (net ÷ DD):

| Stop | R4 | R4 + breakeven at +1R | Breakeven, then chandelier 3 ATR | Chandelier 3 ATR |
|---|---|---|---|---|
| signal low (atr0) | 15.7L / 5.39L (2.9) | 11.3L / 6.22L (1.8) | 7.2L / 7.08L (1.0) | 18.3L / 6.08L (3.0) |
| low − 0.5 ATR | 29.3L / 3.89L (7.6) | 22.7L / 3.63L (6.3) | 14.6L / 5.93L (2.5) | 28.0L / 3.47L (8.1) |
| **low − 1 ATR** | 47.6L / 4.39L (10.8) | **54.9L / 3.38L (16.2)** | 43.9L / 3.26L (13.5) | 34.4L / 3.87L (8.9) |
| low − 1.5 ATR | 40.4L / 7.32L (5.5) | 49.0L / 5.00L (9.8) | 42.0L / 4.32L (9.7) | 34.1L / 4.68L (7.3) |
| low − 2 ATR | 47.3L / 8.28L (5.7) | 48.0L / 6.96L (6.9) | 44.9L / 7.59L (5.9) | 34.1L / 4.92L (6.9) |
| 3% fixed | 20.2L / 4.15L (4.9) | 10.8L / 4.85L (2.2) | 8.5L / 6.22L (1.4) | 26.4L / 4.82L (5.5) |
| 5% fixed | 31.8L / 5.74L (5.5) | 41.2L / 3.58L (11.5) | 31.6L / 4.11L (7.7) | 32.2L / 3.87L (8.3) |
| 7% fixed | 42.9L / 7.85L (5.5) | 43.9L / 6.12L (7.2) | 23.9L / 5.22L (4.6) | 31.3L / 4.88L (6.4) |

- **Tighter stops raise the drawdown.** The signal-day low and the 3% stop get
  hit by normal noise, so losing runs get longer. Drawdown rises to Rs 4–7L and
  profit falls by 60–80%. Wider stops (1.5–2 ATR) make each loss bigger.
  Low − 1 ATR is the best stop in every exit column.
- **Breakeven at +1R is the one change that helps.** Once the high reaches entry
  + 1R, the stop moves to entry, and the 4R target stays. With the 1-ATR stop:
  net Rs 54.9L (from 47.6L), drawdown Rs 3.38L (from 4.39L), and no losing year.
  Net ÷ DD is 8.6 and 9.2 in the two halves. It also improves the 1.5 ATR, 2 ATR,
  5% and 7% stops. With 2 lots it gives Rs 52.7L at a Rs 3.26L drawdown. The win
  rate drops to about 31%, because breakeven exits count as small losses after
  costs. That is why the "loss streak" reads 13: many of those are scratches.
- **Trailing stops cut profit more than drawdown.** The chandelier (2 or 3 ATR)
  and swing-low trails lower net ÷ DD against breakeven + R4.
- **The NIFTY 200-day filter is not worth it.** It lowers the drawdown to
  Rs 2.79L (2.70L with 2 lots), but it removes the trades taken in market dips.
  Those are the best trades: 44% win rate and Rs 36k average against 37% and
  Rs 18k above the 200-day. Profit drops by a third.
- **A floor remains.** The best combinations still draw down Rs 2.7–3.4L, which
  is 27–34% of Rs 10L. Getting to about 15–20% means about 1–1.5% risk per trade:
  Rs 17–22L per 2–3 lots, or cash equity sized by risk, as in the 1%-risk cash
  book above.

## The daily winners on 1-hour and 4-hour candles (Dec 2023 – Nov 2026)

Script: `python/equity-chart-patterns/run_patterns_timeframes.py`. Results:
`results/equity-chart-patterns/patterns_timeframes_{summary.md,grid.csv,trades.csv}`.

- Data: Yahoo hourly bars for 212 F&O stocks, 15 Dec 2023 – 27 Nov 2026 (about
  3 years). Yahoo keeps no older hourly data, so this is one market regime.
  Five recent listings had no hourly history. The bars are in
  `equity/data_1h_2y/` (local, unversioned).
- 4h bars (09:15–13:15 and 13:15–15:30) and 1d bars are resampled from the same
  hourly file, so all three timeframes cover the same window.
- Rules are those of the daily futures study:
  - same scans: morning star, bullish harami, Ichimoku cloud cross; first hit per 10 bars
  - near10 monthly filter or none
  - entry at the next bar's open
  - stop at the signal-bar low − K × ATR(14) of that timeframe (K = 0–2)
  - exits R2 / R3 / R4 / R4be / ch3 / be_ch3; time cap 60 bars (targets) or 120 (trails)
  - 1 futures lot, full costs, 5 bps slippage, rolls
  - books: every trade, Rs 10L with 3 lots, 1 lot
- Control: random bars of the same stock in the same trend state, with the same
  stop % and exit.

ATR-1 stop, near10 filter:

| Timeframe | Scan | Exit | Trades | Net bps | Edge vs random | H1 / H2 bps | 3 lots on 10L: net / DD | 1 lot: net / DD |
|---|---|---|---:|---:|---:|---|---|---|
| 1h | Morning star | R4be | 129 | +12 | +23 | −3 / +29 | 1.5L / 3.01L | 1.0L / 2.60L |
| 4h | Morning star | R4be | 87 | −2 | +41 | +92 / −68 | 2.4L / 2.72L | −0.5L / 2.98L |
| 1d | Morning star | R4 | 59 | +73 | +107 | +30 / +120 | 4.3L / 2.97L | 2.2L / 1.62L |
| 1h | Bullish harami | R4 | 114 | +294 | +273 | +387 / +24 | 3.9L / 4.07L | 1.5L / 2.31L |
| 4h | Bullish harami | R4be | 124 | +267 | +199 | +238 / +322 | 9.6L / 2.72L | 6.1L / 2.39L |
| 1d | Bullish harami | R4 | 140 | +145 | +204 | +227 / +29 | 8.3L / 5.91L | 2.5L / 3.38L |
| 1h | Ichimoku cross | R4 | 2,744 | +0 | −8 | +4 / −4 | 7.2L / 4.89L | 4.8L / 2.47L |
| 4h | Ichimoku cross | R4 | 951 | +62 | +56 | +113 / −0 | 21.3L / 4.68L | 5.8L / 2.66L |
| 1d | Ichimoku cross | R4 | 463 | +81 | +115 | +123 / +38 | 6.8L / 7.85L | 1.6L / 7.57L |

Robustness over the 30 stop × exit cells (5 stops × 6 exits) of each line:

| Line | Edge > 0 | Both halves > 0 | 3-lot book > 0 | Median edge |
|---|---:|---:|---:|---:|
| 1h morning star near10 / none | 18 / 30 | 0 / 22 | 8 / 29 | +4 / +23 |
| 4h morning star near10 / none | 28 / 22 | 9 / 0 | 25 / 13 | +48 / +16 |
| 1h bullish harami near10 / none | 30 / 30 | 10 / 25 | 13 / 15 | +172 / +101 |
| 4h bullish harami near10 / none | 30 / 29 | 27 / 27 | 30 / 25 | +169 / +131 |
| 4h Ichimoku near10 / none | 30 / 30 | 7 / 3 | 29 / 30 | +42 / +30 |
| 1d Ichimoku near10 / none | 29 / 30 | 22 / 30 | 23 / 20 | +46 / +39 |

- **The morning star does not carry to intraday bars.** It needs the middle candle
  to open and close below the previous close, which means a gap. Hourly and 4h bars
  rarely gap except at the overnight open, so the scan fires 87–129 times in
  3 years with near10. When it does fire, it has no stable edge (0–9 of 30 cells
  positive in both halves). Even the daily version is thin in this window
  (59 trades, Rs 4.3L in the 3-lot book).
- **The 4h bullish harami is the most consistent cell, but it is a crash-day trade.**
  The scan needs a 5% fall over five bars, then a green harami. Over 4h bars that is a
  sharp two-day drop. It beats random in 30 of 30 cells and both halves in 27. But the
  R4be book's Rs 21.4L (every trade) is concentrated:
  - 24 Mar 2026 (6 trades, +Rs 7.97L) and 14 Mar 2024 (5 trades, +Rs 5.19L) make 62% of it
  - the top 10 trades make Rs 17.2L
  - the other 114 trades make Rs 4.3L
  - 124 trades spread over 83 stocks and 77 days
  It is a "buy the market-wide flush in an uptrending stock" rule, and two flushes
  decide the result.
- **Ichimoku on 4h earns the most rupees, but its edge is gone in the second half**
  (H2 ≈ 0 bps). The 3-lot books are positive mainly because they fill early in each
  burst of signals. The daily Ichimoku without a filter is the steadiest (both halves
  positive in 30/30 cells, edge +39 bps). That reverses the 2012–2026 daily study,
  where its last 2 years were negative with a filter.
- **Costs bite harder on 1h.** An hourly ATR stop is only 0.6–1% of price, so the
  ~15 bps round-trip futures cost is 15–25% of the risk on every trade.

Verdict: moving to 1h or 4h candles does not improve the daily morning star; it
removes it. The 4h bullish harami and the daily Ichimoku cross are worth watching,
but 3 years of hourly data is too short to trust them, and the harami's profit rests
on two days. None of this replaces the daily morning-star futures rule.

## The same patterns on NIFTY / SENSEX, traded with index options (2020 – Jun 2026)

Script: `python/equity-chart-patterns/run_index_pattern_options.py`. Results:
`results/equity-chart-patterns/index_pattern_options_{summary.md,grid.csv,trades.csv}`.

- **Signals.** Morning star, bullish harami and Ichimoku cloud cross on 1h, 4h
  and 1d bars, resampled from the 5-minute index spot. The monthly near10 filter
  comes from the IDX daily files. NIFTY trades from Jan 2020 and SENSEX from
  Oct 2024, both to Jun 2026.
- **Entry.** At the signal bar's close. After 15:15 it moves to 09:20 the next
  day. The option fill is the 1-minute close known at that time.
- **Instruments.** Nearest expiry after the entry date:
  - long ATM call
  - short ATM put
  - short put at the spot stop
  - bull put spread: short ATM put, long put 200 points lower (NIFTY) or 600
    points lower (SENSEX)
- **Exits.** On the 5-minute spot: stop at the signal low − 0.5 or 1 ATR, an R4
  target, breakeven at +1R, or hold. Every trade exits at 15:15 on expiry day.
- **Size and costs.** Fixed NIFTY 65 and SENSEX 20 qty, full statutory costs,
  0.5 point slippage per order side, with 0 and 1 point also reported.
- **Control.** Random entries for the same instrument and exit.

**There are too few signals on an index.** Over 6.5 years of NIFTY:

| Signal | 1h | 4h | 1d |
|---|---:|---:|---:|
| Morning star | 7 | 9 | 4 |
| Bullish harami | 0 | 0 | 1 |
| Ichimoku cloud cross | 66 | 30 | 13 |

SENSEX has 0–11 signals per cell. The morning star needs gaps, and the harami
needs a 5% fall in five bars; an index rarely does either.

Ichimoku cross, near10, ATR-1 stop, hold to expiry (per 1 lot):

| Index / TF | Instrument | Trades | Win % | Avg net | Random avg | Total | Max DD | t-stat |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| NIFTY 1h | Buy ATM call | 54 | 24 | −759 | −530 | −Rs 41k | Rs 54k | −0.7 |
| NIFTY 1h | Sell ATM put | 54 | 44 | −393 | −82 | −Rs 21k | Rs 47k | −0.4 |
| NIFTY 1h | Bull put spread | 54 | 43 | −436 | −272 | −Rs 24k | Rs 34k | −0.8 |
| NIFTY 4h | Buy ATM call | 22 | 45 | +5,487 | −2,535 | +Rs 1.21L | Rs 37k | 1.7 |
| NIFTY 4h | Sell ATM put | 22 | 77 | +4,131 | −299 | +Rs 91k | Rs 22k | 2.7 |
| NIFTY 4h | Bull put spread | 22 | 73 | +1,629 | −672 | +Rs 36k | Rs 15k | 1.8 |
| NIFTY 1d | Sell ATM put | 10 | 80 | +1,849 | +2,141 | +Rs 18k | Rs 28k | — |
| SENSEX 1h | Sell ATM put | 10 | 20 | −2,738 | −2,738 | −Rs 27k | Rs 34k | — |
| SENSEX 4h | Sell ATM put | 7 | 86 | +3,785 | −2,456 | +Rs 26k | Rs 9k | 1.6 |

- **The exits barely matter.** The weekly expiry ends 18 of the 22 NIFTY 4h trades
  before the spot stop or target is reached. In effect the rule is "after a 4h
  Ichimoku cross, sell a weekly put and hold it to expiry".
- **The 4h result is promising but thin.** The short ATM put makes
  +Rs 4.1k a trade against a −Rs 0.3k random average, and both halves are positive
  (+4.7k / +3.9k). The trades are spread over 2020–2025 (3, 3, 1, 3, 5, 7 a year),
  and the result holds without the top three trades (Rs 54k). But:
  - 22 trades is about 3 a year
  - it is the best of about 100 cells with a usable sample
  - the same scan on 1h loses money with every instrument (54 trades)
- **Option buying is worse than selling for the same signal.** In the 4h cell the
  call's edge comes from three trades (Rs 1.08L of Rs 1.21L). On 1h the call loses
  the most.
- **NIFTY + SENSEX together** (4h Ichimoku, short ATM put): 29 trades,
  +Rs 1.17–1.33L, max DD Rs 17–22k for 1 lot each.

Verdict: these patterns are not a trading system on an index. They fire a handful
of times a year, and only the 4h Ichimoku cross has a sample large enough to read.
That line (sell the ATM weekly put, hold to expiry) is worth paper trading as a
filter or add-on to existing premium selling. It is not proven: 22 NIFTY trades
with t ≈ 2.7, chosen from many cells.
