#!/usr/bin/env python3
"""
Expiry-day premium-band strangle, rolled in on imbalance, rupee target and stop.

Strategy (as specified):
  DAYS       Weekly/monthly expiry days only, trading the expiring contract (0 DTE).
  ENTRY      09:20. Sell the CE and the PE whose premium sits in the band
             (NIFTY 10-20, SENSEX 30-60), each the strike closest to the band
             midpoint. Chosen on the 09:19 bar close, filled at the 09:20 open.
  ADJUST     When the cheaper leg is worth <= 50% of the dearer leg, buy back
             the cheaper leg and sell the same side one strike nearer spot
             (NIFTY 50 pts, SENSEX 100 pts). Re-checked every minute, so it
             repeats while the imbalance persists, through ATM and into the
             money if the move keeps going.
  TARGET     Exit everything once the day's net P/L reaches +Rs 1,300.
  STOP       Exit everything once the day's net P/L reaches -Rs 2,600.
  TIME EXIT  15:20.

  Day's net P/L = booked P/L on rolled-out legs + open legs marked to the
  bar close as if bought back now, after slippage and after the charges
  for every order placed so far plus the exit orders still to come.

Causality: every decision uses a bar's CLOSE, which is known only at the end
of that minute, and fills at the NEXT minute's open. A leg with no bar at a
minute falls back to its latest earlier bar from the same session, never a
later one.

Costs: --brokerage-per-order + --charges-per-order per order (default Rs 20 +
Rs 10), --slippage-per-order points per fill (default 1.0).
Quantity: NIFTY one lot by contract expiry date (75/50/25/75/65); SENSEX 10.

Output: backtesting/results/expiry-day-adjusting-strangle/
"""
from __future__ import annotations

import argparse
import bisect
import csv
import datetime
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

IST_SUFFIX = "+05:30"


@dataclass
class Series:
    ts: List[str]
    opens: List[float]
    closes: List[float]


@dataclass
class Leg:
    side: str
    strike: int
    entry_ts: str
    entry_fill: float          # after slippage
    exit_ts: str = ""
    exit_fill: float = 0.0     # after slippage
    exit_reason: str = ""


@dataclass
class Day:
    date: str
    qty: int
    traded: bool = False
    skip_reason: str = ""
    ce_entry_strike: int = 0
    pe_entry_strike: int = 0
    ce_entry_px: float = 0.0
    pe_entry_px: float = 0.0
    adjustments: int = 0
    adjust_blocked: int = 0
    orders: int = 0
    exit_reason: str = ""
    exit_time: str = ""
    trigger_mtm: float = 0.0
    gross_pnl: float = 0.0
    costs: float = 0.0
    net_pnl: float = 0.0
    went_itm: bool = False
    fallback_sides: str = ""
    legs: List[Leg] = field(default_factory=list)


