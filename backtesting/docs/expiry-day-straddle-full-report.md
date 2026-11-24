# NIFTY Expiry-Day Short Straddle — Full Backtest Report

**What this is.** A self-contained report on one options strategy, backtested on NIFTY
from January 2020 to June 2026. It holds the rules, every scenario that was tested, the
assumptions behind the numbers and the known weaknesses. It is written so that a reader
with no access to the code or data can reason about the strategy from this document alone.

**What it is not.** It is a backtest, not live trading results, and not advice.
Everything here is historical simulation on 1-minute data.

All money figures are Indian rupees in Indian grouping (Rs 1,00,000 = 1 lakh = 100,000).

---

## 1. The strategy in one paragraph

Once a week, on the day the NIFTY weekly options expire, sell one at-the-money call (CE)
and one at-the-money put (PE) of the contract expiring that day at 09:20. Immediately
place a stop-loss order on each leg at 1.8 times its entry price, so a leg is bought back
if it loses 80% of the premium collected on it. The two stops are independent: if one leg
is stopped, the other keeps running. At 15:20 buy back whatever is still open. No
adjustments, no re-entry, no monitoring between 09:20 and 15:20.

The trade makes money when NIFTY ends the day near where it was at 09:20, because both
options decay to little or nothing. It loses when the market moves far one way and then
reverses, stopping out both legs.

## 2. Exact rules of the base case

| Item | Rule |
|---|---|
| Instrument | NIFTY 50 index weekly options |
| Days traded | Weekly expiry days only (one trade a week) |
| Entry time | 09:20 |
| Strike | The 50-point strike nearest to NIFTY spot at 09:20 ("plain ATM") |
| Position | Sell 1 CE and 1 PE at that strike, same expiry (that day) |
| Stop-loss | Per leg, at 1.8 × that leg's entry price (an 80% loss on the leg). Independent per leg |
| Exit | 15:20, buy back anything still open |
| Target | None |
| Adjustments / re-entry | None |
| Filters | None in the base case. Every expiry day is traded |
| Size in the backtest | About 300 quantity (see section 3) |

Section 5 tests variations of every one of these rules.

## 3. Data, sizing, costs and how the numbers are computed

**Data**

- Options: 1-minute bars (open, high, low, close, volume, open interest) for every NIFTY
  weekly contract, January 2020 to 16 June 2026.
- Spot: NIFTY 50 index, 5-minute bars.
- A bar stamped 09:20 covers 09:20:00 to 09:20:59. Its open is the price at 09:20:00.

**Expiry days**

- Expiry dates come from the data itself, not from an assumed weekday.
- January 2020 to August 2025: Thursday (283 traded days), moved to Wednesday on 13 holiday weeks.
- September 2025 onwards: Tuesday (33 traded days), moved to Monday on 2 holiday weeks.
- 334 expiry days in the period. 331 were traded. Three in 2026 (5 May, 12 May, 9 June)
  were skipped because the data has no bars for those contracts on expiry day.

**Quantity**

The backtest holds about 300 quantity throughout, using the lot size in force at the time:

| Expiry date | Lot size | Lots | Quantity |
|---|---:|---:|---:|
| Up to 6 Oct 2021 | 75 | 4 | 300 |
| 7 Oct 2021 – 25 Apr 2024 | 50 | 6 | 300 |
| 26 Apr 2024 – 21 Nov 2024 | 25 | 12 | 300 |
| 22 Nov 2024 – 30 Dec 2025 | 75 | 4 | 300 |
| 2026 onwards | 65 | 5 | 325 |

**How fills are modelled**

- Entry: the 09:20 bar's open price for each leg.
- Stop: checked on every 1-minute bar from 09:20 to 15:20. If a bar's high reaches the
  stop, the leg is bought back at the stop price. If a bar opens already beyond the stop
  (a gap), it is bought back at that open.
- Time exit: the 15:20 bar's open price.
- Slippage: 0.50 points against the trade on every order (4 orders a day, so 2 points a day).
- Brokerage: Rs 25 per order, Rs 100 per day.
- **Not modelled:** STT, exchange charges, GST, stamp duty. Estimated at about Rs 150 a
  day at this size. Section 5.4 shows the effect.

**Capital and CAGR**

- Capital base is Rs 11,06,950, the estimated peak margin for the position at 300–325
  quantity. It is a model (10% of contract value for the heavier side, 3% for the
  lighter), not the exchange's actual margin. It must be checked with a broker.
- CAGR = (1 + net profit / capital) ^ (365.25 / days in period) − 1, over 2 January 2020
  to 16 June 2026 (6.46 years). Profits are not reinvested.
- Max drawdown (Max DD) is the largest peak-to-trough fall in cumulative profit, in rupees.
- Net/DD is net profit divided by max drawdown. Higher is better.
- PF (profit factor) is total profit on winning days divided by total loss on losing days.
- Win is the share of traded days with a net profit.

**Verification**

The originally reported result was rebuilt from the raw files with separately written
code and matched on all 334 expiry days with zero difference. The script was reviewed for
lookahead and none was found: entry uses the 09:20 open, stops trigger only on bars at or
after entry, and the exit is the 15:20 open. A check of CE − PE against spot − strike at
09:20 is off by a median of about 3 points, so the spot and option timestamps line up.

## 4. Base case results

Plain ATM, 80% stop per leg, 09:20 to 15:20, every expiry day, about 300 quantity.

| Measure | Value |
|---|---:|
| Days traded | 331 |
| Net profit | Rs 10,61,581 |
| CAGR on Rs 11.07L | 10.98% |
| Max drawdown | Rs 76,098 (6.9% of capital), May to August 2023 |
| Net/DD | 14.0 |
| Winning days | 65.9% |
| Profit factor | 1.87 |
| Average per day | Rs 3,207 |
| Best day | Rs 76,551 |
| Worst day | −Rs 60,810 (5.5% of capital) |
| Longest winning streak | 17 expiries |
| Longest losing streak | 5 expiries |
| Longest stretch without a new equity high | 32 expiries (about 7 months) |
| Losing calendar years | None |
| Losing months | 25 of 78 (worst: March 2025, −Rs 50,714) |
| Losing quarters | 5 of 26 (worst: Q3 2023, −Rs 45,343) |
| Rolling 52-expiry profit | Lowest Rs 40,157, median Rs 1,49,021, highest Rs 4,29,401. Never negative |
| Median premium collected | 100 points per straddle (range 44 to 306) |
| Net in index points | 3,623 points total, 10.9 per trade |

**These numbers are the optimistic end.** They assume every stop fills at the stop price.
Section 5.3 and 5.4 show what happens under harsher assumptions. A reasonable planning
range for this exact rule set is:

| Case | Net profit | CAGR | Max DD |
|---|---:|---:|---:|
| As modelled | Rs 10,61,581 | 10.98% | Rs 76,098 |
| Bad case: 1 point slippage per order, taxes included, stops fill at the worse of stop price and that minute's close | Rs 6,02,320 | 6.96% | Rs 1,00,334 |
| Worst case: same, but stops fill at that minute's high | Rs 3,54,774 | 4.40% | Rs 1,23,406 |

### 4.1 Year by year

Three entry rules are shown (they are defined in section 5.2).

| Year | Plain ATM: days | Net | Win | ATM, 70% rule: days | Net | Win | Search + fallback: days | Net | Win |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 53 | Rs 1,44,139 | 68% | 33 | Rs 88,062 | 67% | 53 | Rs 68,350 | 62% |
| 2021 | 52 | Rs 61,133 | 60% | 34 | Rs 39,803 | 65% | 52 | Rs 61,091 | 60% |
| 2022 | 52 | Rs 1,76,213 | 69% | 35 | Rs 1,22,278 | 71% | 52 | Rs 1,18,574 | 63% |
| 2023 | 52 | Rs 82,622 | 60% | 26 | Rs 20,839 | 65% | 52 | Rs 93,461 | 60% |
| 2024 | 52 | Rs 3,61,433 | 75% | 45 | Rs 3,65,076 | 80% | 52 | Rs 3,57,566 | 73% |
| 2025 | 53 | Rs 1,36,913 | 62% | 34 | Rs 1,99,873 | 71% | 53 | Rs 34,743 | 49% |
| 2026 | 17 | Rs 99,127 | 71% | 16 | Rs 77,907 | 69% | 17 | Rs 1,13,788 | 76% |

2024 contributes about a third of the total profit. 2026 covers January to mid-June only.

Split in half by trade count: first half (Jan 2020 – Feb 2023) Rs 4,16,064, second half
(Mar 2023 – Jun 2026) Rs 6,45,517. Removing the 5 best days leaves Rs 7,31,869; removing
the 10 best leaves Rs 5,32,272.

### 4.2 What happens on the day

| Outcome | Days | % of days | Net P/L | Avg/day | Win | Worst day |
|---|---:|---:|---:|---:|---:|---:|
| Neither stopped | 61 | 18.4% | Rs 14,23,523 | Rs 23,336 | 100% | Rs 1,730 |
| Only CE stopped (market rose) | 105 | 31.7% | Rs 3,76,459 | Rs 3,585 | 74% | −Rs 8,116 |
| Only PE stopped (market fell) | 133 | 40.2% | Rs 1,72,979 | Rs 1,301 | 59% | −Rs 21,922 |
| Both legs stopped | 32 | 9.7% | −Rs 9,11,381 | −Rs 28,481 | 0% | −Rs 60,810 |

