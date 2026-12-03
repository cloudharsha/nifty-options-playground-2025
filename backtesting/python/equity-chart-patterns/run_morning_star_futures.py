#!/usr/bin/env python3
"""Morning star (Chartink 'morning-star-bullish-pattern') traded as 1 lot of stock futures.

Signal (daily close of day i; see run_chartink_screeners.py):
  day i-3 red; day i-2 red with a lower close; day i-1 green with open and close below
  day i-2's close; day i green, opening above day i-1's open and close, on volume above
  day i-1's. First hit per 10-session episode. Trend filter: none | near10 (last
  completed monthly close within 10% of the all-time-high monthly close).
Trade: buy 1 lot at the next session's open. Stop = signal-day low (`low`) or that low
  - 1 x ATR(14) (`atr`). Exit at R3 / R4 or after 60 sessions. One position per stock.
Futures model:
  - Cash prices stand in for futures (no basis).
  - Lot = today's lot value per stock (Dec-26 lot x latest close), held constant in
    rupees: qty = lot value / entry price. Today's lots on split-adjusted 2012 prices
    would shrink old lots to a fraction, so this states every year in today's rupees.
  - Margin = --margin-pct of the lot's notional at entry.
  - Costs per order: Rs 20 brokerage, exchange 0.002%, SEBI Rs 10/crore, stamp 0.002%
    on buys, STT on sells by era (0.017% to May 2013, 0.01% to Mar 2023, 0.0125% to
    Sep 2024, 0.02% to Mar 2026, 0.05% after), GST 18% on brokerage + exchange + SEBI;
    plus --slippage per side. Each month-end crossed while open adds a roll (sell +
    buy at that day's close, with costs and slippage).
Scenarios:
  A  every trade (unlimited capital): peak margin, max concurrent, MTM drawdown.
  B  --capital with at most --max-open positions; signals are taken first come, first
     served, same-day ties in symbol order (--seeds random orders show the luck).
Equity is marked to market at each daily close; drawdowns are on that curve.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import math
import random
import statistics
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

STT_ERAS = [("2013-05-31", 0.00017), ("2023-03-31", 0.0001), ("2024-09-30", 0.000125),
            ("2026-03-31", 0.0002), ("9999-12-31", 0.0005)]


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", type=Path, default=ROOT / "equity" / "data_max")
    ap.add_argument("--lots-file", type=Path, default=ROOT / "equity" / "fo_lot_sizes.csv")
    ap.add_argument("--lot-column", default="dec-26")
    ap.add_argument("--results-dir", type=Path, default=ROOT / "backtesting" / "results" / "equity-chart-patterns")
    ap.add_argument("--start-date", default="2012-01-01")
    ap.add_argument("--end-date", default="2026-11-26")
    ap.add_argument("--capital", type=float, default=1_000_000.0)
    ap.add_argument("--max-open", type=int, default=3)
    ap.add_argument("--margin-pct", type=float, default=0.20)
    ap.add_argument("--slippage", type=float, default=0.0005, help="per side, fraction of price")
    ap.add_argument("--max-hold", type=int, default=60)
    ap.add_argument("--break-pct", type=float, default=0.25)
    ap.add_argument("--seeds", type=int, default=50)
    ap.add_argument("--tag", default="morning_star_futures")
    return ap.parse_args()


# ------------------------------------------------------------------ data
@dataclass
class Stock:
    sym: str
    day: list
    o: list
    h: list
    l: list
    c: list
    v: list
    seg: list
    atr: list
    near10: list
    lot_value: float


def load(path, end):
    day, o, h, l, c, v = [], [], [], [], [], []
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d = r["timestamp"][:10]
            if d > end:
                continue
            try:
                x = [float(r[k]) for k in ("open", "high", "low", "close")]
                vol = float(r.get("volume") or 0)
            except ValueError:
                continue
            if min(x) <= 0 or any(math.isnan(y) for y in x) or math.isnan(vol):
                continue
            if day and d == day[-1]:
                continue
            day.append(d); o.append(x[0]); h.append(max(x)); l.append(min(x)); c.append(x[3]); v.append(vol)
    return day, o, h, l, c, v


def build(sym, path, lot, a):
    day, o, h, l, c, v = load(path, a.end_date)
    if len(c) < 900:
        return None
    n = len(c)
    seg, sid = [0] * n, 0
    for i in range(1, n):
        if abs(o[i] / c[i - 1] - 1) > a.break_pct:
            sid += 1
        seg[i] = sid
    atr, at, trs = [None] * n, None, []
    for i in range(n):
        if i == 0 or seg[i] != seg[i - 1]:
            at, trs, tr = None, [], h[i] - l[i]
        else:
            tr = max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
        if at is None:
            trs.append(tr)
            if len(trs) == 14:
                at = sum(trs) / 14
        else:
            at = (at * 13 + tr) / 14
        atr[i] = at
    months, mclose = [], []
    for d, x in zip(day, c):
        if months and months[-1] == d[:7]:
            mclose[-1] = x
        else:
            months.append(d[:7]); mclose.append(x)
    ok, mx = {}, -1.0
    for k, m in enumerate(months):
        ok[m] = k >= 36 and mclose[k - 1] >= 0.90 * mx
        mx = max(mx, mclose[k])
    near10 = [ok[d[:7]] for d in day]
    return Stock(sym, day, o, h, l, c, v, seg, atr, near10, lot * c[-1])


def morning_star(s, i):
    o, c, v = s.o, s.c, s.v
    return (o[i] < c[i] and o[i - 1] < o[i] and c[i - 1] < o[i] and o[i - 1] < c[i - 2] and c[i - 1] < c[i - 2]
            and o[i - 2] > c[i - 2] and c[i - 2] < c[i - 3] and o[i - 3] > c[i - 3] and o[i - 1] < c[i - 1] and v[i] > v[i - 1])


def signals(s, trend):
    hits = [i for i in range(240, len(s.c) - 1) if s.seg[i - 240] == s.seg[i] and morning_star(s, i)]
    out, last = [], -10**9
    for i in hits:
        if i - last > 10 and (trend == "none" or s.near10[i]):
            out.append(i)
        last = i
    return out


# ------------------------------------------------------------------ trades
def order_cost(price, qty, sell, day, a):
    turn = price * qty
    exch, sebi = 0.00002 * turn, 0.000001 * turn
    stt = next(r for cut, r in STT_ERAS if day <= cut) * turn if sell else 0.0
    stamp = 0.0 if sell else 0.00002 * turn
    return 20 + exch + sebi + stt + stamp + 0.18 * (20 + exch + sebi) + a.slippage * turn


@dataclass
class T:
    sym: str
    sig_day: str
    entry_day: str
    entry: float
    stop: float
    qty: float
    exit_day: str = ""
    exit_px: float = 0.0
    reason: str = ""
    bars: int = 0
    rolls: int = 0
    costs: float = 0.0
    net: float = 0.0
    marks: list = None        # [(day, cumulative MTM P/L at that close)]

    @property
    def notional(self):
        return self.entry * self.qty

    @property
    def risk_rs(self):
        return (self.entry - self.stop) * self.qty


def run_trade(s, i0, ex, stop, a):
    fill = s.o[i0]
    target = fill + float(ex[1:]) * (fill - stop)
    for i in range(i0, len(s.c)):
        o, h, l = s.o[i], s.h[i], s.l[i]
        if s.seg[i] != s.seg[i0]:
            return i - 1, s.c[i - 1], "corp_action"
        if i > i0 and o <= stop:
            return i, o, "stop_gap"
        if l <= stop:
            return i, stop, "stop"
        if i > i0 and o >= target:
            return i, o, "target_gap"
        if h >= target:
            return i, target, "target"
        if i - i0 >= a.max_hold:
            return i, s.c[i], "time"
        if i == len(s.c) - 1:
            return i, s.c[i], "data_end"
    return len(s.c) - 1, s.c[-1], "data_end"


def simulate(s, sig, sk, ex, a):
    sig, out = set(sig), []
    i, n = 1, len(s.c)
    while i < n:
        j = i - 1
        if j in sig and s.day[i] >= a.start_date and s.seg[i] == s.seg[j] and s.atr[j]:
            stop = s.l[j] - (s.atr[j] if sk == "atr" else 0.0)
            fill = s.o[i]
            if fill > stop:
                qty = s.lot_value / fill
                ei, px, why = run_trade(s, i, ex, stop, a)
                t = T(s.sym, s.day[j], s.day[i], fill, stop, qty, s.day[ei], px, why, ei - i + 1)
                cost = order_cost(fill, qty, False, s.day[i], a)
                marks, rolls = [], 0
                for k in range(i, ei + 1):
                    if k < ei and s.day[k + 1][:7] != s.day[k][:7]:      # last session of the month: roll
                        rolls += 1
                        cost += order_cost(s.c[k], qty, True, s.day[k], a) + order_cost(s.c[k], qty, False, s.day[k], a)
                    px_k = px if k == ei else s.c[k]
                    marks.append((s.day[k], (px_k - fill) * qty - cost))
                cost += order_cost(px, qty, True, s.day[ei], a)
                t.rolls, t.costs = rolls, cost
                t.net = (px - fill) * qty - cost
                marks[-1] = (s.day[ei], t.net)
                t.marks = marks
                out.append(t)
                i = ei + 1
                continue
        i += 1
    return out


# ------------------------------------------------------------------ books
def curve(trades):
    """Daily MTM equity change (Rs, from 0) over the union of trading days."""
    delta = {}
    for t in trades:
        prev = 0.0
        for d, m in t.marks:
            delta[d] = delta.get(d, 0.0) + m - prev
            prev = m
    eq, out = 0.0, []
    for d in sorted(delta):
        eq += delta[d]
        out.append((d, eq))
    return out


def dd_stats(cv, base):
    peak, mdd, start_pk, worst = 0.0, 0.0, "", ("", "")
    pk_day = cv[0][0] if cv else ""
    for d, e in cv:
        if e > peak:
            peak, pk_day = e, d
        if peak - e > mdd:
            mdd, worst = peak - e, (pk_day, d)
    return mdd, worst


def yearly(cv):
    """P/L per calendar year from year-end MTM equity."""
    ye = {}
    for d, e in cv:
        ye[d[:4]] = e
    prev = 0.0
    res = {}
    for y in sorted(ye):
        res[y] = ye[y] - prev
        prev = ye[y]
    return res


def concurrency(trades, a):
    evs = []
    for t in trades:
        evs.append((t.entry_day, 1, t)); evs.append((t.exit_day, 2, t))
    evs.sort(key=lambda e: (e[0], e[1]))
    n = mx = 0
    m = pk_margin = 0.0
    for d, k, t in evs:
        if k == 1:
            n += 1; m += a.margin_pct * t.notional
            mx = max(mx, n); pk_margin = max(pk_margin, m)
        else:
            n -= 1; m -= a.margin_pct * t.notional
    return mx, pk_margin


def capped(trades, a, rng=None):
    """Take signals first come first served with at most max_open positions and
    margin within capital. Exits free a slot before same-day entries."""
    order = sorted(trades, key=lambda t: (t.entry_day, rng.random() if rng else t.sym))
    exits_by_day, taken, open_ = {}, [], []
    margin = 0.0
    for t in order:
        still = []
        for x in open_:
            if x.exit_day < t.entry_day:
                margin -= a.margin_pct * x.notional
            else:
                still.append(x)
        open_ = still
        need = a.margin_pct * t.notional
        if len(open_) < a.max_open and margin + need <= a.capital:
            open_.append(t); taken.append(t); margin += need
    return taken


def summarize(trades, a, base):
    cv = curve(trades)
    mdd, (pk, tr) = dd_stats(cv, base) if cv else (0.0, ("", ""))
    mx, pk_margin = concurrency(trades, a)
    net = sum(t.net for t in trades)
    yrs = (dt.date.fromisoformat(a.end_date) - dt.date.fromisoformat(a.start_date)).days / 365.25
    return {"n": len(trades), "net": net, "win": sum(t.net > 0 for t in trades) / len(trades) * 100 if trades else 0,
            "avg": net / len(trades) if trades else 0, "mdd": mdd, "dd_from": pk, "dd_to": tr, "max_open": mx,
            "peak_margin": pk_margin, "yearly": yearly(cv), "per_year": net / yrs,
            "costs": sum(t.costs for t in trades), "rolls": sum(t.rolls for t in trades)}


def fl(x):
    return f"{x / 1e5:,.2f}L"


def main():
    a = parse_args()
    a.results_dir.mkdir(parents=True, exist_ok=True)
    stocks, skipped = [], []
    for r in csv.DictReader(a.lots_file.open(encoding="utf-8")):
        sym = r["symbol"].replace("&", "_")
        p = a.data_dir / f"{sym}_1d.csv"
        try:
            lot = int(r[a.lot_column])
        except (ValueError, KeyError):
            skipped.append((sym, "no lot")); continue
        if not p.exists():
            skipped.append((sym, "no file")); continue
        s = build(sym, p, lot, a)
        if s is None:
            skipped.append((sym, "< 900 bars")); continue
        stocks.append(s)
    lv = sorted(s.lot_value for s in stocks)
    print(f"{len(stocks)} stocks; lot value median Rs {statistics.median(lv) / 1e5:.1f}L")

    configs = [(tr, sk, ex) for tr in ("none", "near10") for sk in ("atr", "low") for ex in ("R4", "R3")]
    res, all_trades = [], []
    for tr, sk, ex in configs:
        tt = []
        for s in stocks:
            tt += simulate(s, signals(s, tr), sk, ex, a)
        tt.sort(key=lambda t: (t.entry_day, t.sym))
        A = summarize(tt, a, None)
        bt = capped(tt, a)
        B = summarize(bt, a, a.capital)
        seeds = [summarize(capped(tt, a, random.Random(k)), a, a.capital) for k in range(a.seeds)]
        risk = sorted(t.risk_rs for t in tt)
        res.append({"cfg": (tr, sk, ex), "A": A, "B": B, "seeds": seeds,
                    "risk_q": [statistics.quantiles(risk, n=4)[k] for k in range(3)] if len(risk) > 4 else [0, 0, 0],
                    "notional": statistics.median(t.notional for t in tt)})
        bset = {id(t) for t in bt}
        all_trades += [(tr, sk, ex, t, id(t) in bset) for t in tt]
        print(f"{tr:6} {sk:3} {ex}: A n {A['n']} net {fl(A['net'])} DD {fl(A['mdd'])} max open {A['max_open']} "
              f"peak margin {fl(A['peak_margin'])} | B n {B['n']} net {fl(B['net'])} DD {fl(B['mdd'])}")

    with (a.results_dir / f"{a.tag}_trades.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["trend", "stop_kind", "exit", "symbol", "signal_day", "entry_day", "entry", "stop", "qty", "notional",
                    "margin", "risk_rs", "exit_day", "exit_px", "exit_reason", "bars", "rolls", "costs", "net_pnl",
                    "status", "in_capped_book"])
        for tr, sk, ex, t, inb in all_trades:
            w.writerow([tr, sk, ex, t.sym, t.sig_day, t.entry_day, f"{t.entry:.2f}", f"{t.stop:.2f}", f"{t.qty:.1f}",
                        f"{t.notional:.0f}", f"{a.margin_pct * t.notional:.0f}", f"{t.risk_rs:.0f}", t.exit_day,
                        f"{t.exit_px:.2f}", t.reason, t.bars, t.rolls, f"{t.costs:.0f}", f"{t.net:.0f}", "TRADED",
                        "YES" if inb else "NO"])

    years = [str(y) for y in range(int(a.start_date[:4]), int(a.end_date[:4]) + 1)]
    L = ["# Morning star as 1-lot stock futures — every trade vs Rs 10L / 3 open", ""]
    L.append(f"- {len(stocks)} F&O stocks (yfinance daily, `equity/data_max/`), entries {a.start_date} to {a.end_date}. "
             "Today's F&O list (survivorship bias).")
    L.append(f"- 1 lot per trade at today's lot value per stock (Dec-26 lot × latest close; median Rs "
             f"{statistics.median(lv) / 1e5:.1f}L, range {lv[0] / 1e5:.1f}–{lv[-1] / 1e5:.1f}L), held constant in rupees. "
             f"Margin {a.margin_pct * 100:g}% of notional.")
    L.append(f"- Costs: futures statutory by STT era + {a.slippage * 1e4:g} bps slippage per side + a roll at each month-end held.")
    L.append(f"- A = every trade (unlimited capital). B = Rs {a.capital / 1e5:g}L, at most {a.max_open} open, margin "
             f"≤ capital, first come first served (same-day ties by symbol; {a.seeds} random tie orders give the range).")
    L.append("- Drawdown = largest fall of the daily mark-to-market equity curve, in rupees. Net P/L is simple (no "
             "compounding: always 1 lot).")
    L.append("")
    L.append("| Trend | Stop | Exit | Rs risk/trade (25/50/75%) | A trades | A net | A Rs/yr | A max DD | A max open | A peak margin | "
             "B trades | B net | B Rs/yr | B % of capital/yr | B max DD | B net range over tie orders |")
    L.append("|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for r in res:
        tr, sk, ex = r["cfg"]
        A, B = r["A"], r["B"]
        q = r["risk_q"]
        sn = sorted(x["net"] for x in r["seeds"])
        L.append(f"| {tr} | {sk} | {ex} | {q[0] / 1e3:.0f}k / {q[1] / 1e3:.0f}k / {q[2] / 1e3:.0f}k | {A['n']} | {fl(A['net'])} | "
                 f"{fl(A['per_year'])} | {fl(A['mdd'])} | {A['max_open']} | {fl(A['peak_margin'])} | {B['n']} | {fl(B['net'])} | "
                 f"{fl(B['per_year'])} | {B['per_year'] / a.capital * 100:.1f}% | {fl(B['mdd'])} | {fl(sn[0])} – {fl(sn[-1])} |")
    for r in res:
        tr, sk, ex = r["cfg"]
        L += ["", f"## {tr} / {sk} stop / {ex}: P/L by calendar year (MTM, Rs)", "",
              "| Year | A: every trade | B: Rs 10L, max 3 open | B as % of Rs 10L |", "|---|---:|---:|---:|"]
        for y in years:
            av, bv = r["A"]["yearly"].get(y, 0.0), r["B"]["yearly"].get(y, 0.0)
            L.append(f"| {y} | {av:,.0f} | {bv:,.0f} | {bv / a.capital * 100:+.1f}% |")
        A, B = r["A"], r["B"]
        L.append(f"| **Total** | **{A['net']:,.0f}** | **{B['net']:,.0f}** | **{B['net'] / a.capital * 100:+.1f}%** |")
        L.append("")
        L.append(f"- A: win {A['win']:.1f}%, avg Rs {A['avg']:,.0f}/trade, costs Rs {A['costs']:,.0f} incl. {A['rolls']} rolls; "
                 f"max DD Rs {A['mdd']:,.0f} ({A['dd_from']} → {A['dd_to']}); max {A['max_open']} open; peak margin "
                 f"Rs {A['peak_margin']:,.0f}.")
        L.append(f"- B: win {B['win']:.1f}%, avg Rs {B['avg']:,.0f}/trade; max DD Rs {B['mdd']:,.0f} ({B['dd_from']} → "
                 f"{B['dd_to']}); peak margin Rs {B['peak_margin']:,.0f}.")
    (a.results_dir / f"{a.tag}_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote", a.results_dir / f"{a.tag}_summary.md")


if __name__ == "__main__":
    main()