# --------------------------------------------------------------------------- #
def parse_args() -> argparse.Namespace:
    repo_root = Path(__file__).resolve().parents[3]
    p = argparse.ArgumentParser(
        description="Expiry-day premium-band strangle, rolled one strike in on a 50%% "
                    "imbalance, Rs target and stop. NIFTY 2020-2026 / SENSEX 2024-2026.")
    p.add_argument("--index", choices=["NIFTY", "SENSEX"], default="NIFTY")
    p.add_argument("--options-dir", type=Path, default=None,
                   help="Default: the options dataset for --index")
    p.add_argument("--spot-file", type=Path, default=None,
                   help="Default: the 5-minute spot file for --index (used only to "
                        "flag in-the-money rolls)")
    p.add_argument("--results-dir", type=Path,
                   default=repo_root / "backtesting" / "results" / "expiry-day-adjusting-strangle")
    p.add_argument("--start-date", default="2020-01-01")
    p.add_argument("--end-date", default="2026-12-31")
    p.add_argument("--entry-time", default="09:20")
    p.add_argument("--exit-time", default="15:20")
    p.add_argument("--premium-min", type=float, default=None,
                   help="Default: 10 for NIFTY, 30 for SENSEX")
    p.add_argument("--premium-max", type=float, default=None,
                   help="Default: 20 for NIFTY, 60 for SENSEX")
    p.add_argument("--fallback-min", type=float, default=0.0,
                   help="If no strike on a side is priced in the band, widen that side's "
                        "band down to this premium and take the strike nearest the band. "
                        "0 = skip the day instead")
    p.add_argument("--imbalance-ratio", type=float, default=0.50,
                   help="Roll when cheaper leg <= this x dearer leg")
    p.add_argument("--roll-steps", type=int, default=1,
                   help="Strikes to move the cheaper leg toward spot per roll")
    p.add_argument("--target-rs", type=float, default=1300.0)
    p.add_argument("--stop-rs", type=float, default=2600.0)
    p.add_argument("--qty", type=int, default=0,
                   help="Quantity per leg. 0 = NIFTY lot by expiry date, SENSEX 10")
    p.add_argument("--brokerage-per-order", type=float, default=20.0)
    p.add_argument("--charges-per-order", type=float, default=10.0,
                   help="Flat statutory charges per order")
    p.add_argument("--slippage-per-order", type=float, default=1.0,
                   help="Option points given up on every fill")
    p.add_argument("--capital", type=float, default=3_00_000.0,
                   help="Reference capital for CAGR and drawdown %%")
    a = p.parse_args()
    nifty = a.index == "NIFTY"
    if a.options_dir is None:
        a.options_dir = repo_root / ("NiftyOptions_2020_2026" if nifty
                                     else "SensexOptions_2024_2026") / "Options"
    if a.spot_file is None:
        a.spot_file = repo_root / "nifty" / ("NIFTY50_INDEX_5m_last_7y.csv" if nifty
                                             else "SENSEX_INDEX_5m_last_7y.csv")
    if a.premium_min is None:
        a.premium_min = 10.0 if nifty else 30.0
    if a.premium_max is None:
        a.premium_max = 20.0 if nifty else 60.0
    a.strike_step = 50 if nifty else 100
    return a


def build_ts(day: str, hhmm: str) -> str:
    return f"{day}T{hhmm}:00{IST_SUFFIX}"


def minutes(day: str, start: str, end: str) -> List[str]:
    cur = datetime.datetime.strptime(start, "%H:%M")
    stop = datetime.datetime.strptime(end, "%H:%M")
    out = []
    while cur <= stop:
        out.append(build_ts(day, cur.strftime("%H:%M")))
        cur += datetime.timedelta(minutes=1)
    return out


def nifty_lot(expiry: str) -> int:
    d = datetime.date.fromisoformat(expiry)
    if d <= datetime.date(2021, 10, 6):
        return 75
    if d <= datetime.date(2024, 4, 25):
        return 50
    if d <= datetime.date(2024, 11, 21):
        return 25
    if d <= datetime.date(2025, 12, 30):
        return 75
    return 65


def money(v: float) -> str:
    return f"{v:,.2f}"


def load_series(path: Path, day: str) -> Optional[Series]:
    """Only the expiry session's bars - nothing from other days is ever used."""
    ts, op, cl = [], [], []
    with path.open("r", encoding="utf-8") as fh:
        fh.readline()                      # timestamp,open,high,low,close,volume,oi
        for line in fh:
            if not line.startswith(day):
                continue
            f = line.split(",")
            ts.append(f[0])
            op.append(float(f[1]))
            cl.append(float(f[4]))
    return Series(ts, op, cl) if ts else None


def close_at(s: Series, ts: str) -> Optional[float]:
    i = bisect.bisect_right(s.ts, ts) - 1
    return s.closes[i] if i >= 0 else None


def fill_at(s: Series, ts: str) -> Optional[float]:
    """Open of the bar at ts; if that minute has no bar, the latest earlier
    same-session close (the last price actually seen)."""
    i = bisect.bisect_right(s.ts, ts) - 1
    if i < 0:
        return None
    return s.opens[i] if s.ts[i] == ts else s.closes[i]


def load_spot(path: Path, first: str, last: str) -> Tuple[List[str], List[float]]:
    ts, px = [], []
    if not path.exists():
        return ts, px
    with path.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            d = row["timestamp"][:10]
            if first <= d <= last:
                ts.append(row["timestamp"])
                px.append(float(row["close"]))
    return ts, px


def spot_known_at(spot: Tuple[List[str], List[float]], ts: str,
                  same_day: bool = True) -> Optional[float]:
    """Close of the latest 5-minute bar that has fully closed by ts."""
    t = datetime.datetime.fromisoformat(ts) - datetime.timedelta(minutes=5)
    i = bisect.bisect_right(spot[0], t.isoformat()) - 1
    if i < 0 or (same_day and spot[0][i][:10] != ts[:10]):
        return None
    return spot[1][i]