- The 61 days where neither stop is hit earn more than the entire net profit.
- The 32 days where both stops are hit lose Rs 9.1L. This is the whipsaw day: the market
  moves enough one way to stop one leg, then reverses enough to stop the other.
- One-sided days are small winners on average, because the surviving leg usually decays
  to near zero and roughly pays for the stopped one.

When stops are hit:

| When the stop hit | Stops | Share |
|---|---:|---:|
| 09:20–10:00 | 115 | 38% |
| 10:00–11:00 | 78 | 26% |
| 11:00–13:00 | 64 | 21% |
| 13:00–14:30 | 28 | 9% |
| 14:30–15:20 | 17 | 6% |

About two-thirds of all stops are hit before 11:00.

### 4.3 Distribution of daily results

| Daily net P/L | Days |
|---|---:|
| Loss worse than −Rs 40,000 | 3 |
| −Rs 40,000 to −Rs 20,000 | 25 |
| −Rs 20,000 to −Rs 10,000 | 8 |
| −Rs 10,000 to 0 | 77 |
| 0 to Rs 10,000 | 151 |
| Rs 10,000 to Rs 20,000 | 35 |
| Rs 20,000 to Rs 40,000 | 25 |
| Above Rs 40,000 | 7 |

Ten worst days:

| Date | Strike | CE / PE at entry | Outcome | Net P/L |
|---|---:|---|---|---:|
| 2026-03-24 | 22800 | 110.1 / 120.9 | Both legs stopped | −Rs 60,810 |
| 2020-03-19 | 7950 | 132.5 / 104.7 | Both legs stopped | −Rs 57,628 |
| 2024-12-05 | 24500 | 99.3 / 119.9 | Both legs stopped | −Rs 53,320 |
| 2024-10-03 | 25550 | 68.2 / 95.0 | Both legs stopped | −Rs 39,844 |
| 2025-02-13 | 23100 | 73.0 / 79.5 | Both legs stopped | −Rs 37,276 |
| 2025-05-15 | 24600 | 77.2 / 72.0 | Both legs stopped | −Rs 36,520 |
| 2024-02-22 | 22050 | 53.8 / 71.2 | Both legs stopped | −Rs 30,676 |
| 2024-05-16 | 22300 | 49.6 / 70.8 | Both legs stopped | −Rs 29,608 |
| 2022-05-05 | 16800 | 71.9 / 48.5 | Both legs stopped | −Rs 29,596 |
| 2022-06-23 | 15450 | 68.6 / 50.5 | Both legs stopped | −Rs 29,284 |

Ten best days:

| Date | Strike | CE / PE at entry | Outcome | Net P/L |
|---|---:|---|---|---:|
| 2026-02-03 | 25800 | 152.3 / 153.7 | Neither stopped | Rs 76,551 |
| 2025-04-09 | 22400 | 125.4 / 130.4 | Neither stopped | Rs 75,725 |
| 2024-02-01 | 21700 | 122.2 / 123.3 | Neither stopped | Rs 71,795 |
| 2024-11-21 | 23350 | 87.1 / 103.3 | Neither stopped | Rs 55,970 |
| 2025-05-22 | 24650 | 92.2 / 118.0 | Neither stopped | Rs 49,670 |
| 2025-01-30 | 23150 | 129.9 / 130.3 | Neither stopped | Rs 49,247 |
| 2022-09-22 | 17650 | 66.5 / 91.5 | Neither stopped | Rs 40,205 |
| 2024-05-02 | 22650 | 74.4 / 56.6 | Neither stopped | Rs 37,505 |
| 2024-12-19 | 23900 | 98.7 / 76.3 | Neither stopped | Rs 37,130 |
| 2024-11-14 | 23600 | 94.1 / 93.7 | Neither stopped | Rs 35,510 |

All ten worst days are both-legs-stopped days. The worst possible ordinary day is both
legs stopped at 80%: a loss of about 0.8 × the total premium collected × quantity, plus
costs. With the highest premium in the sample (306 points) that would be about Rs 74,000
at 300 quantity. A gap through a stop can make it worse; in the sample only 5 stops were
gaps and all filled within 1% of the stop price.

### 4.4 One lot

The same base case at a fixed 65 quantity (one lot at the 2026 lot size) for the whole period:

| Measure | As modelled | Bad case (1 pt slippage, taxes, stop fills at worse of stop / bar close) |
|---|---:|---:|
| Net profit over 6.46 years | Rs 2,02,400 | Rs 1,07,374 |
| Average per year | about Rs 31,300 | about Rs 16,600 |
| Max drawdown | Rs 17,663 | Rs 22,068 |
| Worst day | −Rs 12,564 | −Rs 14,485 |
| Losing years | None | 2021 |

Modelled margin for one lot is roughly Rs 2.2–2.4L at current index levels. This is an
estimate and must be checked with a broker.

## 5. Every scenario tested

Unless stated, each table changes one thing from the base case and keeps the rest.
All use the same 331 expiry days where the rule allows a trade.

### 5.1 Stop-loss level

Plain ATM, every expiry day:

| Stop per leg | Days | Net P/L | CAGR | Max DD | Net/DD | Win | PF | Worst day | Losing years |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| No stop | 331 | Rs 2,23,054 | 2.89% | Rs 2,85,675 | 0.8 | 58.6% | 1.07 | −Rs 1,21,960 | 2020, 2022, 2023 |
| 30% | 331 | Rs 9,99,083 | 10.48% | Rs 94,825 | 10.5 | 60.7% | 1.76 | −Rs 23,273 | 2026 |
| 40% | 331 | Rs 9,61,639 | 10.17% | Rs 72,771 | 13.2 | 67.7% | 1.72 | −Rs 30,780 | none |
| 50% | 331 | Rs 10,55,960 | 10.94% | Rs 98,888 | 10.7 | 71.9% | 1.79 | −Rs 38,288 | 2023 |
| 60% | 331 | Rs 9,21,596 | 9.84% | Rs 1,14,603 | 8.0 | 70.4% | 1.67 | −Rs 45,795 | 2023 |
| 70% | 331 | Rs 9,38,847 | 9.99% | Rs 1,26,019 | 7.5 | 69.8% | 1.73 | −Rs 53,302 | 2023 |
| 80% | 331 | Rs 10,61,581 | 10.98% | Rs 76,098 | 14.0 | 65.9% | 1.87 | −Rs 60,810 | none |
| 90% | 331 | Rs 11,42,395 | 11.61% | Rs 81,007 | 14.1 | 61.6% | 2.00 | −Rs 65,419 | none |
| 100% | 331 | Rs 11,17,562 | 11.42% | Rs 87,305 | 12.8 | 59.5% | 1.92 | −Rs 66,475 | none |
| 150% | 331 | Rs 9,70,633 | 10.25% | Rs 1,15,222 | 8.4 | 49.2% | 1.58 | −Rs 58,202 | none |
| 200% | 331 | Rs 6,61,762 | 7.53% | Rs 1,64,815 | 4.0 | 50.8% | 1.28 | −Rs 60,328 | 2023 |

- **No stop is far worse** (Rs 2.2L net, Rs 2.9L drawdown, three losing years). The stop
  is what makes the strategy work.
- Every stop from 30% to 150% is profitable, between Rs 9.2L and Rs 11.4L. The ranking
  between neighbouring levels is not smooth (40% and 80% look better than 60% and 70%),
  which means differences between adjacent levels are partly noise.
- 80% to 100% gives the best profit per rupee of drawdown and no losing years. Tighter
  stops win more often but have larger drawdowns and a losing 2023.
- Very wide stops (150%, 200%) lower the profit and raise the drawdown.

### 5.2 Entry rule: which strike, and whether to skip unbalanced days

"Balance" is the cheaper leg's premium as a percentage of the dearer leg's at entry.
100% means CE and PE cost the same. Four entry rules were tested:

| Entry rule | What it does |
|---|---|
| Plain ATM | Strike nearest spot. Trade every expiry day. (Base case) |
| ATM, 70% rule | Strike nearest spot. Skip the day if the cheaper leg is under 70% of the dearer |
| ATM, 80% rule | Strike nearest spot. Skip the day if the cheaper leg is under 80% of the dearer |
| Search + fallback | Try up to 5 strikes either side of ATM for a pair that passes 80%. If none passes, trade the best-balanced pair anyway. This was the originally reported version |

At an 80% stop:

| Entry rule | Days | Net P/L | CAGR | Max DD | Net/DD | Win | PF | Losing years |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Plain ATM | 331 | Rs 10,61,581 | 10.98% | Rs 76,098 | 14.0 | 65.9% | 1.87 | none |
| ATM, 70% rule | 223 | Rs 9,13,839 | 9.78% | Rs 62,223 | 14.7 | 70.4% | 2.25 | none |
| ATM, 80% rule | 139 | Rs 7,02,984 | 7.92% | Rs 60,810 | 11.6 | 81.3% | 3.00 | none |
| Search + fallback | 331 | Rs 8,47,574 | 9.21% | Rs 73,667 | 11.5 | 61.9% | 1.69 | none |

Full stop sweep for the 70% rule:

