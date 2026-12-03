# Intraday Signal Options

Can an intraday read of direction pick **which single ATM option** to sell (or
buy)? Three signals, tested on every trading day — not just expiries — against the
opposite side on the same days and against trading one side every day.

**Short answer:** the opening candles do not predict direction; buying options
loses under every stop/target tried. The one signal that survives is
**continuation at noon**: if spot at 12:00 is ≥ 0.2% away from the day's open, sell
the option on the side the market moved *away* from (up → sell PE, down → sell
CE). NIFTY t = 2.86 vs the reverse trade. But most of its profit is 2020–22, and
it was found after its opposite (the reversal idea) failed — treat it as a lead
that still needs an out-of-sample check, not a finished strategy.

- Script: [`backtesting/python/intraday-signal-options/`](../../python/intraday-signal-options/) — one runner, flags choose signal / side / stop / target
- Results: [`backtesting/results/intraday-signal-options/`](../../results/intraday-signal-options/)
- Related: the expiry-day straddle [live plan](expiry-day-short-premium.md#live-plan-at-one-lot--nifty-65--sensex-20-on-rs-25l) these were meant to complement.

Back to the [backtesting index](../../README.md).

## Common setup

- NIFTY Jan 2020 – Jun 2026 (~1,590 tradable days), SENSEX Oct 2024 – Jun 2026 (~400).
  Combined = both, same-day P/L summed.
- Nearest weekly expiry on or after the trade date (0 DTE on expiry day), ATM from
  spot at entry. 1 lot: NIFTY 65, SENSEX 20. Rs 25/order, 0.5 pt per fill. Rs 2.5L base.
- Stops/targets are resting orders on premium; a minute touching both counts as the
  stop. Exit 15:20. Stops fill at the stop price — optimistic, so each summary has
  a slippage sweep.
- Lookahead: a 5m bar stamped T closes at T+5. The first candle is known at 09:20,
  three candles at 09:30, the 12:00 move uses the 11:55 bar's close.

## 1. Three White Soldiers / Three Black Crows (09:30, sell, 1.5x stop)

09:15/09:20/09:25 all one colour, body ≥ 50% of range, each close beyond the last.
Green → sell PE, red → sell CE.

| Variant | Trades | Net | Max DD | Note |
|---|---:|---:|---:|---|
| Body ≥ 50% (the real pattern) | 46 (2.3% of days) | Rs 37,352 | Rs 18,388 | Green→PE −Rs 16,273; red→CE +Rs 53,624 |
| Any three same-colour candles | 495 | Rs 81,225 | Rs 58,167 | Expiry days +Rs 88,296, other days −Rs 7,071 |

Too rare to trust; all the profit is the red/sell-CE side and expiry days.
Median peak profit ~42% of premium; profit targets cut the result.
[Summary](../../results/intraday-signal-options/three_candle_b50_0930_with_sell_sl50_summary.md) ·
[loose](../../results/intraday-signal-options/three_candle_b0_0930_with_sell_sl50_summary.md)

## 2. First 5-minute candle (09:20)

09:15 candle with body ≥ 50% of range (no dojis/hammers). Green → sell PE / buy CE.

| Action | Stop / target | Trades | Net | Max DD | Longest losing run |
|---|---|---:|---:|---:|---:|
| Sell | 1.5x / none | 981 | Rs 1,11,251 | Rs 1,17,361 | 7 |
| Buy | 50% / none | 981 | −Rs 1,87,785 | Rs 3,23,745 | 18 |
| Buy | 50% / +100% | 981 | −Rs 1,47,129 | Rs 2,56,732 | 9 |
| Buy | 20% / +40% | 981 | −Rs 1,64,105 | Rs 1,79,147 | 10 |
| Buy | 20% / +50% | 981 | −Rs 1,37,962 | Rs 1,59,047 | 10 |

- **No predictive power.** Sell-with beat sell-against by Rs 192/trade on NIFTY,
  t = 0.82; it lost to the reverse in 2023–24, and on SENSEX in every year.
  Simply selling the CE at 09:20 every day made Rs 2.14L.
- **On expiry days alone** (197 filled-candle days) following the candle made
  Rs 44,518 vs the straddle's Rs 1,09,542 on the same days, and fading it did
  better (Rs 76,432). After a green first candle the market fell first more often
  than it rose. What shows up is a down-lean on expiry days: selling the CE every
  expiry day made Rs 1,65,650 vs the PE Rs 59,366 (but with 11 losses in a row).
- **Buying loses everywhere**: win rate 32–38%, the 1:2 target is hit 16–32% of
  the time vs the stop 35–67%, and Rs ~115/trade of costs turns a nominal 1:2 into
  ~1:1.5. Expiry-day buys are stopped 76% of the time. Median peak gain +34%.

## 3. Move from the open (10:00 and 12:00)

Spot at entry vs the 09:15 open; |move| ≥ 0.2% trades, else skip.

### The reversal idea fails

12:00, up → sell CE, down → sell PE, 1.5x stop: **−Rs 1,89,106**, DD Rs 2,50,362,
losing 2020–22 and 2025. The bigger the morning move, the worse (NIFTY days ≥ 1%:
−Rs 95,491 on 92 trades). Higher thresholds (0.3–1.0%) still lose.
[Summary](../../results/intraday-signal-options/move_from_open_th0.2_1200_against_sell_sl50_summary.md)

### Continuation works at 12:00 — on NIFTY

Up → sell PE, down → sell CE (sell the side the market moved away from).

| Entry | Action | Stop / target | NIFTY net | NIFTY DD | Combined net | Combined DD | Longest losing run |
|---|---|---|---:|---:|---:|---:|---:|
| **12:00** | Sell | 1.5x / none | **Rs 2,92,818** | Rs 43,509 | Rs 3,03,176 | Rs 78,826 | 7 |
| **12:00** | Sell | **20% / none** | Rs 2,35,948 | **Rs 31,620** | **Rs 2,91,571** | **Rs 50,048** | 8 |
| 12:00 | Sell | 15% / none | Rs 1,95,533 | Rs 28,879 | Rs 2,46,851 | Rs 46,747 | 12 |
| 12:00 | Sell | 10% / none | Rs 1,65,590 | Rs 26,770 | Rs 2,11,848 | Rs 32,821 | 13 |
| 12:00 | Sell | 20% / 40% | Rs 1,41,768 | Rs 39,909 | Rs 1,59,576 | Rs 68,047 | 7 |
| 12:00 | Sell | 20% / 50% | Rs 1,87,776 | Rs 37,004 | Rs 2,18,968 | Rs 58,391 | 7 |
| 12:00 | Sell | 10% / 50% | Rs 1,51,494 | Rs 28,472 | Rs 1,76,861 | Rs 39,156 | 13 |
| 12:00 | Buy | 20% / 40% | −Rs 59,422 | | −Rs 62,360 | Rs 1,16,810 | 12 |
| 12:00 | Buy | 20% / 50% | −Rs 15,736 | | −Rs 21,898 | Rs 93,922 | 12 |
| 10:00 | Sell | 1.5x / none | Rs 1,34,993 | Rs 62,356 | Rs 45,602 | Rs 1,41,937 | 10 |
| 10:00 | Sell | 20% / none | Rs 1,43,781 | Rs 37,009 | Rs 1,19,734 | Rs 47,920 | 11 |
| 10:00 | Sell | 20% / 40% | Rs 66,068 | Rs 40,393 | Rs 66,567 | Rs 57,359 | 10 |
| 10:00 | Sell | 20% / 50% | Rs 95,784 | Rs 45,635 | Rs 78,716 | Rs 53,226 | 10 |
| 10:00 | Buy | 20% / 40% | −Rs 73,073 | | −Rs 91,964 | Rs 1,41,299 | 12 |
| 10:00 | Buy | 20% / 50% | −Rs 57,557 | | −Rs 90,524 | Rs 1,39,820 | 14 |

Combined by year (12:00 sell):

| Stop | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 (to Jun) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1.5x | +86.3k | +68.0k | +82.1k | +0.9k | +14.1k | +61.8k | −10.1k |
| 20% | +87.8k | +32.3k | +45.7k | −16.4k | +58.3k | +52.6k | +31.3k |
| 10% | +47.6k | +37.3k | +36.7k | −2.5k | +21.2k | +18.9k | +52.5k |

Risk detail, 12:00 sell 1.5x: NIFTY DD Rs 43,509 (Jul 2024 → Apr 2025, recovered
Oct 2025), longest losing run 7, best day Rs 14,114, worst −Rs 11,354 (2026-04-06);
Combined DD Rs 78,826, worst day −Rs 17,502.

What to take from it:

- **Direction at noon carries information.** NIFTY works both ways (up→PE
  Rs 1.46L, down→CE Rs 1.47L), so it is not just the CE-selling lean; continuation
  minus reversal = Rs 477/trade, t = 2.86, better in 5 of 7 years.
- **12:00 beats 10:00 in every configuration.** At 10:00 SENSEX loses with the
  trend and 2026 is −Rs 95.6k (1.5x stop).
- **Targets hurt selling; buying loses** at both times.
- **Tighter stops trade profit for drawdown**, but the 10% stop is ~9 NIFTY
  points away and stops out 69% of trades. Combined at 0.5 / 1 / 2 pt slippage:
  20% stop Rs 2.92L / 2.20L / 0.77L; 10% stop Rs 2.12L / 1.40L / −Rs 2.8k. The
  family's earlier finding that trigger minutes trade ~4% beyond the stop would
  consume most of the 10% version. **20% is the sturdier choice; 15% the middle.**

## Honest caveats

- **Selection bias.** The continuation rule was tested because its opposite
  failed, then its stop was picked from 50/20/15/10% on the same data. Next step:
  fix the rules on 2020–23 and evaluate 2024–26 untouched.
- **Era.** Rs 2.36L of the 1.5x run's Rs 3.03L is 2020–22. Since 2023 NIFTY made
  Rs 56k in 3.5 years at 1.5x (the 20% stop holds up better: +Rs 1.42L 2024–26).
- **SENSEX is 1.7 years**, all in the weaker period; it does not confirm NIFTY at 1.5x.
- **Overlap with the straddle.** ~259 of the 12:00 trades are expiry days; running
  both doubles exposure on those days.
- Costs exclude STT/exchange/GST (~Rs 20–40 per one-lot round trip).