# Candidate entry strikes are limited to this far either side of the last known
# spot, purely to avoid reading hundreds of far contracts from disk. A 10-20
# (or 30-60) premium on expiry day sits well inside it.
SCAN_BAND = 0.06


# --------------------------------------------------------------------------- #
class Book:
    def __init__(self, args: argparse.Namespace, day: str) -> None:
        self.a = args
        self.day = day
        self.folder = args.options_dir / day
        self.suffix = datetime.date.fromisoformat(day).strftime("%d_%b_%y").upper()
        self.cache: Dict[Tuple[str, int], Optional[Series]] = {}
        self.strikes: Dict[str, List[int]] = {"CE": [], "PE": []}
        for f in self.folder.iterdir():
            parts = f.stem.split("_")
            if len(parts) >= 3 and parts[0] == args.index and parts[2] in ("CE", "PE"):
                try:
                    self.strikes[parts[2]].append(int(parts[1]))
                except ValueError:
                    pass

    def series(self, side: str, strike: int) -> Optional[Series]:
        key = (side, strike)
        if key not in self.cache:
            path = self.folder / f"{self.a.index}_{strike}_{side}_{self.suffix}.csv"
            self.cache[key] = load_series(path, self.day) if path.exists() else None
        return self.cache[key]


def run_day(a: argparse.Namespace, day: str, spot) -> Day:
    qty = a.qty or (nifty_lot(day) if a.index == "NIFTY" else 10)
    res = Day(day, qty)
    book = Book(a, day)
    per_order = a.brokerage_per_order + a.charges_per_order
    slip = a.slippage_per_order

    entry_ts = build_ts(day, a.entry_time)
    pick_ts = (datetime.datetime.fromisoformat(entry_ts)
               - datetime.timedelta(minutes=1)).isoformat()
    mid = (a.premium_min + a.premium_max) / 2

    chosen: Dict[str, Tuple[int, Series]] = {}
    any_data = False
    ref = spot_known_at(spot, pick_ts, same_day=False)
    for side in ("CE", "PE"):
        best = None
        fb = None
        for k in book.strikes[side]:
            if ref is not None and abs(k - ref) > ref * SCAN_BAND:
                continue
            s = book.series(side, k)
            if s is None:
                continue
            any_data = True
            c = close_at(s, pick_ts)
            if c is None:
                continue
            if a.premium_min <= c <= a.premium_max:
                # closest to the band midpoint; ties go to the strike nearer the money
                key = (abs(c - mid), -c)
                if best is None or key < best[0]:
                    best = (key, k, s)
            elif a.fallback_min and a.fallback_min <= c < a.premium_min:
                # below the band: the dearest one is the one nearest the band
                if fb is None or c > fb[0]:
                    fb = (c, k, s)
        if best is None and fb is not None:
            best = (None, fb[1], fb[2])
            res.fallback_sides += side
        if best is None:
            res.skip_reason = f"no_{side}_in_band" if any_data else "no_expiry_day_bars"
            return res
        chosen[side] = (best[1], best[2])

    open_legs: List[Tuple[Leg, Series]] = []
    for side in ("CE", "PE"):
        k, s = chosen[side]
        px = fill_at(s, entry_ts)
        if px is None:
            res.skip_reason = f"no_{side}_entry_fill"
            return res
        open_legs.append((Leg(side, k, entry_ts, px - slip), s))
        res.orders += 1
    res.traded = True
    res.ce_entry_strike, res.pe_entry_strike = chosen["CE"][0], chosen["PE"][0]
    res.ce_entry_px = open_legs[0][0].entry_fill + slip
    res.pe_entry_px = open_legs[1][0].entry_fill + slip

    booked_pts = 0.0           # closed legs, slippage included

    def close_leg(leg: Leg, s: Series, ts: str, reason: str) -> bool:
        nonlocal booked_pts
        px = fill_at(s, ts)
        if px is None:
            return False
        leg.exit_ts, leg.exit_fill, leg.exit_reason = ts, px + slip, reason
        booked_pts += leg.entry_fill - leg.exit_fill
        res.legs.append(leg)
        res.orders += 1
        return True

    exit_ts = build_ts(day, a.exit_time)
    grid = minutes(day, a.entry_time, a.exit_time)
    # decide on bar T's close, act at T+1's open; the last decision bar is the
    # one before the time exit, whose action would land on the exit minute
    for i in range(len(grid) - 2):
        t, act = grid[i], grid[i + 1]
        marks = [close_at(s, t) for _, s in open_legs]
        if any(m is None for m in marks):
            continue
        open_pts = sum(l.entry_fill - (m + slip) for (l, _), m in zip(open_legs, marks))
        mtm = ((booked_pts + open_pts) * qty
               - (res.orders + len(open_legs)) * per_order)

        if mtm >= a.target_rs or mtm <= -a.stop_rs:
            res.exit_reason = "TARGET" if mtm >= a.target_rs else "STOP"
            res.trigger_mtm = mtm
            res.exit_time = act[11:16]
            for leg, s in list(open_legs):
                close_leg(leg, s, act, res.exit_reason)
            open_legs = []
            break

        (ce, ce_s), (pe, pe_s) = open_legs
        ce_m, pe_m = marks
        if min(ce_m, pe_m) > a.imbalance_ratio * max(ce_m, pe_m):
            continue
        idx = 0 if ce_m < pe_m else 1
        leg, s = open_legs[idx]
        step = a.strike_step * a.roll_steps
        new_k = leg.strike - step if leg.side == "CE" else leg.strike + step
        ns = book.series(leg.side, new_k)
        # the replacement must already have traded this session by the decision bar
        if ns is None or close_at(ns, t) is None:
            res.adjust_blocked += 1
            continue
        new_px = fill_at(ns, act)
        if new_px is None or not close_leg(leg, s, act, "ROLL"):
            res.adjust_blocked += 1
            continue
        open_legs[idx] = (Leg(leg.side, new_k, act, new_px - slip), ns)
        res.orders += 1
        res.adjustments += 1
        sp = spot_known_at(spot, act)
        if sp is not None and ((leg.side == "CE" and new_k < sp)
                               or (leg.side == "PE" and new_k > sp)):
            res.went_itm = True

    if open_legs:
        res.exit_reason = "TIME"
        res.exit_time = a.exit_time
        for leg, s in open_legs:
            close_leg(leg, s, exit_ts, "TIME")

    res.gross_pnl = booked_pts * qty
    res.costs = res.orders * per_order
    res.net_pnl = res.gross_pnl - res.costs
    return res