| Stop per leg | Days | Net P/L | CAGR | Max DD | Net/DD | Win | PF | Worst day | Losing years |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| No stop | 223 | Rs 1,05,605 | 1.42% | Rs 2,63,885 | 0.4 | 58.7% | 1.04 | −Rs 1,21,960 | 2020, 2022, 2023 |
| 30% | 223 | Rs 7,46,044 | 8.31% | Rs 94,825 | 7.9 | 62.3% | 1.81 | −Rs 23,273 | 2023, 2026 |
| 40% | 223 | Rs 7,52,016 | 8.37% | Rs 77,744 | 9.7 | 70.0% | 1.81 | −Rs 30,780 | 2023, 2026 |
| 50% | 223 | Rs 8,51,362 | 9.24% | Rs 1,02,430 | 8.3 | 75.3% | 1.92 | −Rs 38,288 | 2023 |
| 60% | 223 | Rs 7,16,246 | 8.04% | Rs 1,08,179 | 6.6 | 77.1% | 1.74 | −Rs 45,795 | 2023 |
| 70% | 223 | Rs 7,47,637 | 8.33% | Rs 1,02,752 | 7.3 | 78.0% | 1.86 | −Rs 53,302 | 2023 |
| 80% | 223 | Rs 9,13,839 | 9.78% | Rs 62,223 | 14.7 | 70.4% | 2.25 | −Rs 60,810 | none |
| 90% | 223 | Rs 9,51,367 | 10.09% | Rs 70,844 | 13.4 | 63.2% | 2.32 | −Rs 65,419 | none |
| 100% | 223 | Rs 8,88,306 | 9.56% | Rs 80,395 | 11.0 | 57.8% | 2.12 | −Rs 66,475 | 2023 |
| 150% | 223 | Rs 8,65,859 | 9.37% | Rs 1,06,950 | 8.1 | 43.9% | 1.74 | −Rs 58,202 | 2020, 2023 |
| 200% | 223 | Rs 5,89,070 | 6.84% | Rs 1,39,015 | 4.2 | 51.1% | 1.34 | −Rs 59,995 | 2020, 2023 |

Full stop sweep for the 80% rule:

| Stop per leg | Days | Net P/L | CAGR | Max DD | Net/DD | Win | PF | Worst day | Losing years |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| No stop | 139 | −Rs 2,17,846 | -3.34% | Rs 3,94,997 | -0.6 | 54.7% | 0.88 | −Rs 1,21,960 | 2020, 2022, 2023, 2025 |
| 30% | 139 | Rs 6,14,343 | 7.08% | Rs 91,680 | 6.7 | 65.5% | 2.18 | −Rs 23,273 | 2023, 2026 |
| 40% | 139 | Rs 6,16,025 | 7.10% | Rs 56,468 | 10.9 | 74.1% | 2.23 | −Rs 30,780 | 2023 |
| 50% | 139 | Rs 7,22,983 | 8.10% | Rs 75,388 | 9.6 | 79.1% | 2.48 | −Rs 38,288 | 2023 |
| 60% | 139 | Rs 6,66,392 | 7.58% | Rs 65,422 | 10.2 | 82.0% | 2.32 | −Rs 45,795 | 2023 |
| 70% | 139 | Rs 7,00,544 | 7.89% | Rs 56,511 | 12.4 | 87.1% | 2.70 | −Rs 53,302 | 2023 |
| 80% | 139 | Rs 7,02,984 | 7.92% | Rs 60,810 | 11.6 | 81.3% | 3.00 | −Rs 60,810 | none |
| 90% | 139 | Rs 7,57,923 | 8.42% | Rs 60,536 | 12.5 | 68.3% | 3.54 | −Rs 59,898 | none |
| 100% | 139 | Rs 6,40,156 | 7.33% | Rs 69,765 | 9.2 | 55.4% | 2.65 | −Rs 66,475 | none |
| 150% | 139 | Rs 7,30,228 | 8.17% | Rs 63,750 | 11.5 | 43.9% | 2.13 | −Rs 21,786 | 2020 |
| 200% | 139 | Rs 5,13,838 | 6.09% | Rs 99,880 | 5.1 | 50.4% | 1.51 | −Rs 33,355 | 2020 |

Full stop sweep for search + fallback:

| Stop per leg | Days | Net P/L | CAGR | Max DD | Net/DD | Win | PF | Worst day | Losing years |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| No stop | 331 | −Rs 16,826 | -0.24% | Rs 4,36,365 | -0.0 | 56.2% | 0.99 | −Rs 1,21,960 | 2020, 2022, 2023 |
| 30% | 331 | Rs 8,89,657 | 9.57% | Rs 94,825 | 9.4 | 61.0% | 1.69 | −Rs 23,273 | 2026 |
| 40% | 331 | Rs 8,30,388 | 9.06% | Rs 73,749 | 11.3 | 68.3% | 1.63 | −Rs 30,780 | none |
| 50% | 331 | Rs 8,94,850 | 9.62% | Rs 1,17,680 | 7.6 | 73.4% | 1.68 | −Rs 38,288 | 2023 |
| 60% | 331 | Rs 7,69,434 | 8.52% | Rs 1,33,046 | 5.8 | 70.4% | 1.56 | −Rs 45,795 | 2023 |
| 70% | 331 | Rs 7,81,936 | 8.63% | Rs 1,27,907 | 6.1 | 67.4% | 1.59 | −Rs 53,302 | 2023 |
| 80% | 331 | Rs 8,47,574 | 9.21% | Rs 73,667 | 11.5 | 61.9% | 1.69 | −Rs 60,810 | none |
| 90% | 331 | Rs 8,55,210 | 9.28% | Rs 80,540 | 10.6 | 57.4% | 1.69 | −Rs 65,419 | 2020 |
| 100% | 331 | Rs 8,23,196 | 9.00% | Rs 95,760 | 8.6 | 54.7% | 1.62 | −Rs 66,475 | none |
| 150% | 331 | Rs 6,94,280 | 7.84% | Rs 1,32,720 | 5.2 | 42.9% | 1.37 | −Rs 58,202 | 2020, 2023 |
| 200% | 331 | Rs 5,01,889 | 5.97% | Rs 1,91,520 | 2.6 | 49.5% | 1.20 | −Rs 59,995 | 2020 |

Results by balance at entry (plain ATM, 80% stop):

| Cheaper leg as % of dearer at entry | Days | Net P/L | Avg/day | Win | Worst day |
|---|---:|---:|---:|---:|---:|
| below 50% | 25 | Rs 1,52,060 | Rs 6,082 | 68% | −Rs 9,760 |
| 50–60% | 32 | −Rs 3,432 | −Rs 107 | 56% | −Rs 27,832 |
| 60–70% | 51 | −Rs 886 | −Rs 17 | 51% | −Rs 29,596 |
| 70–80% | 84 | Rs 2,10,854 | Rs 2,510 | 52% | −Rs 57,628 |
| 80–90% | 74 | Rs 3,56,465 | Rs 4,817 | 78% | −Rs 53,320 |
| 90–100% | 65 | Rs 3,46,520 | Rs 5,331 | 85% | −Rs 60,810 |

- **Searching for a better-balanced strike does not help.** On the 57 days the search
  moved off ATM, the shifted strike made Rs 38,198 and plain ATM would have made
  Rs 2,52,206. Plain ATM was better in both halves of the sample.
- **Skipping unbalanced days lowers drawdown a little and gives up profit.** Well-balanced
  days (80–100%) win about 80% of the time. Days at 50–70% roughly break even. But the 25
  most unbalanced days (below 50%) were profitable, so the pattern is not clean.
- In the search + fallback version, the cheaper leg was never below 38% of the dearer. At
  plain ATM it was below 30% on one day (29.6%).
- The thresholds were examined after seeing the results. Treat the differences between
  these rules as indicative.

A related variant, the 70% rule applied with the strike search (take the first strike in
search order that passes 70%, else skip), traded 239 days for Rs 9,67,487 with a
Rs 62,223 drawdown.

### 5.3 How the stop fills

The model fills a stop at the stop price. In the minute a stop triggers, the price
usually goes further: a median of 3.8% beyond the stop, 12.5% at the 90th percentile and
43.5% at the most (measured on the originally reported run). Three fill assumptions:

- **At stop price**: the model's assumption.
- **Worse of stop / bar close**: if that minute closes above the stop, fill at the close.
- **Bar high**: fill at the highest price of that minute. The worst possible fill.

Plain ATM, every expiry day:

