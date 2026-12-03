# Backtesting

Every strategy in this repo lives here: the runner scripts, the generated
results, and the index that ties them together.

The layout has one rule — **`python/<family>/` and `results/<family>/` mirror
each other**. Find a strategy in one and you know where its output is.

```
backtesting/
  docs/
    dataset-reference.md      data schema, lot-size eras, expiry-day history
    results/                  one index doc per strategy family
  python/
    _template/example.py      copy this to start a new strategy
    <family>/                 runner scripts
    legacy/                   archived, does not run as-is
    tests/
  results/
    <family>/                 generated output
    legacy/ legacy-2/         archived runs
```

**[Finalized strategies](finalized/)** — the ones that finished testing, with rules,
frozen results and the rejected alternatives. Start there if you want the conclusions
rather than the exploration.

## Results by strategy family

| Family | What it tests | Runs |
|---|---|---:|
| [25-SMA Intraday](docs/results/25ma-intraday.md) | Short ATM on a 25-SMA signal, closed same session | 14 |
| [25-SMA Overnight](docs/results/25ma-overnight.md) | Same signal carried overnight to weekly expiry, plus the strike-offset sweep | 23 |
| [Adjusted Straddle](docs/results/adjusted-straddle.md) | ATM straddle that adds to the weak side as the market moves, then unwinds | 15 |
| [Adjusted Straddle — Sleeve A](docs/results/adjusted-straddle-sleeve-a.md) | External spec replicated end to end: VIX gate, 4-leg cap, full statutory costs, margin-based sizing | 2 |
| [Intraday Straddle](docs/results/intraday-straddle.md) | Plain ATM straddle, one session, independent or joint stops | 11 |
| [Iron Condors & Flies](docs/results/iron-condor.md) | Defined-risk short premium | 5 |
| [Strangles](docs/results/strangles.md) | Short OTM strangles, various holds | 6 |
| [Combined NIFTY + SENSEX](docs/results/combined-index.md) | Routes each weekday to whichever index suits it | 3 |
| [Human-Compatible](docs/results/combined-human.md) | 15-minute checks and GTT orders instead of constant monitoring | 3 |
| [Expiry-Day Short Premium](docs/results/expiry-day-short-premium.md) | Straddle vs strangles sold on expiry day, per-leg stop swept 50-100%, plus a premium-band variant; live plan at 1 lot (NIFTY + SENSEX, Rs 2.5L): entry times, leg outcomes, stop timing, profit-booking targets | 12 |
| [Intraday Signal Options](docs/results/intraday-signal-options.md) | Every day: 3-candle pattern, first 5m candle, move-from-open at 10:00/12:00 → sell or buy one ATM option, stop/target grid; noon continuation is the only survivor | 22 |
| [YouTube Strategies](docs/results/youtube-strategies.md) | Strategies from YouTube videos, rules taken from transcript + frames. P R Sundar long-dated NIFTY ratios: 1x2x2x2 put ladder ~70 days out and synthetic long + 2 short calls, Nov 2024–May 2026 only, plus a spot-path crash stress; Kundan's Blaze Butterfly (Monday 15:16 NIFTY 1:2:1 broken-wing put fly, ±1% of margin), Jan 2025–Jun 2026 plus a 2020–24 Friday proxy | 29 |
| [Directional Intraday](docs/results/directional-intraday.md) | Gap fade/follow, opening range, previous-day levels — signal on spot vs the same signal as a long option | 4 |
| [Short Strangle 800](docs/results/short-strangle-800.md) | Daily 09:45 strangle 800 pts OTM, 2× per-leg stop, out at 15:15 — slippage sweep | 3 |
| [Call Ladder 1×3×2](docs/results/call-ladder-132.md) | Weekly +1/−3/+2 CE at ATM+200/400/600, 4 sessions before expiry, ±Rs 1,000 exit, holiday-week fallback | 3 |
| [Fibonacci Spot](docs/results/fibonacci-spot.md) | Fib retracement entries on first-hour and previous-day swings, 72-combo stop/target grid, NIFTY points only | 4 |
| [Futures + Options Hybrids](docs/results/futures-options-hybrid.md) | Synthetic future with protective put, covered call/collar, and Supertrend with option hedge | 3 |
| [Equity Trend Swing](docs/results/equity-trend-swing.md) | 217 F&O stocks, 1 year: daily Supertrend trend + 1h Supertrend flip or Fibonacci pullback, 1 futures lot, vs random entries | 1 |
| [Equity Chart Patterns](docs/results/equity-chart-patterns.md) | Flag & pole breakouts on F&O stocks (1h, 15m); monthly-ATH + daily-RSI-dip + flag / cup-and-handle on daily 2012–2026; full Trend Pattern draft with indices, commodities, ATR stop and risk sizing; Chartink short-term breakout + monthly uptrend; 28 Chartink bullish screeners vs random control | 8 |
| [Market Character](docs/results/market-character.md) | Descriptive: VIX vs realised vol, gap fills, trend/reversal days, late-day follow-through, by year and recent months; no trades | 2 |
| [VIX Playbook](docs/results/vix-playbook.md) | Every strategy by India VIX band, plus a VIX-switched combined book (walk-forward); browsable local site | 8 |
| [Heads & Tails](docs/results/heads-tails.md) | Random-entry controls, plus the same rules on non-expiry days only | 4 |
| [Directional & Signal Studies](docs/results/directional-studies.md) | Underlying-only signal tests | 9 |

### Headline six-year runs

Only 2020–2026 runs appear here, because a single-year return and a six-year
CAGR are not comparable numbers.