# --------------------------------------------------------------------------- #
def output_base(a: argparse.Namespace) -> str:
    base = f"expiry_day_adjusting_strangle_{a.index.lower()}"
    base += f"_p{a.premium_min:g}-{a.premium_max:g}"
    base += f"_tgt{a.target_rs:g}_sl{a.stop_rs:g}"
    if abs(a.imbalance_ratio - 0.5) > 1e-9:
        base += f"_imb{int(round(a.imbalance_ratio * 100))}"
    if a.roll_steps != 1:
        base += f"_roll{a.roll_steps}"
    if a.fallback_min:
        base += f"_fb{a.fallback_min:g}"
    if a.qty:
        base += f"_q{a.qty}"
    base += f"_slip{a.slippage_per_order:g}"
    return base


def compute_cagr(final: float, capital: float, years: float) -> float:
    if years <= 0:
        return 0.0
    if final <= 0:
        return -100.0
    return ((final / capital) ** (1 / years) - 1) * 100


def write_outputs(a: argparse.Namespace, days: List[Day]) -> None:
    a.results_dir.mkdir(parents=True, exist_ok=True)
    base = output_base(a)
    traded = [d for d in days if d.traded]
    skipped = [d for d in days if not d.traded]

    with (a.results_dir / f"{base}_trades.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["date", "traded", "skip_reason", "qty", "ce_entry_strike", "ce_entry_px",
                    "pe_entry_strike", "pe_entry_px", "adjustments", "adjust_blocked",
                    "went_itm", "fallback_sides", "orders", "exit_reason", "exit_time", "trigger_mtm",
                    "gross_pnl", "costs", "net_pnl"])
        for d in days:
            w.writerow([d.date, int(d.traded), d.skip_reason, d.qty, d.ce_entry_strike,
                        f"{d.ce_entry_px:.2f}", d.pe_entry_strike, f"{d.pe_entry_px:.2f}",
                        d.adjustments, d.adjust_blocked, int(d.went_itm), d.fallback_sides, d.orders,
                        d.exit_reason, d.exit_time, f"{d.trigger_mtm:.2f}",
                        f"{d.gross_pnl:.2f}", f"{d.costs:.2f}", f"{d.net_pnl:.2f}"])

    with (a.results_dir / f"{base}_legs.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["date", "side", "strike", "entry_ts", "entry_fill", "exit_ts",
                    "exit_fill", "exit_reason", "points"])
        for d in traded:
            for l in d.legs:
                w.writerow([d.date, l.side, l.strike, l.entry_ts, f"{l.entry_fill:.2f}",
                            l.exit_ts, f"{l.exit_fill:.2f}", l.exit_reason,
                            f"{l.entry_fill - l.exit_fill:.2f}"])

    eq, peak, max_dd = 0.0, 0.0, 0.0
    for d in traded:
        eq += d.net_pnl
        peak = max(peak, eq)
        max_dd = max(max_dd, peak - eq)
    net = sum(d.net_pnl for d in traded)
    gross = sum(d.gross_pnl for d in traded)
    costs = sum(d.costs for d in traded)
    wins = [d.net_pnl for d in traded if d.net_pnl > 0]
    losses = [d.net_pnl for d in traded if d.net_pnl <= 0]
    pf = sum(wins) / abs(sum(losses)) if losses and sum(losses) else math.inf
    if traded:
        y0 = datetime.date.fromisoformat(traded[0].date)
        y1 = datetime.date.fromisoformat(traded[-1].date)
        years = max((y1 - y0).days / 365.25, 1 / 365.25)
    else:
        years = 0.0
    cagr = compute_cagr(a.capital + net, a.capital, years)

    reasons: Dict[str, List[float]] = {}
    for d in traded:
        reasons.setdefault(d.exit_reason, []).append(d.net_pnl)
    skips: Dict[str, int] = {}
    for d in skipped:
        skips[d.skip_reason] = skips.get(d.skip_reason, 0) + 1
    yearly: Dict[str, List[Day]] = {}
    for d in traded:
        yearly.setdefault(d.date[:4], []).append(d)
    adj_buckets: Dict[str, List[float]] = {}
    for d in traded:
        b = str(d.adjustments) if d.adjustments < 5 else "5+"
        adj_buckets.setdefault(b, []).append(d.net_pnl)

    L = [
        f"# Expiry-Day Adjusting Strangle — {a.index}",
        "",
        "## Rules",
        "",
        f"- Days: {a.index} expiry days only, expiring contract (0 DTE), "
        f"`{a.start_date}` to `{a.end_date}`",
        f"- Entry `{a.entry_time}`: sell the CE and the PE priced in "
        f"`{a.premium_min:g}-{a.premium_max:g}`, each the strike closest to "
        f"`{(a.premium_min + a.premium_max) / 2:g}`; chosen on the prior minute's close, "
        f"filled at the `{a.entry_time}` open",
        f"- Adjust: when the cheaper leg is `<= {a.imbalance_ratio * 100:.0f}%` of the dearer "
        f"leg, buy it back and sell the same side `{a.strike_step * a.roll_steps}` pts nearer "
        "spot. Checked every minute; repeats while the imbalance persists, into the money "
        "if needed",
        f"- Target: day net P/L `>= +Rs {a.target_rs:,.0f}`; stop: `<= -Rs {a.stop_rs:,.0f}`. "
        "Net = booked + open legs at the bar close, after slippage and the charges for every "
        "order placed plus the exit orders",
        (f"- Fallback: if a side has no strike in the band, take the dearest strike priced "
         f"`{a.fallback_min:g}-{a.premium_min:g}` on that side" if a.fallback_min else
         "- No fallback: a day with no strike in the band on either side is skipped"),
        f"- Time exit `{a.exit_time}`",
        "- Every decision uses a bar close and fills at the next minute's open",
        f"- Quantity: {f'{a.qty}' if a.qty else ('one NIFTY lot by expiry date (75/50/25/75/65)' if a.index == 'NIFTY' else '10')} per leg",
        f"- Costs: Rs {a.brokerage_per_order:g} brokerage + Rs {a.charges_per_order:g} charges "
        f"per order; slippage `{a.slippage_per_order:g}` pt per fill",
        f"- Capital base for CAGR / DD %: Rs {a.capital:,.0f}",
        "",
        "## Results",
        "",
        f"- Expiry days: `{len(days)}`, traded `{len(traded)}`, skipped `{len(skipped)}`",
        f"- Adjustments: `{sum(d.adjustments for d in traded)}` "
        f"(avg `{(sum(d.adjustments for d in traded) / len(traded)) if traded else 0:.2f}`/day); "
        f"blocked (no tradable strike) `{sum(d.adjust_blocked for d in traded)}` minute-checks",
        f"- Days entered on the fallback band: `{sum(1 for d in traded if d.fallback_sides)}`",
        f"- Days with a roll into the money: `{sum(1 for d in traded if d.went_itm)}`",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Gross P/L | Rs {money(gross)} |",
        f"| Costs | Rs {money(costs)} |",
        f"| **Net P/L** | **Rs {money(net)}** |",
        f"| CAGR on Rs {a.capital:,.0f} | {cagr:.2f}% |",
        f"| Max drawdown | Rs {money(max_dd)} ({max_dd / a.capital * 100:.1f}% of base) |",
        f"| Win rate | {len(wins) / len(traded) * 100 if traded else 0:.1f}% "
        f"({len(wins)}W / {len(losses)}L) |",
        f"| Profit factor | {pf:.2f} |",
        f"| Avg day | Rs {money(net / len(traded) if traded else 0)} |",
        f"| Best day | Rs {money(max((d.net_pnl for d in traded), default=0))} |",
        f"| Worst day | Rs {money(min((d.net_pnl for d in traded), default=0))} |",
        "",
        "## Exit reasons",
        "",
        "| Reason | Days | Net P/L | Avg / day |",
        "|---|---:|---:|---:|",
    ]
    for r in ("TARGET", "STOP", "TIME"):
        v = reasons.get(r, [])
        if v:
            L.append(f"| {r} | {len(v)} | Rs {money(sum(v))} | Rs {money(sum(v) / len(v))} |")
    L += ["", "Target and stop are detected on a bar close and filled at the next open, so "
          "the booked result can overshoot either level.", "",
          "## By number of adjustments", "",
          "| Adjustments | Days | Net P/L | Avg / day | Win % |", "|---|---:|---:|---:|---:|"]
    for b in sorted(adj_buckets, key=lambda x: (len(x), x)):
        v = adj_buckets[b]
        L.append(f"| {b} | {len(v)} | Rs {money(sum(v))} | Rs {money(sum(v) / len(v))} | "
                 f"{sum(1 for x in v if x > 0) / len(v) * 100:.1f}% |")
    L += ["", "## Yearly", "", "| Year | Days | Net P/L | Win % | Target | Stop | Time |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for y in sorted(yearly):
        v = yearly[y]
        L.append(f"| {y} | {len(v)} | Rs {money(sum(d.net_pnl for d in v))} | "
                 f"{sum(1 for d in v if d.net_pnl > 0) / len(v) * 100:.1f}% | "
                 f"{sum(1 for d in v if d.exit_reason == 'TARGET')} | "
                 f"{sum(1 for d in v if d.exit_reason == 'STOP')} | "
                 f"{sum(1 for d in v if d.exit_reason == 'TIME')} |")
    L += ["", "## Skips", "", "| Reason | Count |", "|---|---:|"]
    for r, c in sorted(skips.items(), key=lambda kv: -kv[1]):
        L.append(f"| `{r}` | {c} |")
    L += ["", "## Files", "", f"- Trades: `{base}_trades.csv`", f"- Legs: `{base}_legs.csv`"]
    (a.results_dir / f"{base}_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    print(f"{a.index} traded={len(traded)} skipped={len(skipped)} net={money(net)} "
          f"cagr={cagr:.2f}% maxdd={money(max_dd)} win={len(wins)}/{len(traded)} pf={pf:.2f} "
          f"exits={ {r: len(v) for r, v in reasons.items()} }")


def main() -> None:
    a = parse_args()
    expiries = sorted(p.name for p in a.options_dir.iterdir()
                      if p.is_dir() and a.start_date <= p.name <= a.end_date)
    spot = load_spot(a.spot_file, a.start_date, a.end_date)
    days: List[Day] = []
    for day in expiries:
        d = run_day(a, day, spot)
        # folders past the end of the data carry no expiry-session bars at all;
        # they are not expiry days of the sample, so they are not counted as skips
        if d.skip_reason == "no_expiry_day_bars" and day > (spot[0][-1][:10] if spot[0] else day):
            continue
        days.append(d)
    write_outputs(a, days)


if __name__ == "__main__":
    main()