| Stop per leg | At stop price: Net | Max DD | Worse of stop / bar close: Net | Max DD | Bar high: Net | Max DD |
|---|---:|---:|---:|---:|---:|---:|
| 30% | Rs 9,99,083 | Rs 94,825 | Rs 7,11,406 | Rs 1,21,602 | Rs 3,84,972 | Rs 1,66,116 |
| 40% | Rs 9,61,639 | Rs 72,771 | Rs 6,94,107 | Rs 1,10,266 | Rs 3,54,888 | Rs 1,64,083 |
| 50% | Rs 10,55,960 | Rs 98,888 | Rs 8,43,752 | Rs 1,07,468 | Rs 5,29,191 | Rs 1,27,455 |
| 60% | Rs 9,21,596 | Rs 1,14,603 | Rs 7,00,522 | Rs 1,19,235 | Rs 4,03,070 | Rs 1,33,365 |
| 70% | Rs 9,38,847 | Rs 1,26,019 | Rs 7,53,994 | Rs 1,35,520 | Rs 4,93,472 | Rs 1,56,940 |
| 80% | Rs 10,61,581 | Rs 76,098 | Rs 8,51,420 | Rs 96,584 | Rs 6,03,874 | Rs 1,08,083 |
| 90% | Rs 11,42,395 | Rs 81,007 | Rs 9,68,384 | Rs 87,132 | Rs 7,52,752 | Rs 1,00,447 |
| 100% | Rs 11,17,562 | Rs 87,305 | Rs 9,49,188 | Rs 1,00,210 | Rs 7,56,073 | Rs 1,09,255 |
| 150% | Rs 9,70,633 | Rs 1,15,222 | Rs 8,24,556 | Rs 1,24,695 | Rs 6,82,415 | Rs 1,33,380 |
| 200% | Rs 6,61,762 | Rs 1,64,815 | Rs 5,59,497 | Rs 1,80,385 | Rs 4,34,823 | Rs 1,88,200 |

ATM with the 70% rule:

| Stop per leg | At stop price: Net | Max DD | Worse of stop / bar close: Net | Max DD | Bar high: Net | Max DD |
|---|---:|---:|---:|---:|---:|---:|
| 30% | Rs 7,46,044 | Rs 94,825 | Rs 5,36,965 | Rs 1,10,500 | Rs 3,01,280 | Rs 1,34,046 |
| 40% | Rs 7,52,016 | Rs 77,744 | Rs 5,57,622 | Rs 88,079 | Rs 3,06,802 | Rs 1,28,345 |
| 50% | Rs 8,51,362 | Rs 1,02,430 | Rs 6,95,319 | Rs 1,14,662 | Rs 4,68,682 | Rs 1,35,020 |
| 60% | Rs 7,16,246 | Rs 1,08,179 | Rs 5,79,396 | Rs 1,13,003 | Rs 3,60,273 | Rs 1,21,700 |
| 70% | Rs 7,47,637 | Rs 1,02,752 | Rs 6,44,091 | Rs 1,08,123 | Rs 4,57,203 | Rs 1,19,385 |
| 80% | Rs 9,13,839 | Rs 62,223 | Rs 7,65,915 | Rs 82,974 | Rs 5,93,135 | Rs 88,482 |
| 90% | Rs 9,51,367 | Rs 70,844 | Rs 8,19,413 | Rs 82,490 | Rs 6,80,138 | Rs 91,375 |
| 100% | Rs 8,88,306 | Rs 80,395 | Rs 7,55,317 | Rs 1,00,210 | Rs 6,40,364 | Rs 1,09,255 |
| 150% | Rs 8,65,859 | Rs 1,06,950 | Rs 7,64,639 | Rs 1,20,052 | Rs 6,71,661 | Rs 1,31,280 |
| 200% | Rs 5,89,070 | Rs 1,39,015 | Rs 5,07,040 | Rs 1,52,575 | Rs 4,29,769 | Rs 1,61,950 |

- Every stop level stays profitable under every fill assumption.
- Tight stops are hurt most, because they trigger more often. A 30% stop falls from
  Rs 9.99L to Rs 3.85L at the worst fill. A 90% stop falls from Rs 11.42L to Rs 7.53L.
- Under harsher fills, 90% and 100% stops hold up best. This is the main reason to prefer
  the 80–100% range over the tighter stops that look similar under ideal fills.

### 5.4 Costs

| Costs (plain ATM, 80% stop) | Days | Net P/L | CAGR | Max DD | Net/DD | Win | PF | Worst day | Losing years |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Zero slippage, Rs 100/day | 331 | Rs 12,61,031 | 12.51% | Rs 72,248 | 17.5 | 68.0% | 2.10 | −Rs 60,160 | none |
| 0.50 pt/order, Rs 100/day (base case) | 331 | Rs 10,61,581 | 10.98% | Rs 76,098 | 14.0 | 65.9% | 1.87 | −Rs 60,810 | none |
| 0.50 pt/order, Rs 250/day (adds taxes) | 331 | Rs 10,11,931 | 10.59% | Rs 78,348 | 12.9 | 65.0% | 1.82 | −Rs 60,960 | none |
| 1.00 pt/order, Rs 250/day | 331 | Rs 8,12,481 | 8.90% | Rs 87,348 | 9.3 | 62.8% | 1.62 | −Rs 61,610 | none |
| 2.00 pt/order, Rs 250/day | 331 | Rs 4,13,581 | 5.04% | Rs 1,11,645 | 3.7 | 55.9% | 1.28 | −Rs 62,910 | 2021, 2023 |
| Bad case: 1.00 pt, Rs 250 stop fills at worse of stop / bar close | 331 | Rs 6,02,320 | 6.96% | Rs 1,00,334 | 6.0 | 59.8% | 1.42 | −Rs 66,550 | none |
| Worst case: 1.00 pt, Rs 250 stop fills at bar high | 331 | Rs 3,54,774 | 4.40% | Rs 1,23,406 | 2.9 | 56.2% | 1.23 | −Rs 66,550 | 2021, 2025 |

- Each extra 0.5 point of slippage per order costs about Rs 2L over the period.
- At 2 points per order the strategy is still profitable but weak.
- Taxes and exchange charges (about Rs 150 a day) take about Rs 50,000 off the total.

### 5.5 Entry time

Plain ATM, 80% stop, exit 15:20:

| Entry time | Days | Net P/L | CAGR | Max DD | Net/DD | Win | PF | Worst day | Losing years |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 09:20 | 331 | Rs 10,61,581 | 10.98% | Rs 76,098 | 14.0 | 65.9% | 1.87 | −Rs 60,810 | none |
| 09:30 | 331 | Rs 9,29,434 | 9.91% | Rs 86,415 | 10.8 | 64.4% | 1.73 | −Rs 57,040 | none |
| 09:45 | 331 | Rs 8,51,445 | 9.24% | Rs 1,11,306 | 7.6 | 65.9% | 1.72 | −Rs 65,440 | none |
| 10:00 | 331 | Rs 6,71,061 | 7.62% | Rs 1,12,062 | 6.0 | 62.2% | 1.58 | −Rs 52,698 | 2026 |
| 10:30 | 331 | Rs 7,27,431 | 8.14% | Rs 1,45,190 | 5.0 | 63.7% | 1.69 | −Rs 47,160 | 2024 |
| 11:00 | 331 | Rs 8,02,398 | 8.82% | Rs 1,86,184 | 4.3 | 62.2% | 1.87 | −Rs 54,760 | 2024 |
| 12:00 | 331 | Rs 5,87,946 | 6.82% | Rs 1,02,062 | 5.8 | 60.4% | 1.67 | −Rs 40,156 | 2026 |
| 13:00 | 331 | Rs 4,20,250 | 5.11% | Rs 1,28,065 | 3.3 | 57.1% | 1.48 | −Rs 58,516 | 2025, 2026 |

09:20 is the best entry tested. Later entries collect less premium and have larger
drawdowns. All are profitable.

### 5.6 Exit time

Plain ATM, 80% stop, entry 09:20:

| Exit time | Days | Net P/L | CAGR | Max DD | Net/DD | Win | PF | Worst day | Losing years |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 11:00 | 331 | Rs 2,09,836 | 2.73% | Rs 80,298 | 2.6 | 54.7% | 1.23 | −Rs 38,803 | 2020, 2023 |
| 12:00 | 331 | Rs 2,58,176 | 3.30% | Rs 76,471 | 3.4 | 54.4% | 1.25 | −Rs 57,628 | 2020, 2021, 2023 |
| 13:00 | 331 | Rs 3,96,307 | 4.86% | Rs 91,195 | 4.3 | 56.2% | 1.35 | −Rs 60,810 | 2021 |
| 14:00 | 331 | Rs 6,29,694 | 7.23% | Rs 74,280 | 8.5 | 60.1% | 1.53 | −Rs 60,810 | none |
| 14:30 | 331 | Rs 8,28,105 | 9.04% | Rs 81,783 | 10.1 | 61.6% | 1.71 | −Rs 60,810 | none |
| 15:00 | 331 | Rs 10,50,375 | 10.89% | Rs 75,923 | 13.8 | 64.0% | 1.88 | −Rs 60,810 | none |
| 15:15 | 331 | Rs 10,47,688 | 10.87% | Rs 75,843 | 13.8 | 65.6% | 1.86 | −Rs 60,810 | none |
| 15:20 | 331 | Rs 10,61,581 | 10.98% | Rs 76,098 | 14.0 | 65.9% | 1.87 | −Rs 60,810 | none |
| 15:25 | 331 | Rs 10,57,848 | 10.95% | Rs 74,163 | 14.3 | 65.9% | 1.87 | −Rs 60,810 | none |

Most of the profit is made in the afternoon. Exiting before 14:30 gives up a large part
of it. Anything from 15:00 to 15:25 gives the same result.

### 5.7 One combined stop instead of a stop per leg

Exit both legs together when the total premium (CE + PE) rises to a multiple of the entry
total, checked at each minute's close and filled at the next minute's open:

