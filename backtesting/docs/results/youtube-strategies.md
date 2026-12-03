# YouTube strategies

Strategies taken from YouTube videos. The rules come from the full transcript and the frames shown on screen.
Each one is tested as stated first, then with a few labelled variants. Runners are in
[`python/youtube-strategies/`](../../python/youtube-strategies/) and results in
[`results/youtube-strategies/`](../../results/youtube-strategies/).

---

## P R Sundar: long-dated NIFTY ratio spreads (Nov 2026)

**Video:** [P R Sundar, "Some OPTIONS Strategies"](https://www.youtube.com/watch?v=UUeXEgZIykk) (uploaded 2026-11-28, 26:07).
**Runners:** [`run_prsundar_long_dated_ratios.py`](../../python/youtube-strategies/run_prsundar_long_dated_ratios.py),
[`stress_prsundar_ratios_spot.py`](../../python/youtube-strategies/stress_prsundar_ratios_spot.py).
**Results:** [`results/youtube-strategies/prsundar-long-dated-ratios/`](../../results/youtube-strategies/prsundar-long-dated-ratios/).

### What the video shows

This is a discretionary paper portfolio, not a rule system. Entries come from the creator's
"bullish view". He says his adjustments are taught only in his paid workshop [13:59], and he
runs no stop loss ("a business has no stop loss" [13:20]).

| Position | Rules (timestamps) | Testable? |
|---|---|---|
| A. Put ladder "JANRATIO" | Entered 16-Nov-2026 on the 25-Jan-2027 monthly (~70 days, "premium and buffer are high" [05:28]). +1 lot 26000 PE @1039, −2 lots each of 25000 / 24000 / 23000 PE @514 / 236 / 113 [06:11–06:54]. No call side [07:37]. Adjusted on 25-Nov: closed the 23000s, sold 1x 24500 [08:19–09:42]. Claims +Rs 31.5k in 10 days, "7.4% on ~Rs 4L margin", max profit 26%, POP 87% [11:51–12:32]. | Yes, Nov 2024–May 2026 only |
| B. Synthetic long + double call | 25-Nov-2026, Jan-2027 monthly (~61 days): +25000 CE, −25000 PE, −2 lots 26000 CE [17:32–18:11]. Mirror when bearish [18:11]. Claimed breakevens 24,700–27,200 [18:11]. | Yes, same window |
| C. June ratio | ~7 months out: +25500 CE, −27000 CE, −2x 28500 CE, −2x 24000 PE [19:41] | No: almost no contracts are listed 200+ days early in our data |

### Mechanical translation

- **Expiry:** NIFTY monthly, the last expiry folder of each month. **Entry:** 70 days (A) or 61 days (B) before expiry, at 10:30, at the close of the last bar before 10:30.
- **ATM:** the 500-multiple nearest the parity forward (the 100-pt strike with the smallest |CE−PE|, F = K + CE − PE). The video's 26000 was the forward ATM at spot 25,852.
- **A:** +1 ATM PE; −2 each at ATM−1000/−2000/−3000. **B:** +1 CE and −1 PE at ATM−1000; −2 CE at ATM.
- **Exit:** hold to expiry and close at the last bar before 15:25. No stop and no adjustments, because his adjustments are not disclosed.
- **Size:** lot size is set by expiry date (75 in 2025, 65 from 2026).
- **Costs:** statutory model (Rs 20/order, exchange, SEBI, STT by era, stamp, GST) plus 0.5 pt slippage per fill.
- **Capital:** book CAGR on **Rs 12L**, because about three cycles overlap at roughly Rs 4L each. Rs 4L is the creator's own margin figure for A, and he also says ~Rs 1.1L per short lot [09:42], so real SPAN margin is probably higher. Max drawdown is measured on the **daily mark-to-market** book.

### Data limits (read before the numbers)

- **2020–2024 NIFTY monthlies only exist from about a week before expiry** in our data. A 60–70-day entry is possible only for expiries from Jan 2025.
- Options data ends 2026-06-16, and Mar 2026 has no early contracts. The holdable window is therefore **Jan 2025–May 2026 expiries, at most 16 cycles**, with no crash and no 2020–22 era.
- **The ATM−3000 strike is often missing from our files** (e.g. no 23000 PE for Jan 2026, and no 1000-multiples at all for Dec 2025). The strict as-stated run needs every leg to have a real price, which leaves only 6 cycles. The `--missing-leg bs` variant prices a missing leg with Black-76 at the IV of the nearest real strike of the same type: 13 legs over 15 cycles, mostly the far −3000 put, plus the ATM long put on Apr 2026. Its prices are approximate; skew is ignored.

### Results (as stated, 0.5 pt slippage, statutory costs)

| Run | Cycles | Period | Net P/L | CAGR on Rs 12L | Max DD (daily MTM) | Win rate | Worst cycle | Avg / cycle on Rs 4L |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| A put ladder, real prices only | 6 | Mar 2025 – Dec 2025 | Rs 1,84,196 | 20.08% | Rs 97,335 | 6/6 | +Rs 1,468 | 7.67% |
| A put ladder, Black-76 for missing legs | 15 | Nov 2024 – May 2026 | Rs 4,48,412 | 23.42% | **Rs 7,54,254** | 13/15 | −Rs 1,427 | 7.47% |
| B synthetic + 2 short calls | 15 | Dec 2024 – May 2026 | Rs 1,23,281 | 6.84% | Rs 2,25,552 | 7/15 | −Rs 35,293 | 2.05% |

Year split (net): ladder with Black-76: 2025 Rs 2.88L (9/11 winning), 2026 Rs 1.60L (4/4). Synthetic: 2025 Rs 1.14L, 2026 Rs 9k (1/4).

**Slippage sweep** (0 / 0.25 / 0.5 pt per fill). Costs are tiny for four orders a month: about Rs 5–6k over the whole run.

| Run | 0 pt | 0.25 pt | 0.5 pt |
|---|---:|---:|---:|
| A, real prices only | Rs 1,87,243 | Rs 1,85,714 | Rs 1,84,196 |
| A, Black-76 legs | Rs 4,55,846 | Rs 4,52,114 | Rs 4,48,412 |
| B | Rs 1,27,444 | Rs 1,25,345 | Rs 1,23,281 |

### Variants (labelled, not fitted)

| Variant | Cycles | Net P/L | CAGR on Rs 12L | Max DD | Note |
|---|---:|---:|---:|---:|---|
| A + exit at 50% of max profit ("assume half the max profit" [19:01]) | 15 | Rs 4,55,572 | 24.67% | Rs 7,54,254 | 7 early exits; the drawdown does not change, because the Mar-2026 drop hit before any target |
| A + trend filter (prior close > 50-day SMA, else skip) | 8 | Rs 3,38,064 | 33.59% | Rs 44,076 | Skipped the Feb–Mar 2026 entries that fell into the drop. Only 8 cycles, and this is hindsight-friendly |
| B + 50% target | 15 | Rs 2,27,147 | 12.82% | Rs 1,76,145 | |
| B + trend switch (bearish mirror below the SMA) | 15 | Rs 2,00,439 | 11.01% | Rs 1,47,322 | |

### Where the drawdown comes from

The Apr-2026 ladder was entered on 17-Feb-2026 with the forward at 26,035. NIFTY closed at 22,493 on 23-Mar-2026 (−13.5%), and the May-2026 ladder had been opened into the fall on 17-Mar. The two open ladders took the book from +Rs 3.95L to −Rs 3.60L (30-Mar), a Rs 7.54L swing on a Rs 12L base. Both recovered by expiry; the Apr ladder ended +Rs 4,287. In practice, a margin call or the creator's adjustments would probably have closed them near the low.

### Spot-path stress (every 70-day window since 2019)

[`prsundar_spot_stress_summary.md`](../../results/youtube-strategies/prsundar-long-dated-ratios/prsundar_spot_stress_summary.md)
uses the expiry payoff only: strike steps of 4.17% of spot, the backtest's average credit, 1 lot of 65 at NIFTY 25,000, and no costs or adjustments.

| Shape | Windows losing | Worst (Rs, 1 position) | 2020 windows losing | Mean 2020 payoff |
|---|---:|---:|---:|---:|
| A put ladder | 5.0% | −Rs 22.7L (13-Jan → 23-Mar-2020, −38%) | 20.2% | −Rs 2.27L |
| B synthetic + 2 calls | 54.2% | −Rs 5.5L (same window) | 92.1% | −Rs 1.73L |

Below ATM−3000 the ladder is net short 5 lots, so its loss is 5 × lot per point. A 2020-style fall costs about Rs 23L per position, and three overlap. In 2022 a −13.8% window cost Rs 3.1L per position. The 5% of losing windows hold almost all of the risk.

### Verdict

- **The put ladder makes small, steady wins until a 12%+ fall inside its 70 days, which our premium sample barely contains.** Its +7.5% per cycle on an assumed Rs 4L margin agrees with the creator's "7.4% in 10 days" only as an end-of-cycle figure. The test covers 6–15 cycles from one mostly rising 18-month window. It was not tested in 2020–22 (the data does not exist), and the spot stress shows a single 2020-style window erasing many years of gains.
- **The synthetic + double call is close to a coin flip** (7/15 wins, +Rs 1.23L, Rs 2.26L drawdown). It loses on both sharp rallies and falls, and 54% of spot windows end in a loss.
- The creator's results depend on **undisclosed adjustments and discretionary timing**. Neither can be tested, so this measures the shapes, not his trading.
- Compared with repo baselines: the 09:20 expiry straddle live plan made 9.6% CAGR with a Rs 27.8k drawdown on Rs 2.5L, over 2020–2026 including the high-VIX era. The ladder's 20–23% comes from 15 cycles with a Rs 7.5L mark-to-market drawdown on Rs 12L. **Too few cycles and a missing crash era; do not size it from these numbers.**

---

## Kundan: Blaze Butterfly, zero-adjustment NIFTY put fly (Dec 2026)

**Video:** [Sourabh Sisodiya with Kundan, "The Zero-Adjustment Options Strategy Explained | Strategy + Backtest Results"](https://www.youtube.com/watch?v=B0wkNECz3K8) (uploaded 2026-09-24, 1:06:48).
**Runner:** [`run_blaze_butterfly.py`](../../python/youtube-strategies/run_blaze_butterfly.py).
**Results:** [`results/youtube-strategies/blaze-butterfly/`](../../results/youtube-strategies/blaze-butterfly/).

The video has no captions. The strategy segment (12:45–30:15, per the chapters) was transcribed with Whisper
(Hindi → English), and the rules were read off the slide at 13:50 and the StockMock screens that follow.
The rest of the podcast (psychology, the guest's background) was not transcribed.

### Rules as stated

| Item | Rule (timestamp) |
|---|---|
| Instrument / expiry | NIFTY puts. On Monday, skip tomorrow's Tuesday expiry and trade the next one, 8 DTE ("bi-weekly") [13:41–13:53] |
| Entry | Monday 15:16 [slide, 13:58]. He says the closing spike now makes a later entry better, but his backtests use 15:16 |
| Strikes | ATM is spot rounded to 50; a 50-strike is replaced by the 100-strike below it [15:31, 18:52]. Buy 1 PE at ATM−200, sell 2 at ATM−400, buy 1 at ATM−800 [15:20–16:04] |
| Credit filter | Net credit ≤ 0.6% of margin. If it is higher, move all legs one strike further OTM, keeping the spacing [19:26–20:37]. Net debit ≤ 0.7% of margin [14:50] |
| Exits | Target +1% and stop −1% of deployed margin on combined MTM [14:31]. Hold at most 5 days and exit by Friday [13:32, 17:10]. No adjustments |
| Size | About Rs 10L: 13 lots at about Rs 75k margin per fly [21:44] |
| Not yet a rule | Skip budget, state-election and big-bank-results weeks [16:45] |

The creator showed no backtest statistics in this segment. His claims are "profit in 4 of 5 market scenarios" [16:37]
and about −3% of margin if the market gaps down 2% [29:37].

**Strike selection matches the video exactly.** On the three weeks shown on screen, our selection and fills reproduce StockMock's:

| Week | Video | This backtest |
|---|---|---|
| 20-Apr-2026 | 24100/23900/23500 gives 1.3% credit, shifted to 23800/23600/23200 @ 114.8 / 80 / 37.9; target hit Thu 10:50 | 23800/23600/23200 @ 114.9 / 80 / 37.9; target hit Thu 10:40 |
| 27-Apr-2026 | 23900/23700/23300 @ 151.6 / 97.2 / 36.8, 0.4% credit | same strikes @ 151.6 / 97.2 / 36.5 |
| 1-Jun-2026 | 23200/23000/22600 @ 113 / 66.5 / 21.2 | same strikes @ 112.95 / 66.3 / 21.2 (not traded: options data ends 3-Jun) |

### Assumptions

- **Margin model:** no SPAN engine is available. StockMock showed Rs 75k–84k per fly, which is 4.75–5.55% of spot × lot, so the default is `--margin-pct 5.2`. That makes the target and stop about 0.052% of spot per share, roughly ±12.7 points per fly at 24,400.
- **Debit above 0.7%:** the video does not show what to do. On the data, the debit only shrinks when the whole fly moves further OTM; moving it closer makes the debit larger. So a debit breach also shifts the fly OTM, like the credit rule. `--debit-action skip` is a variant.
- **Fills and stops:** decisions use the 15:15 one-minute closes; fills are at the 15:16 opens. Spot is the close of the 15:10 five-minute bar. The target and stop are checked on every one-minute close and filled at the next minute's opens; a gap fills at 09:16. The time exit is Friday 15:20.
- **Jan–Aug 2025 (Thursday expiries):** "skip the nearest expiry" means Monday into the following week's Thursday, 10 DTE.
- No event filter is applied.
- **Costs:** statutory model (Rs 20/order, exchange, SEBI, STT by era, stamp, GST) plus slippage per fill on all four legs. **Capital:** Rs 10L, lots = floor(10L / margin per fly), averaging 10–13.

### Data limits

Monday entries into the following week's expiry exist in our data only from **Jan 2025**; before that a weekly contract starts the day after the previous expiry. Options data ends 16-Jun-2026, and the Mar 31–Apr 21 2026 expiries are missing. The as-stated window is therefore **Jan 2025–Jun 2026: 73 Mondays, 62 traded**. The 11 skips are 4 data gaps, 3 trades cut off by the data end, and 4 missing strikes or quotes. Only **31 trades fall in the Tuesday-expiry era**, which is the exact 8-DTE setup.

### Results (as stated, statutory costs)

| Run | Trades | Net P/L @ 0 / 0.25 / 0.5 pt | CAGR on Rs 10L @ 0.25 | Max DD @ 0.25 (closed trades) | Win rate @ 0.25 | Worst year @ 0.25 |
|---|---:|---|---:|---:|---:|---|
| **As stated, Jan 2025–Jun 2026** | 62 | Rs 1,70,833 / **Rs 78,450** / −Rs 13,933 | 5.44% | Rs 41,987 | 62.9% | 2025 +Rs 39k (2026 +Rs 39k) |
| Tuesday-expiry era only (Sep 2025–Jun 2026, 8 DTE) | 31 | Rs 56,690 / Rs 11,834 / −Rs 33,022 | 1.53% | Rs 41,987 | 51.6% | Sep–Dec 2025 −Rs 27.5k |

At 0.25 pt: exits were 30 targets, 7 stops and 25 time exits. The longest losing run was 6. The worst trade was −Rs 27,901 on 9-Jun-2025: the 13-Jun Israel–Iran gap-down pushed it through the Rs 9.8k stop, and it filled at 09:16. Gross P/L was Rs 1.98L. **Costs took Rs 27.5k; slippage took Rs 92k at 0.25 pt and Rs 1.85L at 0.5 pt.** Every trade has 8 fills, and the whole target is only about 13 points per fly, so 0.5 pt per fill eats about 30% of a winning trade.

### Variants (labelled, not fitted; 0.25 pt unless noted)

| Variant | Trades | Net P/L | Max DD | Note |
|---|---:|---:|---:|---|
| Costs and slippage off | 62 | Rs 1,98,412 (13.53% CAGR) | Rs 31,725 | The frictionless ceiling; closest to what a StockMock run reports |
| Debit > 0.7% skips the week instead of shifting | 52 | Rs 74,249 | Rs 40,455 | Almost identical |
| No credit/debit filter (always 200/400/800 OTM) | 65 | Rs 38,188 | Rs 84,368 | **The filter matters:** without it, profit halves and drawdown doubles (0.5 pt: −Rs 58,962) |
| Margin 4.75% / 5.55% (tighter / looser ±1%) | 62 / 62 | Rs 61,456 / Rs 64,323 | Rs 42,697 / Rs 41,421 | Not sensitive to the margin guess |
| **2020–24 proxy:** Friday 15:16 into the next Thursday (6 DTE), exit Wed 15:20 | 229 | 0 pt Rs 1,68,406 / 0.25 pt −Rs 3,56,258 / 0.5 pt −Rs 8,80,926 | Rs 77k (0 pt) / Rs 4.33L (0.25 pt) | Not the video's setup: shorter DTE, and in 187 of 229 weeks the filter pushed the fly far OTM, where 0.25 pt is a large share of the premium. Even frictionless, the win rate is 37.6% and 2023 lost money |

### Verdict

- **The rules are clear and the strike selection reproduces the creator's own screens almost exactly**, so this tests his strategy, not a guess at it.
- **The edge before costs is real but small:** about +Rs 2L gross over 62 weeks on Rs 10L (13.5% CAGR, before any friction). Fill quality decides the result. At a realistic 0.25 pt per fill it is +Rs 78k (5.4% CAGR) with a Rs 42k drawdown, and at 0.5 pt it is flat. The edge comes from Jan–Aug 2025 (Thursday expiries, 10 DTE). In the exact 8-DTE Tuesday era, it made Rs 12k at 0.25 pt over 31 trades.
- **The credit/debit filter is the useful part.** Moving the fly further OTM when premiums are rich halves the drawdown compared with fixed strikes.
- **The ±1% stop is not a hard cap.** A gap blew through it once, at 2.8× the stop (−Rs 27.9k). His "−3% on a 2% gap" [29:37] is consistent with that.
- **The sample is short:** 18 months and no high-VIX era, so it is in-sample. The 2020–24 Friday proxy is a different trade at 6 DTE, and it loses once any slippage is charged.
- **Compared with repo baselines:** the 09:20 expiry-day straddle live plan made 9.6% CAGR with a Rs 27.8k drawdown on Rs 2.5L over 2020–2026. The Blaze Butterfly's 5.4% on Rs 10L over 18 months is weaker on capital. It also needs 8 fills across 3 strikes for every trade. **Not worth trading on these numbers unless you can fill all 4 legs within about 0.1 pt of the last traded price.**
