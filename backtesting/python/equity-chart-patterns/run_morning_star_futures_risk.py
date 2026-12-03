#!/usr/bin/env python3
"""Morning star futures: which stop / exit / market filter lowers the drawdown?

Base as run_morning_star_futures_hedged.py (hedge = none): near10 monthly filter, first
hit per 10 sessions, 1 lot at today's lot value, futures costs, roll on the real
monthly expiry, daily mark-to-market. Rs 10L books with at most 2 and 3 lots open.

Grid:
  stop    atrK   signal-day low - K x ATR(14), K in 0, 0.5, 1, 1.5, 2
          pctP   entry x (1 - P%), P in 3, 5, 7
  exit    R2 / R3 / R4        fixed target at that multiple of the initial risk
          R4be               R4, and the stop moves to entry once the high reaches +1R
          ch2 / ch3          chandelier: highest high since entry - 2 / 3 x ATR, no target
          swing              stop ratchets to each new confirmed 3-bar swing low, no target
          be_ch3             breakeven at +1R, then chandelier 3 ATR, no target
          All stop moves use bar i's completed data and apply from bar i+1.
          Time exit: 60 sessions for targets, 120 for trailing exits.
  market  off | n200  (NIFTY close above its 200-day SMA on the signal day)
Ranked by net profit / max drawdown. H1 = entries before 2019-07-01, H2 = after.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import math
import statistics
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STT_FUT = [("2013-05-31", 0.00017), ("2023-03-31", 0.0001), ("2024-09-30", 0.000125),
           ("2026-03-31", 0.0002), ("9999-12-31", 0.0005)]


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", type=Path, default=ROOT / "equity" / "data_max")
    ap.add_argument("--index-file", type=Path, default=ROOT / "equity" / "data_max" / "IDX_NIFTY_1d.csv")
    ap.add_argument("--lots-file", type=Path, default=ROOT / "equity" / "fo_lot_sizes.csv")
    ap.add_argument("--lot-column", default="dec-26")
    ap.add_argument("--results-dir", type=Path, default=ROOT / "backtesting" / "results" / "equity-chart-patterns")
    ap.add_argument("--start-date", default="2012-01-01")
    ap.add_argument("--end-date", default="2026-11-26")
    ap.add_argument("--split-date", default="2019-07-01")
    ap.add_argument("--capital", type=float, default=1_000_000.0)
    ap.add_argument("--margin-pct", type=float, default=0.20)
    ap.add_argument("--slippage", type=float, default=0.0005)
    ap.add_argument("--max-hold", type=int, default=60)
    ap.add_argument("--trail-max-hold", type=int, default=120)
    ap.add_argument("--break-pct", type=float, default=0.25)
    ap.add_argument("--trend", default="near10", choices=["near10", "none"])
    ap.add_argument("--tag", default="morning_star_futures_risk")
    return ap.parse_args()


def expiry_for_month(y, m):
    wd = 3 if (y, m) < (2025, 9) else 1
    d = dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1)
    while d.weekday() != wd:
        d -= dt.timedelta(days=1)
    return d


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
    piv: list
    near10: list
    lot_value: float
    is_expiry: set = field(default_factory=set)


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
    piv, last = [None] * n, None
    for i in range(n):
        if i > 0 and seg[i] != seg[i - 1]:
            last = None
        j = i - 3
        if j >= 3 and seg[j - 3] == seg[i] and l[j] < min(l[j - 3:j]) and l[j] <= min(l[j + 1:i + 1]):
            last = l[j]
        piv[i] = last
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
    s = Stock(sym, day, o, h, l, c, v, seg, atr, piv, [ok[d[:7]] for d in day], lot * c[-1])
    by_month = {}
    for i, d in enumerate(day):
        by_month.setdefault((int(d[:4]), int(d[5:7])), []).append(i)
    for (y, m), idx in by_month.items():
        e = expiry_for_month(y, m).isoformat()
        cand = [i for i in idx if day[i] <= e]
        if cand:
            s.is_expiry.add(cand[-1])
    return s


def morning_star(s, i):
    o, c, v = s.o, s.c, s.v
    return (o[i] < c[i] and o[i - 1] < o[i] and c[i - 1] < o[i] and o[i - 1] < c[i - 2] and c[i - 1] < c[i - 2]
            and o[i - 2] > c[i - 2] and c[i - 2] < c[i - 3] and o[i - 3] > c[i - 3] and o[i - 1] < c[i - 1] and v[i] > v[i - 1])


def signals(s, trend, mkt_ok, market):
    hits = [i for i in range(240, len(s.c) - 1) if s.seg[i - 240] == s.seg[i] and morning_star(s, i)]
    out, last = [], -10**9
    for i in hits:
        if i - last > 10 and (trend == "none" or s.near10[i]) and (market == "off" or mkt_ok.get(s.day[i], False)):
            out.append(i)
        last = i
    return out


def fut_cost(price, qty, sell, day, a):
    turn = price * qty
    exch, sebi = 0.00002 * turn, 0.000001 * turn
    stt = next(r for cut, r in STT_FUT if day <= cut) * turn if sell else 0.0
    stamp = 0.0 if sell else 0.00002 * turn
    return 20 + exch + sebi + stt + stamp + 0.18 * (20 + exch + sebi) + a.slippage * turn


@dataclass
class T:
    sym: str
    entry_day: str
    entry: float
    stop0: float
    qty: float
    exit_day: str = ""
    reason: str = ""
    net: float = 0.0
    marks: list = None

    @property
    def notional(self):
        return self.entry * self.qty


def run_trade(s, i0, stop, ex, a):
    fill = s.o[i0]
    risk = fill - stop
    stop0 = stop
    target = fill + float(ex[1]) * risk if ex in ("R2", "R3", "R4", "R4be") else None
    cap = a.max_hold if target is not None else a.trail_max_hold
    hh = fill
    be_done = False
    for i in range(i0, len(s.c)):
        o, h, l = s.o[i], s.h[i], s.l[i]
        if s.seg[i] != s.seg[i0]:
            return i - 1, s.c[i - 1], "corp_action"
        if i > i0 and o <= stop:
            return i, o, "stop_gap" if stop <= stop0 + 1e-9 else "trail_gap"
        if l <= stop:
            return i, stop, "stop" if stop <= stop0 + 1e-9 else "trail_stop"
        if target is not None:
            if i > i0 and o >= target:
                return i, o, "target_gap"
            if h >= target:
                return i, target, "target"
        if i - i0 >= cap:
            return i, s.c[i], "time"
        if i == len(s.c) - 1:
            return i, s.c[i], "data_end"
        hh = max(hh, h)
        if ex in ("R4be", "be_ch3") and not be_done and h >= fill + risk:
            be_done = True
            stop = max(stop, fill)
        if ex in ("ch2", "ch3") or (ex == "be_ch3" and be_done):
            m = 2.0 if ex == "ch2" else 3.0
            if s.atr[i]:
                stop = max(stop, hh - m * s.atr[i])
        if ex == "swing" and s.piv[i] is not None:
            stop = max(stop, s.piv[i])
    return len(s.c) - 1, s.c[-1], "data_end"


def simulate(s, sig, sk, ex, a):
    sig, out = set(sig), []
    i, n = 1, len(s.c)
    while i < n:
        j = i - 1
        if j in sig and s.day[i] >= a.start_date and s.seg[i] == s.seg[j] and s.atr[j]:
            fill = s.o[i]
            if sk.startswith("atr"):
                stop = s.l[j] - float(sk[3:]) * s.atr[j]
            else:
                stop = fill * (1 - float(sk[3:]) / 100)
            if fill > stop:
                qty = s.lot_value / fill
                ei, px, why = run_trade(s, i, stop, ex, a)
                t = T(s.sym, s.day[i], fill, stop, qty, s.day[ei], why)
                cost = fut_cost(fill, qty, False, s.day[i], a)
                marks = []
                for k in range(i, ei + 1):
                    if k < ei and k in s.is_expiry:
                        cost += fut_cost(s.c[k], qty, True, s.day[k], a) + fut_cost(s.c[k], qty, False, s.day[k], a)
                    marks.append((s.day[k], ((px if k == ei else s.c[k]) - fill) * qty - cost))
                cost += fut_cost(px, qty, True, s.day[ei], a)
                t.net = (px - fill) * qty - cost
                marks[-1] = (s.day[ei], t.net)
                t.marks = marks
                out.append(t)
                i = ei + 1
                continue
        i += 1
    return out


def capped(trades, a, max_open):
    taken, open_, margin = [], [], 0.0
    for t in sorted(trades, key=lambda t: (t.entry_day, t.sym)):
        still = []
        for x in open_:
            if x.exit_day < t.entry_day:
                margin -= a.margin_pct * x.notional
            else:
                still.append(x)
        open_ = still
        need = a.margin_pct * t.notional
        if len(open_) < max_open and margin + need <= a.capital:
            open_.append(t); taken.append(t); margin += need
    return taken


def stats(tt, a):
    delta = {}
    for t in tt:
        prev = 0.0
        for d, m in t.marks:
            delta[d] = delta.get(d, 0.0) + m - prev
            prev = m
    eq = peak = mdd = 0.0
    ye = {}
    for d in sorted(delta):
        eq += delta[d]
        peak = max(peak, eq)
        mdd = max(mdd, peak - eq)
        ye[d[:4]] = eq
    prev, losing = 0.0, 0
    for y in sorted(ye):
        losing += ye[y] - prev < 0
        prev = ye[y]
    ls = cur = 0
    for t in sorted(tt, key=lambda t: (t.exit_day, t.entry_day)):
        cur = cur + 1 if t.net <= 0 else 0
        ls = max(ls, cur)
    net = sum(t.net for t in tt)
    return {"n": len(tt), "net": net, "mdd": mdd, "ratio": net / mdd if mdd else float("inf"), "losing": losing,
            "streak": ls, "win": sum(t.net > 0 for t in tt) / len(tt) * 100 if tt else 0.0,
            "worst": min((t.net for t in tt), default=0.0)}


def main():
    a = parse_args()
    a.results_dir.mkdir(parents=True, exist_ok=True)
    idx_day, idx_c = [], []
    with a.index_file.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            try:
                x = float(r["close"])
            except ValueError:
                continue
            if x > 0 and not math.isnan(x):
                idx_day.append(r["timestamp"][:10]); idx_c.append(x)
    mkt_ok = {}
    for i in range(199, len(idx_c)):
        mkt_ok[idx_day[i]] = idx_c[i] > sum(idx_c[i - 199:i + 1]) / 200
    stocks = []
    for r in csv.DictReader(a.lots_file.open(encoding="utf-8")):
        sym = r["symbol"].replace("&", "_")
        p = a.data_dir / f"{sym}_1d.csv"
        try:
            lot = int(r[a.lot_column])
        except (ValueError, KeyError):
            continue
        if p.exists():
            s = build(sym, p, lot, a)
            if s:
                stocks.append(s)
    print(f"{len(stocks)} stocks")
    stops = ["atr0", "atr0.5", "atr1", "atr1.5", "atr2", "pct3", "pct5", "pct7"]
    exits = ["R2", "R3", "R4", "R4be", "ch2", "ch3", "swing", "be_ch3"]
    rows = []
    for mk in ("off", "n200"):
        sigs = {s.sym: signals(s, a.trend, mkt_ok, mk) for s in stocks}
        for sk in stops:
            for ex in exits:
                tt = []
                for s in stocks:
                    tt += simulate(s, sigs[s.sym], sk, ex, a)
                row = {"mk": mk, "sk": sk, "ex": ex}
                for mo in (2, 3):
                    b = capped(tt, a, mo)
                    row[mo] = stats(b, a)
                    row[f"{mo}h1"] = stats([t for t in b if t.entry_day < a.split_date], a)
                    row[f"{mo}h2"] = stats([t for t in b if t.entry_day >= a.split_date], a)
                rows.append(row)
                x = row[3]
                print(f"{mk:4} {sk:6} {ex:6}: 3-lot n {x['n']:3} net {x['net'] / 1e5:6.1f}L DD {x['mdd'] / 1e5:5.2f}L "
                      f"ratio {x['ratio']:5.1f} losing yrs {x['losing']} streak {x['streak']} | 2-lot net "
                      f"{row[2]['net'] / 1e5:6.1f}L DD {row[2]['mdd'] / 1e5:5.2f}L ratio {row[2]['ratio']:5.1f}")

    with (a.results_dir / f"{a.tag}_grid.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        hdr = ["market", "stop", "exit"]
        for mo in (2, 3):
            hdr += [f"lots{mo}_{k}" for k in ("trades", "win_pct", "net", "max_dd", "net_over_dd", "losing_years",
                                               "loss_streak", "worst_trade", "h1_net_over_dd", "h2_net_over_dd")]
        w.writerow(hdr)
        for r in rows:
            line = [r["mk"], r["sk"], r["ex"]]
            for mo in (2, 3):
                x = r[mo]
                line += [x["n"], f"{x['win']:.1f}", f"{x['net']:.0f}", f"{x['mdd']:.0f}", f"{x['ratio']:.2f}", x["losing"],
                         x["streak"], f"{x['worst']:.0f}", f"{r[f'{mo}h1']['ratio']:.2f}", f"{r[f'{mo}h2']['ratio']:.2f}"]
            w.writerow(line)

    def table(title, sel, mo):
        out = ["", f"## {title}", "",
               "| Market | Stop | Exit | Trades | Win % | Net | Max DD | Net ÷ DD | H1 / H2 net ÷ DD | Losing yrs | Loss streak | Worst trade |",
               "|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|---:|"]
        for r in sel:
            x = r[mo]
            out.append(f"| {r['mk']} | {r['sk']} | {r['ex']} | {x['n']} | {x['win']:.1f} | {x['net'] / 1e5:.1f}L | "
                       f"{x['mdd'] / 1e5:.2f}L | {x['ratio']:.1f} | {r[f'{mo}h1']['ratio']:.1f} / {r[f'{mo}h2']['ratio']:.1f} | "
                       f"{x['losing']} | {x['streak']} | {x['worst'] / 1e5:.2f}L |")
        return out

    base = next(r for r in rows if r["mk"] == "off" and r["sk"] == "atr1" and r["ex"] == "R4")
    L = ["# Morning star futures — stops, exits and a market filter vs drawdown", "",
         f"- Trend filter {a.trend}; Rs {a.capital / 1e5:g}L books with at most 2 or 3 lots open; 1 lot at today's value; "
         "futures costs and expiry rolls; daily MTM drawdown.",
         f"- {len(rows)} combinations: 8 stops × 8 exits × market filter off / NIFTY > 200-day SMA. "
         f"H1 = entries before {a.split_date}, H2 = after.",
         f"- Baseline (off / atr1 / R4), 3 lots: net {base[3]['net'] / 1e5:.1f}L, DD {base[3]['mdd'] / 1e5:.2f}L, "
         f"net ÷ DD {base[3]['ratio']:.1f}; 2 lots: net {base[2]['net'] / 1e5:.1f}L, DD {base[2]['mdd'] / 1e5:.2f}L, "
         f"net ÷ DD {base[2]['ratio']:.1f}."]
    L += table("3 lots: top 25 by net ÷ max DD", sorted(rows, key=lambda r: -r[3]["ratio"])[:25], 3)
    L += table("3 lots: lowest 15 max DD with net ≥ Rs 25L", sorted([r for r in rows if r[3]["net"] >= 25e5],
                                                                    key=lambda r: r[3]["mdd"])[:15], 3)
    L += table("2 lots: top 15 by net ÷ max DD", sorted(rows, key=lambda r: -r[2]["ratio"])[:15], 2)
    L += table("Every combination, 3 lots", rows, 3)
    (a.results_dir / f"{a.tag}_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote", a.results_dir / f"{a.tag}_summary.md")


if __name__ == "__main__":
    main()