| Combined stop | Days | Net P/L | CAGR | Max DD | Net/DD | Win | PF | Worst day | Losing years |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Exit both legs when CE+PE reaches 1.2x the entry total | 331 | Rs 6,89,991 | 7.80% | Rs 1,30,770 | 5.3 | 35.6% | 1.41 | −Rs 17,680 | 2023 |
| Exit both legs when CE+PE reaches 1.3x the entry total | 331 | Rs 6,49,130 | 7.41% | Rs 1,70,905 | 3.8 | 43.2% | 1.32 | −Rs 27,855 | 2023 |
| Exit both legs when CE+PE reaches 1.5x the entry total | 331 | Rs 5,50,971 | 6.46% | Rs 2,35,695 | 2.3 | 51.4% | 1.22 | −Rs 43,885 | 2022, 2023 |
| Exit both legs when CE+PE reaches 2.0x the entry total | 331 | Rs 3,49,647 | 4.35% | Rs 2,35,240 | 1.5 | 56.8% | 1.12 | −Rs 73,075 | 2020, 2022, 2023 |

A combined stop is worse than per-leg stops at every level, with two to three times the
drawdown. It also needs the position to be watched, which per-leg stop orders do not.

### 5.8 Strangles instead of a straddle

Selling out-of-the-money options instead of ATM: CE a set distance above the centre
strike, PE the same distance below. These rows use the search + fallback entry rule and
show net profit by stop level:

| Structure | 50% stop | 70% stop | 80% stop | 90% stop | 100% stop |
|---|---:|---:|---:|---:|---:|
| Straddle (ATM) | Rs 8,94,850 | Rs 7,81,936 | Rs 8,47,574 | Rs 8,55,210 | Rs 8,23,196 |
| Strangle, 100 points out | Rs 5,17,802 | Rs 5,98,907 | Rs 6,25,094 | Rs 5,44,245 | Rs 6,17,756 |
| Strangle, 200 points out | Rs 1,29,766 | Rs 2,69,706 | Rs 3,26,144 | Rs 3,01,113 | Rs 3,38,905 |
| Strangle, 300 points out | Rs 26,116 | Rs 89,619 | Rs 1,14,461 | Rs 1,46,075 | Rs 1,52,313 |

At an 80% stop:

| Structure | Net P/L | CAGR | Max DD | Win | PF |
|---|---:|---:|---:|---:|---:|
| Straddle (ATM) | Rs 8,47,574 | 9.21% | Rs 73,667 | 61.9% | 1.69 |
| Strangle, 100 points out | Rs 6,25,094 | 7.17% | Rs 55,431 | 55.6% | 2.08 |
| Strangle, 200 points out | Rs 3,26,144 | 4.07% | Rs 27,141 | 51.4% | 2.22 |
| Strangle, 300 points out | Rs 1,14,461 | 1.53% | Rs 19,954 | 38.7% | 1.74 |

The further out the strikes, the lower both the profit and the drawdown. The straddle
earns the most at every stop level. A percentage stop on a cheap option is only a few
points away, so far strikes get stopped by ordinary noise.

A separate variant sold whichever strikes had a premium of Rs 5–10 on each side, one lot,
with a 100% stop. It made Rs 6,299 over the period and is not worth trading.

### 5.9 Trading every day instead of only expiry day

The same straddle sold every trading day on the current week's contract (1,573 days),
no balance filter, about 300 quantity, on a Rs 10L reference capital:

| Stop per leg | Net P/L | CAGR | Max DD | Profit from the 331 expiry days | Profit from the other 1,242 days |
|---|---:|---:|---:|---:|---:|
| 20% | Rs 10,48,326 | 11.75% | Rs 2,93,983 | Rs 8,11,967 | Rs 2,36,359 |
| 40% | Rs 10,64,310 | 11.88% | Rs 3,88,168 | Rs 9,50,467 | Rs 1,13,843 |
| 50% | Rs 15,57,357 | 15.66% | Rs 3,50,852 | Rs 10,44,140 | Rs 5,13,217 |

Most of the profit comes from expiry day. The other four days of the week add little
profit and most of the drawdown (Rs 2.9–3.9L against under Rs 1L for expiry day alone).
Every one of these lost money in 2023 and in 2026 to June. Note: 15 of these non-expiry
days in March–April 2026 used a monthly contract because weekly data was missing.

## 6. Results by market condition

All for the base case (plain ATM, 80% stop). These describe when the strategy made and
lost money. Except for the first two, they are known only after the day is over and
cannot be used as entry filters.

### 6.1 Premium collected (known at entry)

| Straddle premium as % of spot | Days | Net P/L | Avg/day | Win | Worst day |
|---|---:|---:|---:|---:|---:|
| below 0.35% | 18 | −Rs 13,603 | −Rs 756 | 56% | −Rs 20,968 |
| 0.35–0.45% | 88 | Rs 23,368 | Rs 266 | 57% | −Rs 27,832 |
| 0.45–0.60% | 113 | Rs 4,72,724 | Rs 4,183 | 73% | −Rs 30,676 |
| 0.60–0.80% | 67 | Rs 1,39,393 | Rs 2,080 | 61% | −Rs 39,844 |
| 0.80% and above | 45 | Rs 4,39,698 | Rs 9,771 | 76% | −Rs 60,810 |

Days with a low premium (under 0.45% of spot, 106 days) made almost nothing in total.
Most of the profit came from days with a premium above 0.45% of spot. This could be used
as a filter but has not been tested as one, and the cut-offs were chosen after the fact.

### 6.2 Opening gap (known at entry)

| Opening gap vs previous close | Days | Net P/L | Avg/day | Win | Worst day |
|---|---:|---:|---:|---:|---:|
| under 0.2% | 124 | Rs 3,83,424 | Rs 3,092 | 64% | −Rs 37,276 |
| 0.2–0.5% | 112 | Rs 3,74,912 | Rs 3,347 | 67% | −Rs 53,320 |
| 0.5–1.0% | 67 | Rs 2,41,901 | Rs 3,610 | 70% | −Rs 29,596 |
| over 1.0% | 28 | Rs 61,343 | Rs 2,191 | 61% | −Rs 60,810 |

The size of the opening gap makes little difference.

### 6.3 How far NIFTY moved from 09:20 to 15:20

| Spot move 09:20 to 15:20 | Days | Net P/L | Avg/day | Win | Worst day |
|---|---:|---:|---:|---:|---:|
| under 0.25% | 93 | Rs 9,90,153 | Rs 10,647 | 72% | −Rs 37,276 |
| 0.25–0.50% | 94 | Rs 2,43,648 | Rs 2,592 | 61% | −Rs 25,960 |
| 0.50–0.75% | 55 | −Rs 94,445 | −Rs 1,717 | 60% | −Rs 60,810 |
| 0.75–1.00% | 42 | −Rs 37,748 | −Rs 899 | 64% | −Rs 53,320 |
| 1.00–1.50% | 27 | −Rs 918 | −Rs 34 | 70% | −Rs 39,844 |
| over 1.50% | 20 | −Rs 39,110 | −Rs 1,956 | 75% | −Rs 57,628 |

### 6.4 NIFTY's intraday range from 09:20 to 15:20

| Spot high–low range 09:20 to 15:20 | Days | Net P/L | Avg/day | Win | Worst day |
|---|---:|---:|---:|---:|---:|
| under 0.5% | 38 | Rs 5,25,129 | Rs 13,819 | 82% | −Rs 4,849 |
| 0.5–0.75% | 91 | Rs 6,65,060 | Rs 7,308 | 70% | −Rs 25,084 |
| 0.75–1.0% | 68 | Rs 1,31,668 | Rs 1,936 | 62% | −Rs 28,552 |
| 1.0–1.5% | 83 | Rs 1,32,112 | Rs 1,592 | 65% | −Rs 37,276 |
| 1.5–2.0% | 35 | −Rs 2,84,397 | −Rs 8,126 | 49% | −Rs 60,810 |
| over 2.0% | 16 | −Rs 1,07,992 | −Rs 6,750 | 62% | −Rs 57,628 |

The strategy earns on quiet days and loses on wide-range days. Days with a range above
1.5% (51 days, about one in six) lost Rs 3.9L between them.

### 6.5 Expiry weekday and type

| Expiry weekday | Days | Net P/L | Avg/day | Win | Worst day |
|---|---:|---:|---:|---:|---:|
| Monday (holiday-shifted) | 2 | Rs 13,493 | Rs 6,747 | 100% | Rs 3,933 |
| Tuesday | 33 | Rs 1,41,731 | Rs 4,295 | 73% | −Rs 60,810 |
| Wednesday (holiday-shifted) | 13 | Rs 1,39,655 | Rs 10,743 | 69% | −Rs 6,856 |
| Thursday | 283 | Rs 7,66,701 | Rs 2,709 | 65% | −Rs 57,628 |

| Era | Days | Net P/L | Avg/day | Win | Worst day |
|---|---:|---:|---:|---:|---:|
| Thursday expiry (Jan 2020 – Aug 2025) | 296 | Rs 9,06,356 | Rs 3,062 | 65% | −Rs 57,628 |
| Tuesday expiry (Sep 2025 – Jun 2026) | 35 | Rs 1,55,224 | Rs 4,435 | 74% | −Rs 60,810 |

