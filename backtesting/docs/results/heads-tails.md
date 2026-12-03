# Heads & Tails (Random Entry)

Coin-flip entry baselines. These exist to answer 'is the signal doing anything?' - if a strategy cannot beat a random-entry control on the same instrument and costs, the signal is not earning its keep.

- Scripts: [`backtesting/python/heads-tails/`](../../python/heads-tails/)
- Results: [`backtesting/results/heads-tails/`](../../results/heads-tails/)

Back to the [backtesting index](../../README.md).

> **Audited 2026-09-08 for the lookahead bugs found in the 25-SMA families —
> clean, numbers unchanged.** `resolve_sell_leg` checks the bar open first (so a
> gap through the level fills at the gapped price), then fills a triggered stop
> or target at the level itself rather than at the bar's open. That is the
> correct treatment for a resting order. Because this control is sound and the
> directional strategies were not, it is now the top row of the
> [headline table](../../README.md#headline-six-year-runs). See the
> [lookahead audit](../lookahead-audit.md).

Capital Base is what the strategy actually needs, not a fixed reference - read the
[index notes](../../README.md#reading-the-numbers) before comparing rows across families.

| Status | Period | Test | Result | Capital Base | Net P/L | CAGR / Return | Max DD | Summary | Remarks |
|---|---|---|---:|---:|---:|---:|---:|---|---|
| Current | ~6Y | Heads & Tails Grid — Short ATM NIFTY Weekly (20 combos × 5 runs; best: SL=40%, T=open) | Profit | Rs 5L | Rs 9,73,379 avg | 17.38% avg CAGR | Rs 4,81,637 avg | [Summary](../../results/heads-tails/heads_tails_nifty_grid_summary.md) |  |
| Current | ~6Y | Heads & Tails — Random Short ATM NIFTY Weekly (5 runs avg; SL=20%, T=50%, 09:30–15:20, noon re-entry) | Profit | Rs 5L | Rs 4,38,958 avg | ~9.84% avg CAGR | Rs 3,25,433 avg | [Summary](../../results/heads-tails/heads_tails_nifty_summary.md) |  |
| Current | ~6Y | Heads & Tails Grid — LONG ATM NIFTY Weekly (28 combos × 5 runs; best: SL=20%, T=90%) | Loss | Rs 5L | Rs -7,56,517 avg | -86.29% avg CAGR | N/A | [Summary](../../results/heads-tails/heads_tails_nifty_grid_long_summary.md) |  |

## Non-expiry days only (Nov 2026)

Script: [`run_heads_tails_non_expiry_2020_2026.py`](../../python/heads-tails/run_heads_tails_non_expiry_2020_2026.py).
Summary: [heads_tails_non_expiry_nifty_2020_2026_summary.md](../../results/heads-tails/heads_tails_non_expiry_nifty_2020_2026_summary.md).

The live plan trades expiry days with a straddle, so this asks whether the
heads-tails mechanics (one ATM leg at 09:30, stop, sell the opposite leg at 12:00
if stopped before noon, out at 15:20) earn anything on the **plain** days left
over: no NIFTY expiry and, from Oct 2024, no SENSEX expiry. 1,164 of 1,574
sessions. The script reproduces the original seed-42 run exactly
(Rs 6,75,007.55) before filtering.

**Where the original's money came from** (flat costs, ~300 qty, 5-seed mean):

| Cell | NIFTY expiry (331) | SENSEX expiry (79) | Plain (1,164) | All |
|---|---:|---:|---:|---:|
| SL 20% / T 50% (original) | Rs 1,59,374 | Rs 54,045 | Rs 2,25,538 | Rs 4,38,958 |
| SL 40% / no target (grid best) | Rs 4,96,939 | −Rs 1,08,162 | Rs 5,84,602 | Rs 9,73,379 |

Per session, NIFTY expiry days earn about 2.5–3× a plain day. Plain-day seeds
range from Rs 19,789 to Rs 6,37,318 on the original cell, and from −Rs 1,07,093 to
Rs 11,50,497 on the grid-best cell.

**At 1 lot with full statutory costs, plain days do not pay.** Fixed per-order
costs are about 1.2 points per share at 1 lot, against about 0.17 at ~300 qty
on the flat model, and that difference wipes out the flat-cost profit.

| Plain days, 1 lot, full costs | Net | Max DD | Mean bps | t |
|---|---:|---:|---:|---:|
| Original cell, coin flip (5-seed mean) | −Rs 54,498 | Rs 97,393 | −0.40 | −0.5 |
| SL 40% / no target / re-entry, coin flip | Rs 64,099 | Rs 81,893 | +0.46 | 0.5 |
| Same, first leg with the morning trend (best of 48 rows) | Rs 64,437 | Rs 82,884 | +0.87 | 0.9 |
| Walk-forward over deterministic cells, 2021 on | **−Rs 39,777** | Rs 1,35,510 | −0.07 | −0.1 |

- **The noon re-entry is the only part that consistently helps.** Turning it off
  lowers every cell. The 12:00 opposite-leg trades are positive in all 24 re-entry rows,
  but they only partly repair the morning loss.
- **Picking the side by the morning move does not beat the coin.** "Trend" and
  "counter" swap places year to year. The best in-sample cell has t = 0.9,
  and the walk-forward loses money.
- **The one structure that shows up**: 1 session before expiry is positive and 2–3
  sessions before are negative, on both cells checked. This agrees with the
  earlier DTE1 straddle work. It is not strong enough to trade by itself.

Verdict: on non-expiry days this is a coin flip that costs money at 1 lot. Most of
the original's appeal came from expiry days and from the 4–12 lot sizing that
dilutes fixed costs.

## Mondays, Wednesdays and Fridays only (Nov 2026)

Script: [`run_heads_tails_mwf_2020_2026.py`](../../python/heads-tails/run_heads_tails_mwf_2020_2026.py).
Summary: [heads_tails_mwf_nifty_2020_2026_summary.md](../../results/heads-tails/heads_tails_mwf_nifty_2020_2026_summary.md).

Same mechanics: coin flip at 09:30, sell one ATM leg, stop; if stopped before
noon, sell the other leg at 12:00; out at 15:20. Only Mon/Wed/Fri: 942 sessions,
Jan 2020 – Jun 2026, of which 912 are plain days. 1 NIFTY lot by era, full
statutory costs, 0.5 pt per fill. 20 coin-flip seeds; Rs 2.5L base.

| Cell (seed mean of 20) | Net | Seed range | Seeds > 0 | Max DD | t |
|---|---:|---|---:|---:|---:|
| SL 20% / T 50% / re-entry (original) | −Rs 6,043 | −Rs 1.56L … Rs 1.00L | 9 | Rs 96,275 | +0.2 |
| SL 30% / no target / re-entry | Rs 62,148 | −Rs 72,950 … Rs 1.87L | 16 | Rs 1,10,512 | +1.0 |
| SL 40% / no target / re-entry (best of 16) | Rs 93,126 | −Rs 89,418 … Rs 2.51L | 18 | Rs 95,551 | +0.9 |

- **Still a coin flip.** The best cell makes about Rs 14k a year on Rs 2.5L
  (about 5.7%) with a Rs 95k (38%) drawdown and t ≈ 0.9. It was picked from 16
  cells. 2023 and 2024 lose on the seed mean.
- **The day before expiry carries it.** DTE 1 earns +1.97 bps a session, against
  −0.14 at DTE 3. That makes Wednesday the good day while NIFTY expired on Thursday
  (+1.75 bps) and Monday the good day after the Sep 2025 move to Tuesday
  (+2.88 bps, only 38 sessions). Fixed weekdays mix these eras.
- Without a NIFTY or SENSEX expiry (912 sessions), the best cell averages Rs 1.05L
  with a Rs 84k drawdown.

Verdict: dropping Tue/Thu does not turn the coin flip into an edge. If anything is
worth testing further, it is "the session before NIFTY expiry" (DTE 1),
whatever weekday that falls on, not a fixed set of weekdays.
