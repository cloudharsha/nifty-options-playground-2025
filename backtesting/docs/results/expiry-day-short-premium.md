# Expiry-Day Short Premium

Straddles and strangles sold at 09:20 on weekly expiry day and closed at 15:20,
with an **independent per-leg stop**: a leg is bought back once it has lost a set
percentage of its premium, and the other leg keeps running. Entry premiums must be
within 20% of each other or the strike is shifted to find a balanced pair.

Two things settled here: **sell the straddle, not the strangles**, and **stop at a
80–90% loss, not 50%** — see the [stop-loss sweep](#the-stop-loss-sweep--50-is-too-tight-for-everything).

- Scripts: [`backtesting/python/expiry-day-short-premium/`](../../python/expiry-day-short-premium/)
- Results: [`backtesting/results/expiry-day-short-premium/`](../../results/expiry-day-short-premium/)

Back to the [backtesting index](../../README.md).

Capital Base is what the strategy actually needs, not a fixed reference - read the
[index notes](../../README.md#reading-the-numbers) before comparing rows across families.

All rows in the table below are ~300 quantity on the same 334 expiry days, so the
peak margin is effectively identical (Rs 11.1L) and the columns are directly
comparable. The [premium-band strangle](#premium-band-strangle--selling-rs-510-at-1000-one-lot)
further down is **one lot** on Rs 2.56L, and is not comparable to these rows.
The user's **live plan** (1 lot NIFTY + SENSEX on one Rs 2.5L base) has its own
section: [Live plan at one lot](#live-plan-at-one-lot--nifty-65--sensex-20-on-rs-25l).

| Status | Period | Test | Result | Capital Base | Net P/L | CAGR / Return | Max DD | Summary | Remarks |
|---|---|---|---:|---:|---:|---:|---:|---|---|
| Current | 2020–2026 | Expiry-Day ATM Straddle — **90% per-leg SL**, strict 20% balance filter | Profit | Rs 11.07L | Rs 7,96,202 | 8.75% CAGR | Rs 60,536 | [Summary](../../results/expiry-day-short-premium/expiry_day_straddle_strangle_2020_2026_sl190_bal20_srch5_summary.md) | **Best risk-adjusted.** 145 days, ret/DD 13.2. See the [stop-loss sweep](#the-stop-loss-sweep--50-is-too-tight-for-everything) |
| Current | 2020–2026 | Expiry-Day ATM Straddle — **80% per-leg SL**, balance fallback (never skips) | Profit | Rs 11.07L | Rs 8,47,574 | 9.20% CAGR | Rs 73,667 | [Summary](../../results/expiry-day-short-premium/expiry_day_straddle_strangle_2020_2026_sl180_bal20_srch5_fb_summary.md) | Best ret/DD on the full 331-day sample (11.5) |
| Current | 2020–2026 | Expiry-Day ATM Straddle — 150% per-leg SL, balance filter with fallback (never skips) | Profit | Rs 11.07L | Rs 8,94,850 | 9.62% CAGR | Rs 1,17,680 | [Summary](../../results/expiry-day-short-premium/expiry_day_straddle_strangle_2020_2026_sl150_bal20_srch5_fb_summary.md) | **Best of the family.** 331 of 334 expiry days, win 73.4%, PF 1.68. 2023 was a loss (−Rs 41,455) |
| Current | 2024-10–2026-04 | **SENSEX** Expiry-Day ATM Straddle — same rules (150% per-leg SL, fallback), 100 qty, 100-pt strikes | Profit | Rs 11.15L | Rs 2,34,135 | 11.84% CAGR | Rs 86,185 | [Summary](../../results/expiry-day-short-premium/expiry_day_straddle_strangle_sensex_2024_2026_sl150_bal20_srch5_fb_summary.md) | Only 76 trades. Rs 1.41L of it came from the first 12 (late 2024); 2025 made Rs 0.95L and 2026 −Rs 2,431. PF 1.41 vs NIFTY's 1.68; both legs stopped 32% of the time vs 23%. NIFTY on the same window made Rs 3.32L, DD Rs 64,176. Weekly P/L correlation with NIFTY is −0.26, so the two together had Rs 5.66L and a DD of Rs 98,672. Slippage 0.25/0.5/1.0 pt: Rs 2.42L/2.34L/2.19L. Script: `run_expiry_day_straddle_strangle_sensex_2024_2026.py` |
| Current | 2020–2026 | Expiry-Day ATM Straddle — **entry-time × profit-target × VIX sweep** (entries 09:20–14:30; targets 20–80% of premium, per-leg resting limit or combined basket; target per VIX band fitted walk-forward) | Mixed | Rs 11.07L | 12:00 entry: Rs 5,57,197 | — | 12:00: Rs 67,138 | [NIFTY](../../results/expiry-day-short-premium/expiry_day_entry_target_sweep_nifty_2020_2026_summary.md) · [SENSEX](../../results/expiry-day-short-premium/expiry_day_entry_target_sweep_sensex_2024_2026_summary.md) | **Targets hurt.** Every per-leg target loses money vs no target (09:20: 20% target −Rs 2.84L, 80% +Rs 5.84L vs Rs 8.95L none) because the edge is the surviving leg decaying to ~0 while the other is stopped. A combined target gives up less but still trails. A VIX-banded target chosen walk-forward never beat no target. **Later entries:** 13:00+ earn far less on NIFTY (13:00 Rs 2.61L, 14:00 Rs 0.62L). 12:00 is the one interesting cell: Rs 5.57L with DD Rs 67,138 (P/DD 8.3 vs 7.6 at 09:20) and positive every year 2020–26, incl. 2023 when 09:20 lost. SENSEX 12:00 also best (Rs 2.92L, DD Rs 35,052, 76 trades). Picked from a 7-entry grid, so in-sample |
| Current | 2020–2026 | Expiry-Day ATM Straddle — 150% per-leg SL, strict 20% balance filter | Profit | Rs 11.07L | Rs 7,27,339 | 8.14% CAGR | Rs 75,388 | [Summary](../../results/expiry-day-short-premium/expiry_day_straddle_strangle_2020_2026_sl150_bal20_srch5_summary.md) | **Only 145 of 334 days traded** — on expiry day the ATM strike is already the most balanced pair, so shifting the centre cannot rescue an unbalanced open. Lower drawdown, less than half the sample |
| Current | 2020–2026 | Expiry-Day OTM 100 Strangle — 150% per-leg SL, legs balanced independently | Profit | Rs 11.09L | Rs 5,20,268 | 6.14% CAGR | Rs 59,805 | [Summary](../../results/expiry-day-short-premium/expiry_day_straddle_strangle_2020_2026_sl150_bal20_legs_srch5_summary.md) | 330 days; moving CE and PE strikes separately removes almost every skip |
| Current | 2020–2026 | Expiry-Day OTM 100 Strangle — 150% per-leg SL, centre-shift balance with fallback | Profit | Rs 11.09L | Rs 5,17,802 | 6.12% CAGR | Rs 49,800 | [Summary](../../results/expiry-day-short-premium/expiry_day_straddle_strangle_2020_2026_sl150_bal20_srch5_fb_summary.md) | Same result as balancing the legs independently — for a 100-wide strangle the two methods converge |
| Current | 2020–2026 | Expiry-Day OTM 200 Strangle — 150% per-leg SL, centre-shift balance with fallback | Profit | Rs 11.12L | Rs 1,29,766 | 1.73% CAGR | Rs 30,345 | [Summary](../../results/expiry-day-short-premium/expiry_day_straddle_strangle_2020_2026_sl150_bal20_srch5_fb_summary.md) | Win rate falls to 51.1%; the 150% stop is only ~4 points away at this width |
| Current | 2020–2026 | Expiry-Day OTM 300 Strangle — 150% per-leg SL, centre-shift balance with fallback | Profit | Rs 11.14L | Rs 26,116 | 0.36% CAGR | Rs 34,852 | [Summary](../../results/expiry-day-short-premium/expiry_day_straddle_strangle_2020_2026_sl150_bal20_srch5_fb_summary.md) | **Effectively dead.** Win 36.3%, stop sits 2 points from entry, costs eat 16.6% of premium collected |

## Which structure to sell

**Sell the straddle, not the strangles.** Returns decay monotonically as the
strikes move out, and the decay is steep:

| Variant | Net P/L | CAGR | Win rate | Profit factor |
|---|---:|---:|---:|---:|
| Straddle (ATM) | Rs 8,94,850 | **9.62%** | 73.4% | 1.68 |
| Strangle OTM 100 | Rs 5,17,802 | 6.12% | 66.2% | 1.93 |
| Strangle OTM 200 | Rs 1,29,766 | 1.73% | 51.1% | 1.48 |
| Strangle OTM 300 | Rs 26,116 | 0.36% | 36.3% | 1.17 |

*(figures in this section are at the original 50%-loss stop, so the widths are
compared on equal terms; the [sweep below](#the-stop-loss-sweep--50-is-too-tight-for-everything)
shows every width improves with a wider stop, and the ranking does not change.)*

**The reason is the stop, not the strikes.** A proportional stop is, on a cheap
option, an absolute distance measured in noise:

| Variant | Avg premium collected | Stop distance per leg | Costs as % of premium |
|---|---:|---:|---:|
| Straddle | 106.2 pts | **26.5 pts** | 1.3% |
| OTM 100 | 40.5 pts | 10.1 pts | 3.3% |
| OTM 200 | 16.5 pts | 4.1 pts | 8.1% |
| OTM 300 | 8.0 pts | **2.0 pts** | **16.6%** |

At OTM 300 the stop sits two points from entry. NIFTY crosses two points
constantly, and two points is inside a realistic bid-ask on a far option, so the
backtest's fills there are optimistic on top of everything else. Costs then take
a sixth of the premium before the trade starts.

If you want to sell strangles on expiry day, the stop has to be defined in
points or in premium terms, not as a percentage of a small number.

## The stop-loss sweep — 50% is too tight for everything

The 150% stop (a 50% loss on the leg) was the starting specification. Sweeping it
from a 50% to a 100% loss, across all four widths and **both** sample definitions,
shows 50% is the worst or near-worst setting for every strangle and leaves the
straddle carrying unnecessary drawdown.

Two samples are reported because 145 days is thin for choosing between adjacent
stop levels. A setting is only called robust if it ranks top-3 on
return-per-drawdown in **both**.

### Straddle

| SL loss | Strict net | Strict ret/DD | Full net | Full ret/DD | Verdict |
|---|---:|---:|---:|---:|---|
| 50% | Rs 7,27,339 | 9.6 | **Rs 8,94,850** | 7.6 | highest raw net, worst drawdown |
| 60% | Rs 7,18,596 | 11.0 | Rs 7,69,434 | 5.8 | |
| 70% | Rs 7,36,349 | **13.0** | Rs 7,81,936 | 6.1 | strict only — does not survive |
| **80%** | Rs 7,55,862 | 12.4 | Rs 8,47,574 | **11.5** | **robust** |
| **90%** | **Rs 7,96,202** | **13.2** | Rs 8,55,210 | 10.6 | **robust** |
| 100% | Rs 6,63,966 | 9.5 | Rs 8,23,196 | 8.6 | |

**80–90% is the answer.** 70% looks excellent on the filtered sample (ret/DD 13.0,
second best) and falls to fifth on the full sample — a good illustration of why a
single sample is not enough to pick a parameter.

The honest wrinkle: on the full sample the original 50% earns the **most money**
(Rs 8,94,850) — but on Rs 1,17,680 of drawdown against Rs 73,667 at 80%. About 5%
more profit for about 60% more drawdown. That is a trade, not an error.

### Strangles

Full-sample net P/L:

| Width | 50% | 70% | 80% | 90% | 100% | Robust optimum |
|---|---:|---:|---:|---:|---:|---|
| Strangle 100 | Rs 5,17,802 | Rs 5,98,907 | **Rs 6,25,094** | Rs 5,44,245 | Rs 6,17,756 | **70–80%** |
| Strangle 200 | Rs 1,29,766 | Rs 2,69,706 | **Rs 3,26,144** | Rs 3,01,113 | Rs 3,38,905 | **60–80%** |
| Strangle 300 | Rs 26,116 | Rs 89,619 | Rs 1,14,461 | Rs 1,46,075 | **Rs 1,52,313** | **80–100%** |

Strangle 200 nearly triples and strangle 300 rises almost sixfold simply by
widening the stop. 50% is last for all three in both samples.

**The further out the strike, the wider the stop has to be** — the same mechanism
as the width comparison above. A percentage stop on a cheap option is a tiny
absolute distance, so far strikes get whipsawed out of positions that would have
expired worthless. Widening the stop does not make the strangles competitive with
the straddle; it stops them bleeding.

### It does not change which structure to trade

The straddle beats every strangle at every stop level. Best straddle 9.60% CAGR
against best strangle-100 at 7.16%.

## The balance filter is the binding constraint

On expiry day the strike nearest spot is **already** the most balanced pair
available, so shifting the centre by 50 points can only make the ratio worse.
Where spot opens far from a 50-point strike, the intrinsic value of the ITM leg
dominates and no centre passes a 20% test.

Example — 2025-01-16, spot 23335.50, ATM 23350:

| Centre | CE | PE | min/max |
|---:|---:|---:|---:|
| **23350** | 29.75 | 54.35 | **0.55** |
| 23300 | 53.30 | 28.00 | 0.53 |
| 23400 | 18.50 | 95.00 | 0.19 |
| 23250 | 88.90 | 15.10 | 0.17 |

The ATM is the best on offer and it still fails a 20% test. Applied strictly,
the filter skips **189 of 334 expiry days**.

Three ways to handle it, all tested:

| Handling | Days traded | Straddle CAGR | Max DD |
|---|---:|---:|---:|
| Strict — skip unbalanced days | 145 | 8.14% | Rs 75,388 |
| Fallback — take the best pair anyway | 331 | **9.62%** | Rs 1,17,680 |
| Independent legs (strangles only) | 330 | n/a | n/a |

Skipping does buy a materially lower drawdown (Rs 75,388 vs Rs 1,17,680) but
halves the sample and lowers the return. For strangles, balancing the two legs
independently removes nearly every skip — but for the 100-wide strangle it lands
in the same place as the fallback, so it is not doing much work.

## Retest of the 80% straddle — fills, balance and CE vs PE

The 80% per-leg stop, fallback row (Rs 8,47,574, 9.2% CAGR, Rs 73,667 drawdown) was
rebuilt from the raw option and spot files with separately written code. It matches
the committed day-wise file on **all 334 expiry days with zero difference**: same
strikes, same exits, same net. No lookahead was found in the script: entry is the
09:20 open, stops trigger on later 1-minute highs, exit is the 15:20 open.

Data checks on the 331 traded days:

- CE − PE against spot − strike at 09:20 is off by a median of −2.9 points, so the
  spot and option timestamps line up. 44 days are off by more than 15 points, mostly
  March–April 2020.
- 7 of 662 legs have missing minute bars and 2 legs exit on the last bar before
  15:20. Three 2026 expiry days (05-05, 05-12, 06-09) are skipped because the data
  has no bars for the expiry day itself.
- No stop triggers on the entry bar. 5 stops are gaps, all filled within 1% of the stop.

### The result depends on how the stop fills

The backtest fills a triggered stop at the stop price plus 0.50 pt slippage. The
1-minute bar that triggers a stop trades a median 3.8% beyond it (12.5% at the 90th
percentile). Same days, same strikes, different fill assumptions:

| Fill assumption | Net P/L | CAGR | Max DD | Losing years |
|---|---:|---:|---:|---|
| At the stop price, 0.50 pt slippage (as reported) | Rs 8,47,574 | 9.21% | Rs 73,667 | none |
| Slippage 1.00 pt per order | Rs 6,48,124 | 7.40% | Rs 80,704 | none |
| Worse of stop price and trigger-bar close | Rs 6,32,903 | 7.26% | Rs 1,08,139 | 2025 |
| Trigger-bar high (worst possible) | Rs 3,73,148 | 4.60% | Rs 1,57,517 | 2020, 2025 |
| Trigger-bar high and 1.00 pt slippage | Rs 1,73,698 | 2.28% | Rs 1,87,090 | 2020, 2021, 2025 |

It stays profitable under every assumption, but the reported row is the optimistic
end. Statutory charges (STT, exchange fees, GST) are not modelled; at about
Rs 150 more per day they take roughly Rs 50,000 off the total.

### Balance at entry was not enforced in the fallback rows

The filter asks for the cheaper leg to be at least 80% of the dearer one. The
fallback takes the best available pair when nothing passes, which is 186 of 331 days:

| Cheaper leg as % of dearer | Days | Net P/L | Avg/day | Win |
|---|---:|---:|---:|---:|
| 80–100% | 145 | Rs 7,55,862 | Rs 5,213 | 81% |
| 70–80% | 94 | Rs 2,07,209 | Rs 2,204 | 51% |
| 50–70% | 89 | −Rs 1,34,229 | −Rs 1,508 | 43% |
| 30–50% | 3 | Rs 18,732 | Rs 6,244 | 67% |
| below 30% | 0 | | | |

The lowest ratio traded is 0.38. The balanced days carry the result and the
50–70% days lose money as a group.

Shifting the strike to improve the balance does not help. On the 57 days the
search moved off ATM, the shifted strike made Rs 38,198 and the plain ATM strike
would have made Rs 2,52,206, better in both halves of the sample. Alternatives at
the same 80% stop:

| Entry rule | Days | Net P/L | CAGR | Max DD |
|---|---:|---:|---:|---:|
| Search ±5 strikes, fallback to best pair (reported row) | 331 | Rs 8,47,574 | 9.21% | Rs 73,667 |
| Plain ATM, no filter, no shifting | 331 | Rs 10,61,581 | 10.98% | Rs 76,098 |
| Skip unless cheaper leg ≥ 70% of dearer | 239 | Rs 9,67,487 | 10.22% | Rs 62,223 |
| Skip unless cheaper leg ≥ 80% of dearer | 145 | Rs 7,55,862 | 8.40% | Rs 60,810 |

These thresholds were chosen after seeing the results, so treat the differences
between rows as indicative. The safe reading is that the strike search adds
nothing and a 70% rule costs little.

### CE vs PE at entry

At the traded strike the PE is dearer on 169 days (51.1%) and the CE on 162
(48.9%); median premiums are CE 49.0 and PE 50.0. At the plain ATM strike the PE
is dearer on 183 of 331 days (55.3%). Which leg is dearer is mostly decided by
whether spot sits above or below the strike. Once that is removed, the PE is
richer by a median 2.9 points, on 209 of 331 days.

## Premium-band strangle — selling Rs 5–10 at 10:00, one lot

A different way to choose the strikes: instead of a fixed distance from ATM, sell
the CE and the PE whose **premium** sits in a Rs 5–10 band, picking the strike
nearest the Rs 7.50 midpoint on each side independently. Entry 10:00, stop at 2×
entry per leg (a 100% loss), exit 15:20, **one lot**, no balance filter.

The motivation is sound: a fixed 300-point offset sells a different amount of
premium at Nifty 12,000 than at Nifty 25,000, while a premium band sells the same
amount throughout and lets the strike distance float with volatility. It does
exactly that — average CE distance rises from 115 points in 2020 to 241 in 2026 —
and the strategy still does not pay.

- Script: [`run_expiry_day_premium_band_strangle_2020_2026.py`](../../python/expiry-day-short-premium/run_expiry_day_premium_band_strangle_2020_2026.py)

| Status | Period | Test | Result | Capital Base | Net P/L | CAGR | Max DD | Summary | Remarks |
|---|---|---|---:|---:|---:|---:|---:|---|---|
| Current | 2020–2026 | Premium band Rs 5–10, 10:00 entry, 2× stop, **1 lot**, 0.50 pt/order slippage | Flat | Rs 2.56L | Rs 6,299 | 0.38% | Rs 12,563 | [Summary](../../results/expiry-day-short-premium/expiry_day_premium_band_strangle_2020_2026_sl200_prem5-10_lots1_e1000_summary.md) | **Does not pay.** 331 days, win 39.9%, PF 1.10, ret/DD 0.5 |
| Current | 2020–2026 | Same, **zero slippage** (flat Rs 100/trade only) | Profit | Rs 2.56L | Rs 45,909 | 2.59% | Rs 5,630 | [Summary](../../results/expiry-day-short-premium/expiry_day_premium_band_strangle_2020_2026_sl200_prem5-10_lots1_e1000_slip0_summary.md) | Sensitivity, not a result — see below |
| Current | 2020–2026 | Same, 09:20 entry | Flat | Rs 2.56L | Rs 4,132 | 0.25% | Rs 12,355 | [Summary](../../results/expiry-day-short-premium/expiry_day_premium_band_strangle_2020_2026_sl200_prem5-10_lots1_e0920_summary.md) | Entry time is not what is wrong |

### The whole result lives inside the fill assumption

This is the finding, and it is not a finding about the strategy:

| Slippage | Net P/L | Win rate | Profit factor | Max DD |
|---|---:|---:|---:|---:|
| 0.50 pt/order (family default) | Rs 6,299 | 39.9% | 1.10 | Rs 12,563 |
| 0 (flat Rs 100/trade only) | **Rs 45,909** | 47.1% | 2.06 | Rs 5,630 |

Slippage alone is Rs 39,610 — **86% of the gross edge**. Half a point per order is
a rounding error on a 106-point straddle and a seventh of the premium on a
Rs 7 option. Nothing here is robust to a fill assumption that swings the answer
by 7×, so this row should be read as a measurement of fill quality, not of the
strategy. Anyone trading this needs their own fills before the backtest means
anything.

### Flat costs do not scale down, and one lot is the wrong size for this

| Size | Premium collected | Brokerage | Slippage | Total costs |
|---|---:|---:|---:|---:|
| 1 lot | Rs 2,84,972 | 11.6% | 13.9% | **25.5%** |
| 2 lots | Rs 5,69,944 | 5.8% | 13.9% | 19.7% |
| 4 lots | Rs 11,39,888 | 2.9% | 13.9% | 16.8% |

Rs 25/order is Rs 100 per completed position whether you sell one lot or four, so
at one lot brokerage alone takes 11.6% of everything collected. The strategy is
paying a fixed toll against the smallest premium in the chain. Slippage, being
per-point, does not improve with size — which is why even four lots only gets the
ratio to 16.8%.

### Why the band is often unreachable

19.3% of days could not find a strike inside Rs 5–10 on at least one side and fell
back to the nearest available — 48 legs were **too cheap**, 19 too rich. The
failures cluster hard in 2020 (25 of 53 days).

The cause is the strike grid, not the market. NIFTY strikes are 50 points apart at
every index level, so a strike step was ~0.4% of spot in 2020 and is ~0.2% today.
Premium therefore falls off a cliff between adjacent strikes. The 2020-01-16 chain
at 10:00 reads 33.60 → **8.65** → 0.80 across three consecutive strikes: the
Rs 5–10 window contains at most one strike, and on many days it contains none —
it falls into the gap between two.

**A Rs 5–10 band is a specification written for today's index level.** Applied
back to 2020 it quietly becomes a different strategy. Expressing the target as a
percentage of spot, or as a delta, would travel across the sample; an absolute
rupee band does not.

### A 2× stop on a Rs 7 option is seven points away

One leg is stopped on **57.7%** of days and both on 6.9%; only 35.3% of days see
both legs run to 15:20. That is the same mechanism the
[width comparison](#which-structure-to-sell) already identified —
a proportional stop on a cheap option is an absolute distance measured in noise —
and the premium band lands squarely in the territory where it bites.

Year by year the sample is thin and unstable: 2024 lost Rs 6,068 and 2023 lost
Rs 3,120, while 2025 made Rs 9,072 and carries the whole result.

Three days are skipped because the contracts carry no bars at all on their own
expiry day (2026-05-05, 2026-05-12, 2026-06-09) — a dataset gap, not a strategy
decision. The script prices only the exact entry minute and never substitutes a
stale quote.

## Expiry-eve entry — sell at 15:20 the session before, hold through expiry

Script: [`run_expiry_eve_straddle_2020_2026.py`](../../python/expiry-day-short-premium/run_expiry_eve_straddle_2020_2026.py)
`--index NIFTY|SENSEX`. Same strike search, sizing and Rs 25 + 0.5 pt costs as
the base straddle; per-leg resting stop; a gap past the stop fills at the 09:15
open. The `base` variant reproduces the 09:20 totals exactly (NIFTY Rs 8,94,850,
SENSEX Rs 2,34,135). Summaries:
[NIFTY](../../results/expiry-day-short-premium/expiry_eve_straddle_nifty_2020_2026_summary.md),
[SENSEX](../../results/expiry-day-short-premium/expiry_eve_straddle_sensex_2024_2026_summary.md).

| Index | Variant | Stop | Trades | Net P/L | Max DD | Net/DD | Mean bps | Worst day |
|---|---|---|---:|---:|---:|---:|---:|---:|
| NIFTY | eve 15:20 → expiry 15:20 | 1.8x | 329 | Rs 11,89,387 | Rs 3,10,540 | 3.8 | +7.00 | −Rs 2,66,698 |
| NIFTY | base 09:20 → 15:20 | 1.5x | 331 | Rs 8,94,850 | Rs 1,17,680 | 7.6 | +4.96 | −Rs 38,288 |
| NIFTY | base 09:20 → 15:20 | 1.8x | 331 | Rs 8,47,574 | Rs 73,667 | 11.5 | +4.26 | −Rs 60,810 |
| SENSEX | eve | 1.5x | 75 | Rs 7,50,671 | Rs 61,560 | 12.2 | +12.39 | −Rs 35,878 |
| SENSEX | base | 1.5x | 76 | Rs 2,34,135 | Rs 86,185 | 2.7 | +3.82 | −Rs 47,075 |

**NIFTY: more profit, far worse risk.** The eve trade earns more per share,
but its drawdown is 3–4× the 09:20 trade's. Nine nights with an opening gap
above 2% lose Rs 4.47L between them. A single night, 3 Feb 2026 (+4.9% gap,
seen on SENSEX too), costs Rs 2.67L. That one night wipes out about 30 normal
expiries and makes 2026 a losing year. A stop cannot protect a position while
the market is closed. The best stop (1.8x) was also chosen in-sample.

**The expiry night is the best night, but not a separate edge.** Running the
same trade on every other night, NIFTY earns +3.1 bps per night against +5.3 on
the eve (1.5x stop). The eve sits at the top of a modest theta curve.

**SENSEX looks much better, but it has not met a big gap yet.** 75 trades over
about 1.5 years, with only one night gapping more than 1%. 3 Feb 2026 was a NIFTY
expiry, not a SENSEX one. Treat it as unproven until it has lived through a
large overnight gap.

Not tested: hedging the eve trade with far-OTM wings to cap the gap loss.

## Day before expiry (DTE 1) — intraday straddle

Script: [`run_pre_expiry_straddle_2020_2026.py`](../../python/expiry-day-short-premium/run_pre_expiry_straddle_2020_2026.py)
`--index NIFTY|SENSEX --dte 1`. This is the same trade as the expiry-day
straddle, one session earlier: entry at 09:20 / 10:30 / 12:00, per-leg stop
1.3x–2.0x or none, exit at 15:20. Run with `--dte 0`, it reproduces the
expiry-day totals exactly. Summaries:
[NIFTY](../../results/expiry-day-short-premium/pre_expiry_straddle_dte1_nifty_2020_2026_summary.md),
[SENSEX](../../results/expiry-day-short-premium/pre_expiry_straddle_dte1_sensex_2024_2026_summary.md).

| Index | Cell | Trades | Net P/L | Max DD | Mean bps | t | Losing years |
|---|---|---:|---:|---:|---:|---:|---:|
| NIFTY | 09:20 / 1.5x (the expiry-day rule) | 330 | Rs 2,61,509 | Rs 3,08,945 | +2.38 | 2.0 | 3/7 (2023–25) |
| NIFTY | 12:00 / 1.3x (best cell) | 329 | Rs 4,69,713 | Rs 52,980 | +2.63 | 2.8 | 0/7 |
| NIFTY | walk-forward pick, 2021 on | 276 | Rs 11,617 | Rs 2,94,437 | +0.17 | 0.1 | 4/6 |
| SENSEX | 09:20 / 1.5x | 78 | Rs 36,340 | Rs 95,840 | +0.51 | 0.2 | 1/3 |

**No usable edge.** On NIFTY the expiry-day rule makes money in 2020–22 and
then loses in 2023, 2024 and 2025. Its drawdown is larger than its profit. The
walk-forward book, which picks its settings using only earlier years, ends up
roughly flat. The 12:00 / 1.3x cell looks clean on its own. But it sits among
losing neighbours (12:00 with a 1.8x stop loses in all 7 years), and the
walk-forward never chose it. It is one good cell out of 15, not a rule. SENSEX
is noise at every setting. Expiry day remains the only intraday day with an edge.

## Live plan at one lot — NIFTY 65 + SENSEX 20 on Rs 2.5L

The plan being traded live (Dec 2026): ATM straddle on each weekly expiry, NIFTY
(Tue) + SENSEX (Thu), per-leg stop at **1.5x** premium (a 50% loss on the leg),
exit 15:20, 1 lot each (65 / 20 qty), one shared Rs 2.5L. On a day both expire,
NIFTY only. Same entry rule as the sweep (±5 strike search, 20% balance, best
pair as fallback). Costs Rs 25/order + 0.5 pt slippage; statutory charges are in
the separate PDF report in Google Drive, not here.

Script: [`run_expiry_straddle_live_plan.py`](../../python/expiry-day-short-premium/run_expiry_straddle_live_plan.py)
(no arguments needed; reproduces the q65/q20 sweep totals exactly).
[Summary](../../results/expiry-day-short-premium/expiry_straddle_live_plan_summary.md) ·
daywise CSV has per-leg stop minutes; `_targets.csv` has the basket-target variants.

| Entry | Days | Win % | Net P/L | CAGR (simple/yr) | Max DD | Longest losing run | Best / worst day |
|---|---:|---:|---:|---:|---:|---:|---|
| **09:20** | 405 | 70.4% | **Rs 2,01,227** | 9.6% (12.5%) | **Rs 27,769** | 4 (−Rs 15,805) | Rs 16,329 / −Rs 9,495 |
| 09:45 | 405 | 71.9% | Rs 1,16,238 | 6.1% | Rs 35,568 | 4 | |
| 10:00 | 405 | 70.4% | Rs 97,653 | 5.2% | Rs 26,695 | 4 | SENSEX alone −Rs 3,673 |
| 10:30 | 405 | 69.9% | Rs 1,25,200 | 6.5% | Rs 38,674 | 4 | |
| 12:00 | 405 | 69.4% | Rs 1,45,250 | 7.4% | **Rs 15,933** | 4 | Rs 8,652 / −Rs 5,573 |

Since SENSEX starts (Oct 2024 – Jun 2026) the 09:20 book made Rs 1,03,135 (22.6%
CAGR, DD Rs 22,717) — a strong late 2024, not a run rate; plan on ~10–12%/yr.

**Skipped days are data gaps only** (NIFTY 3, SENSEX 8, all 2026): the balance
fallback never skips, but ~186 of 331 NIFTY days trade a pair that fails the 20%
test.

**Leg outcomes at 09:20 (Combined):**

| Legs stopped | Days | Net P/L | Avg/day | Win % |
|---|---:|---:|---:|---:|
| None | 31 (8%) | Rs 2,32,617 | Rs 7,504 | 100% |
| One | 275 (68%) | Rs 3,62,023 | Rs 1,316 | 92% |
| Both | 99 (24%) | −Rs 3,93,413 | −Rs 3,974 | 0% |

The one-stop days are the engine (surviving leg decays to ~0); both-stop days
cancel them. SENSEX stops both legs on 32% of days vs NIFTY 23%.

**Stops come early.** First stop of the day at 09:20 entry: 56% of days within
30 min, 13% at 30–60, 8% at 60–90, ~12% after 11:20, 8% never. SENSEX is faster
(66% within 30 min). On every both-stop day the first stop came within 90 min
(median 16); the second came much later (median 145 min). Entering later does
not escape this — the first 30 minutes after *any* entry is when most stops hit,
and later entries collect less premium (see the entry table).

**Profit booking hurts at every level**, whether the basket target is always on
or only active until the first stop (pre_stop):

| Target | Any time | Pre-stop only |
|---:|---:|---:|
| none | Rs 2,01,227 | Rs 2,01,227 |
| 20% | Rs 45,732 | Rs 74,608 |
| 40% | Rs 1,06,200 | Rs 1,07,971 |
| 50% | Rs 1,34,078 | Rs 1,34,078 |
| 60% | Rs 1,55,137 | Rs 1,55,137 |

A 1.5x stop caps a one-sided day at ~25% of premium (lose 0.5 on one leg, keep up
to 1.0 on the other), so a 40–50% basket is reached almost only on no-stop days —
the best days, capped at ~Rs 4,500 instead of ~Rs 7,500. Max DD does not move:
both-stop days never reach the target before the first stop.

**Still open:** move the surviving leg's stop to cost after the first stop; a
stop holiday for the first 15–30 min; wider PE / tighter CE (expiry days lean
down — selling CE alone beat PE alone, see
[intraday signal options](intraday-signal-options.md)).

## Honest caveats

- **Peak margin is Rs 11.1L for ~300 quantity**, modelled at 10% of contract
  value with the lighter side netted at 30%. Not SPAN. A naked expiry-day short
  may attract more.
- The best row here returns **9.62%**, below the
  [low-touch weekly straddle](../../finalized/weekly-adjusted-straddle-low-touch/)
  at 12.54% on Rs 6.46L — roughly a third of the capital for more return and a
  much smaller drawdown. This family is interesting, not better.
- **2023 lost money** on the straddle (−Rs 41,455) and 2024 carried the sample
  (+Rs 3,59,412). One year is 40% of the total.
- Costs are Rs 25/order plus 0.5 pt/order slippage. Expiry-day far strikes are
  the least liquid contracts in the dataset and the most likely to fill worse
  than modelled.