| Type of expiry | Days | Net P/L | Avg/day | Win | Worst day |
|---|---:|---:|---:|---:|---:|
| Weekly-only expiry | 254 | Rs 8,06,564 | Rs 3,175 | 67% | −Rs 60,810 |
| Last expiry of the month | 77 | Rs 2,55,017 | Rs 3,312 | 62% | −Rs 26,332 |

The Tuesday-expiry period is only 35 trades. It is profitable so far, but too short to
say whether the change of expiry day made any difference.

## 7. CE and PE at entry

At the plain ATM strike at 09:20:

- PE is the dearer leg on 183 of 331 days (55.3%), CE on 148 (44.7%).
- Median premiums: CE 48.9 points, PE 50.5 points.
- Which is dearer mostly depends on whether spot is above or below the strike. After
  removing that effect the PE is richer by about 3 points on a typical day.
- The cheaper leg is under 80% of the dearer on 192 days, under 70% on 108, under 50% on
  25 and under 30% on 1.
- Stops hit: PE on 165 days, CE on 137 days.

## 8. Is it really "no monitoring"?

What has to be done on an expiry day:

1. At 09:20, find the strike nearest spot and sell the CE and PE.
2. Immediately place a stop-loss buy order on each leg at 1.8 × its fill price.
3. At 15:20, buy back any leg still open and cancel any stop order that did not trigger.

Nothing is needed between steps 2 and 3. Points that need care in live trading and are
not captured by the backtest:

- The backtest assumes the stop price is a multiple of the 09:20 bar's open. Live, it has
  to be set from the actual fill price.
- Exchange stop orders on options are stop-limit orders. If the limit is set too tight,
  the order can trigger and not fill in a fast market, leaving the leg open with no stop.
- Step 3 can be left to the broker's automatic intraday square-off, but its timing and
  charges vary by broker.
- If one leg is stopped, margin on the remaining leg rises because the hedge benefit is gone.

## 9. Known weaknesses

1. **Stop fills.** The largest uncertainty. See sections 5.3 and 5.4.
2. **Sample size.** 331 trades, of which 61 produce all the profit and 32 produce most of the loss.
3. **2024 is about a third of the profit.**
4. **Parameter choice.** The 80% stop and the entry rule were picked after looking at
   sweeps. Neighbouring settings give similar results, which is reassuring, but the best
   row of any sweep overstates what to expect.
5. **Margin is modelled**, not the exchange's SPAN margin, so CAGR could be higher or lower.
6. **Taxes are not in the base numbers.**
7. **Tail risk.** A short straddle has unlimited loss in principle. Stops limit it only if
   they fill. A large gap during the day (news, circuit, exchange halt) can jump the stop.
   The sample includes March 2020 but no event where trading halted intraday.
8. **Regime.** Expiry-day rules have changed repeatedly (expiry weekday, lot sizes, fewer
   weekly contracts, higher margins on expiry day). The Tuesday period has 35 trades.
9. **Liquidity at size.** 300 quantity is small against ATM expiry-day volume, so fills
   at this size are realistic. Much larger size is untested.
10. **Three expiry days in 2026 have no data** and are missing from the sample.

## 10. Not tested

- Any filter based on VIX, premium level, trend or the previous day's range.
- Moving the surviving leg's stop to cost after the first leg is stopped.
- Re-entering after a stop.
- Buying far out-of-the-money options as a hedge (iron fly) with these stops. A no-stop
  iron condor on expiry day was tested separately and lost heavily.
- A profit target.
- Indices other than NIFTY and SENSEX. SENSEX is covered in section 12, on 20 months of data.
- Position sizing rules, compounding, or scaling with capital.
- Stop-limit orders that fail to fill.

## 11. How this compares with the other strategies tested in the same project

| Strategy | CAGR | Max DD | Monitoring needed |
|---|---:|---:|---|
| Expiry-day ATM straddle, 80% stop (this report) | 11.0% as modelled, about 7% in the bad case | Rs 0.76–1.00L on Rs 11.07L | None between entry and exit |
| Weekly adjusted straddle, hourly checks, 1 lot | 13.19% | Rs 42,159 on about Rs 6.5L | About 6 adjustments a week |
| Weekly adjusted straddle, 3 checks a day, 1 lot | 12.54% | Rs 56,768 on about Rs 6.5L | About 3 adjustments a week |
| Every-day intraday straddle, 50% stop | 15.66% | Rs 3,50,852 on Rs 10L | None, but 35% drawdown |
| Short option on a 25-period moving-average signal, held overnight | 13.8–14.9% | Rs 3.1–3.9L on Rs 10L | Signal monitoring |
| Iron condors, directional intraday signals, "human-compatible" 15-minute-check set | Negative or near zero | | |

Capital bases differ between rows, so compare drawdown as a share of capital, not CAGR alone.

## 12. SENSEX and NIFTY side by side, October 2024 to June 2026

The same base case (plain ATM, 80% stop per leg, 09:20 to 15:20, expiry day only) run on
both indices from the first date SENSEX option data exists.

### 12.1 Setup

| Item | NIFTY | SENSEX |
|---|---|---|
| Exchange | NSE | BSE |
| Window | 10 Oct 2024 – 16 Jun 2026 | 4 Oct 2024 – 12 Mar 2026, plus 30 Apr 2026 |
| Strike interval | 50 points | 100 points |
| Quantity | 300 (325 in 2026) | 100 |
| Contract value at that quantity | about Rs 73L | about Rs 80L |
| Modelled peak margin (capital) | Rs 11,06,950 | Rs 11,15,400 |
| Slippage per order | 0.50 points | 0.50 points |
| Brokerage | Rs 100 a day | Rs 100 a day |
| Median premium collected | 113 points (0.45% of spot) | 390 points (0.50% of spot) |

The two positions are about the same size in rupees, so the rupee results are comparable.
SENSEX is about 3.3 times NIFTY in index points, so 0.50 points of slippage is a
proportionally smaller cost on SENSEX. Section 12.4 tests 1.5 and 3.0 points.

### 12.2 Expiry days

The two indices never share a regular expiry weekday in this window:

| Period | NIFTY expiry | SENSEX expiry |
|---|---|---|
| Oct – Dec 2024 | Thursday | Friday |
| Jan – Aug 2025 | Thursday | Tuesday |
| Sep 2025 onwards | Tuesday | Thursday |

Holiday weeks move an expiry one day earlier. That put both expiries on the same day
twice: 31 October 2024 and 14 November 2024.

Data gaps in this window:

- SENSEX has no contract folder for 25 October 2024 or for the five weeks between
  12 March and 23 April 2026.
- Eight more SENSEX expiries cannot be tested. Seven (7, 14, 21, 27 May and 4, 11, 18 June
  2026) have no bars on expiry day. On 23 April 2026 the data has no strikes near the
  money (highest strike 76,800, spot 77,867).
- NIFTY has the same problem on three days (5 May, 12 May, 9 June 2026).
- Result: 82 NIFTY days and 76 SENSEX days tested. SENSEX has only one tested day after
  mid-March 2026.

On the days tested the data is complete: at most 1 missing minute bar per leg, and the
ATM options trade more than 10,000 times the test quantity in the 09:20 minute alone.

### 12.3 Results

| Measure | NIFTY | SENSEX |
|---|---:|---:|
| Days traded | 82 | 76 |
| Net profit | Rs 3,67,795 | −Rs 12,623 |
| CAGR on modelled margin | 18.41% | −0.67% |
| Max drawdown | Rs 73,448 (6.6%) | Rs 1,12,379 (10.1%) |
| Winning days | 67.1% | 64.5% |
| Profit factor | 1.79 | 0.98 |
| Average per day | Rs 4,485 | −Rs 166 |
| Best day | Rs 76,551 | Rs 80,771 |
| Worst day | −Rs 60,810 | −Rs 62,396 |
| Net as % of premium collected | 11.7% | −0.2% |
| Longest losing streak | 5 | 3 |
| 2024 (Oct–Dec) | Rs 1,31,754 | Rs 18,295 |
| 2025 | Rs 1,36,913 | Rs 43,470 |
| 2026 (to June) | Rs 99,127 | −Rs 74,387 |

NIFTY made money in this window. SENSEX broke even with a larger drawdown.

By period:

| Period | NIFTY days | NIFTY net | SENSEX days | SENSEX net |
|---|---:|---:|---:|---:|
| Oct – Dec 2024 | 12 | Rs 1,31,754 | 12 | Rs 18,295 |
| Jan – Aug 2025 | 35 | Rs 80,816 | 35 | Rs 9,440 |
| Sep 2025 – Mar 2026 | 30 | Rs 1,15,801 | 28 | −Rs 9,349 |
| Apr – Jun 2026 | 5 | Rs 39,423 | 1 | −Rs 31,008 |

SENSEX is behind NIFTY in every period, whichever weekday it expired on. NIFTY
restricted to only the 75 weeks in which SENSEX was also tested still makes Rs 3,49,632,
so the missing SENSEX weeks do not explain the difference.

What happens on the day:

| Outcome | NIFTY days | NIFTY net | SENSEX days | SENSEX net |
|---|---:|---:|---:|---:|
| Neither stopped | 19 (23.2%) | Rs 6,15,743 | 14 (18.4%) | Rs 4,83,944 |
| Only CE stopped | 20 (24.4%) | Rs 48,677 | 22 (28.9%) | Rs 34,359 |
| Only PE stopped | 30 (36.6%) | Rs 1,12,203 | 23 (30.3%) | Rs 1,00,471 |
| Both legs stopped | 13 (15.9%) | −Rs 4,08,829 | 17 (22.4%) | −Rs 6,31,396 |

The difference is the whipsaw day. SENSEX had both legs stopped on 22.4% of days against
15.9% for NIFTY (and 9.7% for NIFTY over the full six years), and fewer days where neither
stop was hit. The two indices had almost the same median intraday range (0.75% and 0.77%)
and collected a similar premium relative to that range, so SENSEX was not obviously more
volatile or cheaper. Its stops were simply hit more often in this sample.

### 12.4 Stop level, fills, entry rule and entry time

Stop level:

| Stop per leg | NIFTY net | NIFTY max DD | SENSEX net | SENSEX max DD |
|---|---:|---:|---:|---:|
| No stop | Rs 4,21,909 | Rs 2,01,267 | Rs 2,37,417 | Rs 1,78,230 |
| 30% | Rs 3,06,253 | Rs 94,825 | Rs 1,94,286 | Rs 58,622 |
| 40% | Rs 2,85,409 | Rs 66,332 | Rs 2,64,964 | Rs 71,520 |
| 50% | Rs 4,04,315 | Rs 78,432 | Rs 1,77,258 | Rs 86,185 |
| 60% | Rs 3,86,714 | Rs 88,133 | Rs 1,65,267 | Rs 97,235 |
| 70% | Rs 3,30,359 | Rs 81,068 | Rs 54,975 | Rs 90,378 |
| 80% | Rs 3,67,795 | Rs 73,448 | −Rs 12,623 | Rs 1,12,379 |
| 90% | Rs 4,55,930 | Rs 81,007 | Rs 41,278 | Rs 1,15,776 |
| 100% | Rs 4,62,797 | Rs 83,046 | −Rs 78,763 | Rs 1,43,970 |
| 150% | Rs 5,20,626 | Rs 60,674 | Rs 44,793 | Rs 1,54,068 |

On SENSEX the tighter stops (30–60%) were profitable and the wider ones (70% and up) were
not. On NIFTY in the same window every level was profitable. The SENSEX pattern is the
opposite of what the six-year NIFTY test and the fill tests favour, and it comes from 76
trades, so it should not be used to pick a SENSEX stop.

Fills and costs at the 80% stop. SENSEX slippage is shown at 1.5 and 3.0 points, which are
the same share of premium as 0.5 and 1.0 points on NIFTY:

| Assumption | NIFTY net | NIFTY max DD | SENSEX net | SENSEX max DD |
|---|---:|---:|---:|---:|
| As modelled: fill at stop price, 0.5 point slippage | Rs 3,67,795 | Rs 73,448 | −Rs 12,623 | Rs 1,12,379 |
| Slippage scaled to premium (NIFTY 0.5, SENSEX 1.5 points) | Rs 3,67,795 | Rs 73,448 | −Rs 43,023 | Rs 1,24,713 |
| Double that slippage (NIFTY 1.0, SENSEX 3.0 points) | Rs 3,17,745 | Rs 75,098 | −Rs 88,623 | Rs 1,57,713 |
| Stop fills at worse of stop price and bar close | Rs 2,97,035 | Rs 96,584 | −Rs 77,500 | Rs 1,52,468 |
| Stop fills at bar high | Rs 2,12,059 | Rs 1,08,083 | −Rs 2,22,118 | Rs 2,47,361 |
| Bad case: doubled slippage, Rs 250 a day, worse of stop / bar close | Rs 2,34,685 | Rs 1,00,334 | −Rs 1,64,900 | Rs 2,15,313 |
| Worst case: doubled slippage, Rs 250 a day, bar high | Rs 1,49,709 | Rs 1,23,406 | −Rs 3,09,518 | Rs 3,24,106 |

In the minute a stop triggers, SENSEX options run further past it than NIFTY options do:
a median 4.6% beyond the stop and 18.5% at the 90th percentile, against 4.0% and 13.2%
for NIFTY.

Entry rule at the 80% stop:

| Entry rule | NIFTY days | NIFTY net | SENSEX days | SENSEX net |
|---|---:|---:|---:|---:|
| Plain ATM | 82 | Rs 3,67,795 | 76 | −Rs 12,623 |
| ATM, 70% rule | 61 | Rs 4,29,663 | 72 | −Rs 65,435 |
| ATM, 80% rule | 45 | Rs 2,77,645 | 51 | −Rs 75,365 |
| Search + fallback | 82 | Rs 2,80,285 | 76 | Rs 21,145 |

Skipping unbalanced days did not help on SENSEX. SENSEX straddles are better balanced at
entry in any case: the cheaper leg was below 70% of the dearer on 4 of 76 days, against 21
of 82 for NIFTY, because a 100-point strike interval is a smaller share of the index.

Entry time at the 80% stop:

| Entry time | NIFTY net | NIFTY max DD | SENSEX net | SENSEX max DD |
|---|---:|---:|---:|---:|
| 09:20 | Rs 3,67,795 | Rs 73,448 | −Rs 12,623 | Rs 1,12,379 |
| 09:30 | Rs 2,75,722 | Rs 77,343 | Rs 50,409 | Rs 1,32,896 |
| 09:45 | Rs 2,22,492 | Rs 99,247 | Rs 1,62,786 | Rs 1,14,629 |
| 10:00 | Rs 2,69,763 | Rs 1,10,229 | −Rs 73,927 | Rs 2,71,305 |
| 11:00 | Rs 1,29,003 | Rs 1,44,585 | Rs 3,03,115 | Rs 71,828 |

SENSEX results swing from −Rs 0.74L to +Rs 3.03L between neighbouring entry times with no
pattern. That is what a result with no stable edge looks like at this sample size.

### 12.5 CE and PE at entry

| Measure | NIFTY | SENSEX |
|---|---:|---:|
| Days CE dearer | 44 | 43 |
| Days PE dearer | 38 | 33 |
| Median CE premium | 61.2 | 198.9 |
| Median PE premium | 56.1 | 194.6 |
| Median balance (cheaper as % of dearer) | 82% | 85% |
| Days below 70% | 21 | 4 |
| Days below 50% | 4 | 0 |
| Days below 30% | 0 | 0 |

In this window the CE was the dearer leg slightly more often on both indices, the reverse
of the six-year NIFTY figure (PE dearer on 55% of days).

### 12.6 Trading both

One trade on each index on its own expiry day, so two trades in most weeks:

| Measure | NIFTY only | Both |
|---|---:|---:|
| Trades | 82 | 158 on 156 days |
| Net profit | Rs 3,67,795 | Rs 3,55,172 |
| Max drawdown | Rs 73,448 | Rs 1,53,435 |
| Net/DD | 5.0 | 2.3 |
| Profit factor | 1.79 | 1.31 |
| CAGR if capital is the larger margin (Rs 11.15L) | 18.41% | 17.62% |
| CAGR if capital is both margins (Rs 22.22L) | | 9.10% |
| Bad case net (doubled slippage, taxes, worse of stop / bar close) | Rs 2,34,685 | Rs 69,784 |

Because the two expiries fall on different days, one pool of capital can serve both,
except on the two holiday weeks where they coincided. In the 75 weeks where both traded,
the weekly results were weakly negatively correlated (−0.26): both won in 33 weeks and
both lost in 10. That is useful in principle, but adding SENSEX added no profit and
doubled the drawdown, so in this sample NIFTY alone was better.

### 12.7 How much to read into this

- **The window is short.** 82 and 76 trades. The uncertainty on each total is roughly
  ±Rs 2.1–2.2L (one standard error), so SENSEX at about zero and NIFTY at Rs 3.7L are
  not far apart statistically. The NIFTY result in this window is itself only about 1.8
  standard errors above zero.
- **What can be said:** over these 20 months there is no evidence that the strategy works
  on SENSEX, and its results are unstable across stop levels and entry times. The NIFTY
  result in the same window is consistent with its six-year record.
- **What cannot be said:** that the strategy fails on SENSEX in general. More data is
  needed, and the last three months of SENSEX data are mostly missing.
- **Lot size:** the test uses 100 quantity for SENSEX. The BSE lot size should be checked
  before sizing a live position.

### 12.8 The 50% stop on both indices

Same window and rules as above with the stop at 1.5 times the entry price of each leg.

| Measure | NIFTY 50% | NIFTY 80% | SENSEX 50% | SENSEX 80% |
|---|---:|---:|---:|---:|
| Days traded | 82 | 82 | 76 | 76 |
| Net profit | Rs 4,04,315 | Rs 3,67,795 | Rs 1,77,258 | −Rs 12,623 |
| CAGR on modelled margin | 20.13% | 18.41% | 9.05% | −0.67% |
| Max drawdown | Rs 78,432 | Rs 73,448 | Rs 86,185 | Rs 1,12,379 |
| Net/DD | 5.2 | 5.0 | 2.1 | −0.1 |
| Winning days | 72.0% | 67.1% | 65.8% | 64.5% |
| Profit factor | 1.95 | 1.79 | 1.31 | 0.98 |
| Worst day | −Rs 38,288 | −Rs 60,810 | −Rs 47,075 | −Rs 62,396 |
| Longest losing streak | 3 | 5 | 3 | 3 |
| Days both legs stopped | 21 | 13 | 24 | 17 |
| Days neither stopped | 10 | 19 | 9 | 14 |
| 2024 (Oct–Dec) | Rs 1,68,435 | Rs 1,31,754 | Rs 1,23,823 | Rs 18,295 |
| 2025 | Rs 1,69,872 | Rs 1,36,913 | Rs 48,353 | Rs 43,470 |
| 2026 (to June) | Rs 66,009 | Rs 99,127 | Rs 5,082 | −Rs 74,387 |