| Strategy | Net P/L | CAGR | Max DD |
|---|---:|---:|---:|
| [Heads & Tails random-entry control](docs/results/heads-tails.md) | Rs 9,73,379 | 17.38% | Rs 4,81,637 |
| [Short strangle 800 pts, 2× SL, 0.5 pt slippage](docs/results/short-strangle-800.md) | −Rs 2,41,311 | −22.33% | Rs 2,41,311 |
| [Call ladder 1×3×2, ±Rs 1,000, Rs 1L base](docs/results/call-ladder-132.md) | −Rs 73,547 | −18.81% | Rs 74,258 |
| [Supertrend (10,3) synthetic future, unhedged, Rs 2.5L base](docs/results/futures-options-hybrid.md) | Rs 7,71,407 | 22.27% | Rs 3,76,469 |
| [Adjusted straddle Sleeve A, margin 0.19](docs/results/adjusted-straddle-sleeve-a.md) | Rs 54,46,185 | 33.61% | Rs 2,17,933 |
| [Adjusted straddle Sleeve A, margin 0.50](docs/results/adjusted-straddle-sleeve-a.md) | Rs 17,36,875 | 16.95% | Rs 77,100 |
| [Adjusted straddle, held to expiry, 3-leg cap](docs/results/adjusted-straddle.md) | Rs 9,54,046 | 15.16% | Rs 41,725 |
| [25-SMA overnight, ITM 200 offset](docs/results/25ma-overnight.md) | Rs 18,24,282 | 14.93% | Rs 3,53,561 |
| [25-SMA intraday trailing, 09:30 entry](docs/results/25ma-intraday.md) | −Rs 14,15,087 | −100% | Rs 19,86,026 |

**Read this table with the drawdown column, not just the CAGR column.** The
random-entry control still leads every unlevered row on raw CAGR — that is the
point of running it: a strategy below ~17% CAGR here has not shown its signal
beats a coin flip on the same costs. But it earns that 17.38% while giving back
Rs 4,81,637 of a Rs 5L base, a 96% drawdown. Sleeve A at margin 0.50 returns
16.95% for a 7.42% drawdown, which is the first row in this table to match the
coin flip's return without taking ruinous risk to get it.

The Sleeve A margin-0.19 row heads the table on CAGR and should be read as a
warning rather than a result: it is the *same trades* as the row below it, sized
2.9x larger against a margin assumption the position cannot support. Leverage
belongs in this table because it is what the numbers say, not because it is an
edge — see [the Sleeve A write-up](docs/results/adjusted-straddle-sleeve-a.md#the-margin-rate-is-leverage-not-a-modelling-choice).

The two 25-SMA rows used to head this table at 31.72% and 19.32%. Both were
inflated by lookahead — a trailing stop that filled at a price recorded before
the stop triggered, an entry that read a 15-minute bar ten minutes before it
closed, and an overnight entry placed one minute before its own signal bar
closed. All three are fixed; see the [lookahead audit](docs/lookahead-audit.md)
for the before-and-after on every affected run. The control itself was audited
and needed no change.

## Running a backtest

Python 3.13, standard library only — no dependencies to install. Every script
is standalone and takes `--help`.

```bash
# from the repo root
python backtesting/python/adjusted-straddle-half-add/run_adjusted_straddle_half_add_2020_2026.py \
    --mode expiry --start-date 2025-01-01 --end-date 2025-03-31
```

Each script defaults `--results-dir` to its own `results/<family>/` folder, so
a re-run overwrites that strategy's output and nothing else. Market data paths
default to the layout described in the [root README](../README.md#data-layout);
the data is not in this repo.

Tests run one file at a time (there is no package, so `unittest discover` will
not work):

```bash
python backtesting/python/tests/test_run_weekly_short_strangle_0920_2025.py
```

## Reading the numbers

Read this before comparing rows across families.

- **Capital Base is not consistent between strategies, on purpose.** Most rows
  use a fixed reference base (Rs 10L for short-option runs, Rs 2.5L for futures,
  Rs 3L for 1-lot intraday). The adjusted-straddle rows instead use the
  *estimated peak margin the position actually reaches*, because those
  strategies stack up to 12 short legs — on a fixed base they would report
  25.65% where the honest figure is 7.21%. A CAGR is only as meaningful as the
  capital it is measured against.
- **CAGR vs total return.** Multi-year rows show CAGR; single-year rows show
  total return for that year. Do not rank them against each other.
- **Costs are modelled, fills are not.** Brokerage and taxes are charged per
  order. Every backtest assumes it got filled at the recorded price, which is
  optimistic for illiquid strikes and for gap days.
- **A bar stamped `T` closes at `T + interval`, and nothing before then can read
  it.** Three violations of this in the 25-SMA families turned two losing
  strategies into the best-performing rows in this repo. If a stop is detected
  from a bar's high or low, the fill belongs on the *next* bar — that bar's own
  open predates the trigger. See the [lookahead audit](docs/lookahead-audit.md),
  and `python/tests/test_lookahead_guards.py` for the assertions that now hold
  the line.
- **Skipped days matter.** Several strategies decline to trade when an entry
  filter fails. A high skip rate can mean the filter is doing real work, or that
  the sample is thin — the per-strategy summaries report skip counts and reasons.
- **Max DD is in rupees**, measured on the equity curve of that run.

Contract conventions that change P/L — lot-size eras, the Thursday-to-Tuesday
expiry switch, strike intervals — are in
[docs/dataset-reference.md](docs/dataset-reference.md). Getting the lot size
wrong silently scales every number in a run.

## Adding a strategy

See [Contributing](../README.md#contributing) in the root README.
