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