With a 50% stop both legs are stopped more often, but each stopped leg loses less, and the
worst day is smaller. In this window that trade-off helped on both indices, and by much
more on SENSEX.

Fill and cost sensitivity at the 50% stop:

| Assumption | NIFTY net | NIFTY max DD | SENSEX net | SENSEX max DD |
|---|---:|---:|---:|---:|
| As modelled: fill at stop price, 0.5 point slippage | Rs 4,04,315 | Rs 78,432 | Rs 1,77,258 | Rs 86,185 |
| Slippage scaled to premium (NIFTY 0.5, SENSEX 1.5 points) | Rs 4,04,315 | Rs 78,432 | Rs 1,46,858 | Rs 89,321 |
| Double that slippage (NIFTY 1.0, SENSEX 3.0 points) | Rs 3,54,265 | Rs 82,982 | Rs 1,01,258 | Rs 96,574 |
| Stop fills at worse of stop price and bar close | Rs 3,15,084 | Rs 87,174 | Rs 72,634 | Rs 1,05,836 |
| Stop fills at bar high | Rs 2,11,926 | Rs 1,01,726 | −Rs 1,71,143 | Rs 2,54,610 |
| Bad case: doubled slippage, Rs 250 a day, worse of stop / bar close | Rs 2,52,734 | Rs 92,774 | −Rs 14,766 | Rs 1,55,361 |
| Worst case: doubled slippage, Rs 250 a day, bar high | Rs 1,49,576 | Rs 1,07,326 | −Rs 2,58,543 | Rs 3,23,610 |

A 50% stop triggers more often (91 NIFTY stops and 89 SENSEX stops against 76 and 78 at
80%), so it depends more on how stops fill. In the minute a 50% stop triggers, the price
runs a median 6.1% past it on NIFTY and 6.7% on SENSEX, and 17.0% and 29.4% at the 90th
percentile. The SENSEX profit does not survive the bad case.

By period at the 50% stop:

| Period | NIFTY days | NIFTY net | SENSEX days | SENSEX net |
|---|---:|---:|---:|---:|
| Oct – Dec 2024 | 12 | Rs 1,68,435 | 12 | Rs 1,23,823 |
| Jan – Aug 2025 | 35 | Rs 1,40,876 | 35 | Rs 52,333 |
| Sep 2025 – Mar 2026 | 30 | Rs 95,008 | 28 | Rs 20,594 |
| Apr – Jun 2026 | 5 | −Rs 4 | 1 | −Rs 19,492 |

Seventy percent of the SENSEX profit at this stop comes from the first three months
(12 trades). SENSEX is weaker in each later period.

Trading both at the 50% stop:

| Case | Net profit | CAGR on Rs 11.15L | Max DD | Net/DD |
|---|---:|---:|---:|---:|
| NIFTY only, as modelled | Rs 4,04,315 | 20.13% | Rs 78,432 | 5.2 |
| Both, as modelled | Rs 5,81,573 | 28.04% | Rs 1,12,127 | 5.2 |
| NIFTY only, bad case | Rs 2,52,734 | 12.88% | Rs 92,774 | 2.7 |
| Both, bad case | Rs 2,37,968 | 12.07% | Rs 1,73,801 | 1.4 |
| Both, worst case | −Rs 1,08,967 | −5.88% | Rs 3,42,649 | −0.3 |

As modelled, adding SENSEX at a 50% stop raises profit and keeps the same profit per rupee
of drawdown. In the bad case it adds nothing and nearly doubles the drawdown.

How this fits the six-year NIFTY test (section 5): there the 50% stop made Rs 10,55,960
against Rs 10,61,581 for the 80% stop, with a larger drawdown (Rs 98,888 against
Rs 76,098), a losing 2023, and a bigger fall under the worst fill (to Rs 5,29,191 against
Rs 6,03,874). So over six years the two stops earn about the same and 80% is the steadier
of the two. The better 50% result in this 20-month window is within the noise of 76 to 82
trades (one standard error on each total is about Rs 1.8–1.9L).

### 12.9 Why SENSEX did worse than NIFTY

Base case (80% stop), same window. The gap is Rs 3,80,418 (NIFTY Rs 3,67,795, SENSEX
−Rs 12,623). It splits into two roughly equal parts:

| Part of the gap | NIFTY | SENSEX | Gap |
|---|---:|---:|---:|
| Result with no stop at all (premium kept after holding both legs to 15:20) | Rs 4,21,909 | Rs 2,37,417 | Rs 1,84,492 |
| Effect of adding the 80% stops | −Rs 54,114 | −Rs 2,50,040 | Rs 1,95,926 |
| Result with stops | Rs 3,67,795 | −Rs 12,623 | Rs 3,80,418 |

**Part 1: SENSEX days finished a little further from the strike.** SENSEX collected
slightly more premium (0.55% of spot against 0.52%), but its expiry days ended further
from the strike on average (0.50% of spot against 0.45%). Held to 15:20 with no stop,
SENSEX kept 8% of the premium and NIFTY kept 15%. The difference comes from a few large
one-way days, three of them in the first three months (22 November, 13 December and
20 December 2024, together −Rs 1,37,609). The typical day was the same on both: the
median finish was 0.75 and 0.76 times the premium away from the strike.

**Part 2: more SENSEX stops were hit on legs that later came back.**

| Stop behaviour | NIFTY | SENSEX |
|---|---:|---:|
| Stops hit | 76 | 79 |
| Days both legs were stopped | 13 | 17 |
| Average loss on a both-stopped day | −Rs 31,448 | −Rs 37,141 |
| Stops on a leg that finished the day below its entry price (stop not needed) | 26 (34%) | 35 (44%) |
| Cost of those stops compared with holding | Rs 7,78,607 | Rs 12,14,847 |
| Stops on a leg that finished above the stop (stop helped) | 31 (41%) | 34 (43%) |
| Saved by those stops compared with holding | Rs 8,56,036 | Rs 10,66,573 |
| Stops where that minute closed back below the stop price | 45 (59%) | 52 (66%) |
| Stops hit when spot had moved under 0.10% against the leg | 3 (4%) | 7 (9%) |

On SENSEX nine more stops were hit on legs that would have been profitable if held, and
there were four more days with both legs stopped.

**What is not the reason.** Each of these was checked and is the same for both indices:

| Check | NIFTY | SENSEX |
|---|---:|---:|
| Median intraday range on its expiry days | 0.75% | 0.77% |
| Premium collected as a multiple of that day's range (median) | 0.63 | 0.62 |
| Spot move needed to trigger a stop (median) | 0.29% | 0.31% |
| Days spot moved 0.30% one way from 09:20 and then finished back at or through the 09:20 price | 23% | 24% |
| Days spot went at least 0.3 times the premium both up and down | 48% | 47% |
| Median 1-minute price range of the ATM options, 09:20 to 09:45 | 12.2% | 12.2% |
| Balance at entry (median cheaper leg as % of dearer) | 82% | 85% |
| First stop hit before 09:45 (share of all days) | 30% | 34% |

- The two indices move almost identically. Their 09:20 to 15:20 moves have a correlation
  of 0.993 over the 421 days in the window.
- The expiry weekday is not the reason. SENSEX expired on Tuesday while NIFTY expired on
  Thursday, then the two swapped in September 2025, and SENSEX was behind in both periods.
- There is no "pinning" advantage for NIFTY. Over six years NIFTY moved the same amount
  from 09:20 to 15:20 on its expiry days (mean 0.578%) as on other days (0.578%).
- Liquidity is not the reason at this size. SENSEX ATM options trade about half the NIFTY
  volume, which is still thousands of times the test quantity every minute.

One possible small contributor is that SENSEX option prices are slightly more jumpy: more
stops were hit with spot barely moved (7 against 3), more were wicks (66% against 59%),
and the price ran further past the stop in the trigger minute (18.5% against 13.2% at the
90th percentile). These are small counts and do not explain the gap by themselves.

**Conclusion.** No structural reason was found. The gap comes from a handful of days:
four extra both-legs-stopped days and three large one-way days. Removing the three worst
days from each index gives NIFTY Rs 5,19,201 and SENSEX Rs 1,55,713. A random relabelling
test gives about an 11% chance of a gap this large if the two indices had the same true
result, so this is most likely an unlucky sample for SENSEX, possibly made slightly worse
by jumpier option prices.

One caution against dismissing it entirely: in six years of NIFTY history, no stretch of
76 consecutive expiries did as badly as the SENSEX result (the worst NIFTY stretch made
Rs 67,547, the median Rs 2,42,958). So SENSEX may be somewhat worse for this strategy.
Twenty months cannot settle it either way.

