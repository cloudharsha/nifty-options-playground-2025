#!/usr/bin/env python3
"""Morning star, 1 lot of stock futures, with and without a long-put hedge, and with
1 / 3 / unlimited positions open.

Signal, entry, stop, target and lots as in run_morning_star_futures.py, with one change:
futures (and puts) roll on the real monthly expiry, the last Thursday of the month
(last Tuesday from Sep 2025), moved to the previous session if that is a holiday.

Hedges (1 put lot, same quantity as the future):
  none        unhedged futures
  atm_stop    buy an ATM put at entry, keep the stop / target / 60-day exits
  atm_nostop  buy an ATM put at entry and drop the stop: the put is the protection
              (target and 60-day exits unchanged)
  stop_put    buy a put struck at the stop price, keep the stop: pays only on gaps
Option prices are estimates (no stock option data): Black-Scholes with
IV = --iv-ratio x the stock's 20-day close-to-close realised vol from prior sessions.
1.15 is the median NIFTY ATM IV / RV20 from calibrate_atm_put_iv.py (2020-2026).
Expiry choice: the current month if at least --min-dte calendar days remain, else next.
The put is marked daily at that day's close with its purchase IV, sold with the trade
(at the exit price), and rolled at expiry (sold at intrinsic, new ATM put at the close).
Option costs: Rs 20/order + GST, exchange 0.05%, STT 0.0625% of premium on sells
(0.1% from Oct 2024), stamp 0.003% on buys, plus --opt-slippage of premium per side.
Books: A every trade; B --capital with at most 3 open; C --capital with at most 1 open.
Drawdown on daily mark-to-market equity (futures + puts).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import math
import random
import statistics
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STT_FUT = [("2013-05-31", 0.00017), ("2023-03-31", 0.0001), ("2024-09-30", 0.000125),
           ("2026-03-31", 0.0002), ("9999-12-31", 0.0005)]
STT_OPT = [("2024-09-30", 0.000625), ("9999-12-31", 0.001)]


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", type=Path, default=ROOT / "equity" / "data_max")
    ap.add_argument("--lots-file", type=Path, default=ROOT / "equity" / "fo_lot_sizes.csv")
    ap.add_argument("--lot-column", default="dec-26")
    ap.add_argument("--results-dir", type=Path, default=ROOT / "backtesting" / "results" / "equity-chart-patterns")
    ap.add_argument("--start-date", default="2012-01-01")
    ap.add_argument("--end-date", default="2026-11-26")
    ap.add_argument("--capital", type=float, default=1_000_000.0)
    ap.add_argument("--margin-pct", type=float, default=0.20)
    ap.add_argument("--slippage", type=float, default=0.0005, help="futures, per side")
    ap.add_argument("--opt-slippage", type=float, default=0.02, help="options, fraction of premium per side")
    ap.add_argument("--iv-ratio", type=float, default=1.15)
    ap.add_argument("--iv-floor", type=float, default=0.12)
    ap.add_argument("--rate", type=float, default=0.065)
    ap.add_argument("--min-dte", type=int, default=7)
    ap.add_argument("--max-hold", type=int, default=60)
    ap.add_argument("--break-pct", type=float, default=0.25)
    ap.add_argument("--seeds", type=int, default=30)
    ap.add_argument("--trends", nargs="+", default=["near10", "none"])
    ap.add_argument("--hedges", nargs="+", default=["none", "atm_stop", "atm_nostop", "stop_put"])
    ap.add_argument("--tag", default="morning_star_futures_hedged")
    return ap.parse_args()


# ------------------------------------------------------------------ pricing
def ncdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def bs_put(S, K, T, sig, r):
    if T <= 1e-6:
        return max(K - S, 0.0)
    d1 = (math.log(S / K) + (r + 0.5 * sig * sig) * T) / (sig * math.sqrt(T))
    return K * math.exp(-r * T) * ncdf(-(d1 - sig * math.sqrt(T))) - S * ncdf(-d1)


def expiry_for_month(y, m):
    wd = 3 if (y, m) < (2025, 9) else 1            # Thursday, Tuesday from Sep 2025
    d = dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1)
    while d.weekday() != wd:
        d -= dt.timedelta(days=1)
    return d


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
    rv: list
    near10: list
    lot_value: float
    expiry_idx: dict = field(default_factory=dict)   # (y, m) -> index of that month's expiry session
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
    rv = [None] * n                 # rv[i] = 20-day realised vol from closes up to i (use rv[i-1] at i's open)
    for i in range(21, n):
        if seg[i - 21] == seg[i]:
            rets = [math.log(c[j] / c[j - 1]) for j in range(i - 19, i + 1)]
            rv[i] = statistics.stdev(rets) * math.sqrt(252)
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
    s = Stock(sym, day, o, h, l, c, v, seg, atr, rv, [ok[d[:7]] for d in day], lot * c[-1])
    # expiry sessions: last session on or before the nominal expiry date
    by_month = {}
    for i, d in enumerate(day):
        by_month.setdefault((int(d[:4]), int(d[5:7])), []).append(i)
    for (y, m), idx in by_month.items():
        e = expiry_for_month(y, m).isoformat()
        cand = [i for i in idx if day[i] <= e]
        if cand:
            s.expiry_idx[(y, m)] = cand[-1]
            s.is_expiry.add(cand[-1])
    return s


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


# ------------------------------------------------------------------ costs
def fut_cost(price, qty, sell, day, a):
    turn = price * qty
    exch, sebi = 0.00002 * turn, 0.000001 * turn
    stt = next(r for cut, r in STT_FUT if day <= cut) * turn if sell else 0.0
    stamp = 0.0 if sell else 0.00002 * turn
    return 20 + exch + sebi + stt + stamp + 0.18 * (20 + exch + sebi) + a.slippage * turn


def opt_cost(prem, qty, sell, day, a):
    turn = prem * qty
    if turn <= 0:
        return 0.0
    exch = 0.0005 * turn
    stt = next(r for cut, r in STT_OPT if day <= cut) * turn if sell else 0.0
    stamp = 0.0 if sell else 0.00003 * turn
    return 20 + exch + stt + stamp + 0.18 * (20 + exch) + a.opt_slippage * turn


# ------------------------------------------------------------------ trade engine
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
    fut_pnl: float = 0.0
    put_pnl: float = 0.0
    put_paid: float = 0.0           # total premium bought (Rs)
    costs: float = 0.0
    net: float = 0.0
    marks: list = None

    @property
    def notional(self):
        return self.entry * self.qty


class Put:
    def __init__(self, s, i, S, K, a, at_open):
        self.K = K
        rv = s.rv[i - 1] if at_open else s.rv[i]
        self.iv = max(a.iv_ratio * (rv or 0.3), a.iv_floor)
        d = dt.date.fromisoformat(s.day[i])
        y, m = d.year, d.month
        e = s.expiry_idx.get((y, m))
        if e is None or e < i or (dt.date.fromisoformat(s.day[e]) - d).days < a.min_dte:
            y, m = (y + (m == 12), m % 12 + 1)
            e = s.expiry_idx.get((y, m))
        self.exp_i = e
        self.exp_date = dt.date.fromisoformat(s.day[e]) if e is not None else expiry_for_month(y, m)
        self.r = a.rate

    def value(self, S, day, at_open=False):
        days = (self.exp_date - dt.date.fromisoformat(day)).days + (0.26 if at_open else 0.0)
        return bs_put(S, self.K, max(days, 0.0) / 365.0, self.iv, self.r)


def run_trade(s, i0, ex_mult, stop, use_stop, a):
    fill = s.o[i0]
    target = fill + ex_mult * (fill - stop)
    for i in range(i0, len(s.c)):
        o, h, l = s.o[i], s.h[i], s.l[i]
        if s.seg[i] != s.seg[i0]:
            return i - 1, s.c[i - 1], "corp_action"
        if use_stop:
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


def simulate(s, sig, hedge, a):
    sig, out = set(sig), []
    i, n = 1, len(s.c)
    use_stop = hedge != "atm_nostop"
    while i < n:
        j = i - 1
        if j in sig and s.day[i] >= a.start_date and s.seg[i] == s.seg[j] and s.atr[j] and s.rv[j]:
            stop = s.l[j] - s.atr[j]
            fill = s.o[i]
            if fill > stop:
                qty = s.lot_value / fill
                ei, px, why = run_trade(s, i, 4.0, stop, use_stop, a)
                t = T(s.sym, s.day[j], s.day[i], fill, stop, qty, s.day[ei], px, why, ei - i + 1)
                fcost = fut_cost(fill, qty, False, s.day[i], a)
                ocost = put_real = paid = 0.0
                put = None
                if hedge != "none":
                    K = fill if hedge.startswith("atm") else stop
                    put = Put(s, i, fill, K, a, True)
                    p0 = put.value(fill, s.day[i], at_open=True)
                    paid += p0 * qty
                    ocost += opt_cost(p0, qty, False, s.day[i], a)
                    put_cost_basis = p0
                marks = []
                for k in range(i, ei + 1):
                    last = k == ei
                    S_k = px if last else s.c[k]
                    if put is not None:
                        pv = put.value(S_k, s.day[k])
                        if last:
                            put_real += (pv - put_cost_basis) * qty
                            ocost += opt_cost(pv, qty, True, s.day[k], a)
                            open_put = 0.0
                        elif k == put.exp_i:                       # roll the put at expiry close
                            put_real += (pv - put_cost_basis) * qty
                            ocost += opt_cost(pv, qty, True, s.day[k], a)
                            K = s.c[k] if hedge.startswith("atm") else s.c[k] * (stop / fill)
                            put = Put(s, k, s.c[k], K, a, False)
                            if put.exp_i is None or put.exp_i <= k:
                                put = None
                                open_put = 0.0
                            else:
                                p0 = put.value(s.c[k], s.day[k])
                                paid += p0 * qty
                                ocost += opt_cost(p0, qty, False, s.day[k], a)
                                put_cost_basis = p0
                                open_put = 0.0
                        else:
                            open_put = (pv - put_cost_basis) * qty
                    else:
                        open_put = 0.0
                    if not last and k in s.is_expiry:               # futures roll at expiry close
                        fcost += fut_cost(s.c[k], qty, True, s.day[k], a) + fut_cost(s.c[k], qty, False, s.day[k], a)
                    marks.append((s.day[k], (S_k - fill) * qty + put_real + open_put - fcost - ocost))
                fcost += fut_cost(px, qty, True, s.day[ei], a)
                t.fut_pnl = (px - fill) * qty
                t.put_pnl, t.put_paid = put_real, paid
                t.costs = fcost + ocost
                t.net = t.fut_pnl + t.put_pnl - t.costs
                marks[-1] = (s.day[ei], t.net)
                t.marks = marks
                out.append(t)
                i = ei + 1
                continue
        i += 1
    return out


# ------------------------------------------------------------------ books
def curve(trades):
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


def capped(trades, a, max_open, rng=None):
    order = sorted(trades, key=lambda t: (t.entry_day, rng.random() if rng else t.sym))
    taken, open_, margin = [], [], 0.0
    for t in order:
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


def stats(tt, a, base=None):
    cv = curve(tt)
    peak, mdd, pk_day, dd_span = 0.0, 0.0, cv[0][0] if cv else "", ("", "")
    for d, e in cv:
        if e > peak:
            peak, pk_day = e, d
        if peak - e > mdd:
            mdd, dd_span = peak - e, (pk_day, d)
    ye, prev, yearly = {}, 0.0, {}
    for d, e in cv:
        ye[d[:4]] = e
    for y in sorted(ye):
        yearly[y] = ye[y] - prev
        prev = ye[y]
    evs = sorted([(t.entry_day, 1, t) for t in tt] + [(t.exit_day, 2, t) for t in tt], key=lambda e: (e[0], e[1]))
    n = mx = 0
    m = pk_margin = 0.0
    for d, k, t in evs:
        if k == 1:
            n += 1; m += a.margin_pct * t.notional + t.put_paid / max(1, 1)
            mx = max(mx, n); pk_margin = max(pk_margin, m)
        else:
            n -= 1; m -= a.margin_pct * t.notional + t.put_paid
    seq = sorted(tt, key=lambda t: (t.exit_day, t.entry_day))
    ls = cur = 0
    for t in seq:
        cur = cur + 1 if t.net <= 0 else 0
        ls = max(ls, cur)
    net = sum(t.net for t in tt)
    yrs = (dt.date.fromisoformat(a.end_date) - dt.date.fromisoformat(a.start_date)).days / 365.25
    base = base or (pk_margin + mdd)
    return {"n": len(tt), "net": net, "per_year": net / yrs, "simple": net / base / yrs * 100,
            "cagr": (((base + net) / base) ** (1 / yrs) - 1) * 100 if base + net > 0 else -100.0,
            "mdd": mdd, "mdd_pct": mdd / base * 100, "dd_span": dd_span, "base": base,
            "win": sum(t.net > 0 for t in tt) / len(tt) * 100 if tt else 0.0, "loss_streak": ls,
            "worst": min((t.net for t in tt), default=0.0), "best": max((t.net for t in tt), default=0.0),
            "max_open": mx, "peak_cap": pk_margin, "yearly": yearly,
            "losing_years": sum(1 for v in yearly.values() if v < 0),
            "put_paid": sum(t.put_paid for t in tt), "put_pnl": sum(t.put_pnl for t in tt),
            "fut_pnl": sum(t.fut_pnl for t in tt), "costs": sum(t.costs for t in tt),
            "avg_put_pct": statistics.mean(t.put_paid / t.notional * 100 for t in tt) if tt else 0.0}


def fl(x):
    return f"{x / 1e5:,.2f}L"


def main():
    a = parse_args()
    a.results_dir.mkdir(parents=True, exist_ok=True)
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
    books = [("A every trade", None, None), ("B Rs10L max 3", 3, a.capital), ("C Rs10L max 1", 1, a.capital)]
    res, trade_rows = [], []
    for tr in a.trends:
        sigs = {s.sym: signals(s, tr) for s in stocks}
        for hg in a.hedges:
            tt = []
            for s in stocks:
                tt += simulate(s, sigs[s.sym], hg, a)
            tt.sort(key=lambda t: (t.entry_day, t.sym))
            row = {"tr": tr, "hg": hg}
            for name, mo, cap in books:
                sub = tt if mo is None else capped(tt, a, mo)
                st = stats(sub, a, cap)
                if mo is not None and a.seeds:
                    nets = sorted(sum(t.net for t in capped(tt, a, mo, random.Random(k))) for k in range(a.seeds))
                    st["seed_range"] = (nets[0], nets[len(nets) // 2], nets[-1])
                row[name] = st
                print(f"{tr:6} {hg:10} {name:14}: n {st['n']:4} net {fl(st['net']):>9} simple {st['simple']:5.1f}%/yr "
                      f"CAGR {st['cagr']:5.1f}% DD {fl(st['mdd'])} ({st['mdd_pct']:.0f}% of {fl(st['base'])}) "
                      f"loss yrs {st['losing_years']} streak {st['loss_streak']} put paid {fl(st['put_paid'])} put P/L {fl(st['put_pnl'])}")
            res.append(row)
            if tr == "near10":
                trade_rows += [(tr, hg, t) for t in tt]

    with (a.results_dir / f"{a.tag}_trades.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["trend", "hedge", "symbol", "signal_day", "entry_day", "entry", "stop", "qty", "notional", "exit_day",
                    "exit_px", "exit_reason", "bars", "fut_pnl", "put_paid", "put_pnl", "costs", "net_pnl", "status"])
        for tr, hg, t in trade_rows:
            w.writerow([tr, hg, t.sym, t.sig_day, t.entry_day, f"{t.entry:.2f}", f"{t.stop:.2f}", f"{t.qty:.1f}",
                        f"{t.notional:.0f}", t.exit_day, f"{t.exit_px:.2f}", t.reason, t.bars, f"{t.fut_pnl:.0f}",
                        f"{t.put_paid:.0f}", f"{t.put_pnl:.0f}", f"{t.costs:.0f}", f"{t.net:.0f}", "TRADED"])

    years = [str(y) for y in range(int(a.start_date[:4]), int(a.end_date[:4]) + 1)]
    L = ["# Morning star futures — 1 / 3 / all positions, with and without a long-put hedge", ""]
    L.append(f"- {len(stocks)} F&O stocks, 2012–Nov 2026, 1 futures lot per trade at today's lot value, margin "
             f"{a.margin_pct * 100:g}%, futures and puts rolled on the real monthly expiry.")
    L.append(f"- Puts priced by Black-Scholes with IV = {a.iv_ratio:g} × the stock's 20-day realised vol (floor "
             f"{a.iv_floor * 100:g}%); {a.iv_ratio:g} is the NIFTY ATM IV/RV20 median (`atm_put_iv_calibration_summary.md`). "
             f"Option slippage {a.opt_slippage * 100:g}% of premium per side; min {a.min_dte} days to expiry when buying.")
    L.append("- Hedges: `none`; `atm_stop` (ATM put + the stop); `atm_nostop` (ATM put, no stop); `stop_put` (put struck at the stop, + the stop).")
    L.append(f"- Books: A every trade (base = peak margin + premium + max DD); B Rs {a.capital / 1e5:g}L max 3 open; "
             f"C Rs {a.capital / 1e5:g}L max 1 open. Drawdown on the daily MTM curve. CAGR keeps profits, still 1 lot.")
    L.append("")
    L.append("| Trend | Hedge | Book | Trades | Win % | Net | Simple %/yr | CAGR | Max DD | DD % of base | Losing yrs | "
             "Loss streak | Worst trade | Put premium paid | Put P/L | Range over tie orders |")
    L.append("|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for r in res:
        for name, _, _ in books:
            x = r[name]
            sr = x.get("seed_range")
            L.append(f"| {r['tr']} | {r['hg']} | {name} | {x['n']} | {x['win']:.1f} | {fl(x['net'])} | {x['simple']:.1f}% | "
                     f"{x['cagr']:.1f}% | {fl(x['mdd'])} | {x['mdd_pct']:.0f}% of {fl(x['base'])} | {x['losing_years']} | "
                     f"{x['loss_streak']} | {fl(x['worst'])} | {fl(x['put_paid'])} | {fl(x['put_pnl'])} | "
                     f"{(fl(sr[0]) + ' – ' + fl(sr[2])) if sr else '-'} |")
    for r in res:
        L += ["", f"## {r['tr']} / {r['hg']}: P/L by year (Rs, MTM)", "",
              "| Book | " + " | ".join(years) + " |", "|---|" + "---:|" * len(years)]
        for name, _, _ in books:
            y = r[name]["yearly"]
            L.append(f"| {name} | " + " | ".join(f"{y.get(k, 0) / 1e5:,.2f}L" for k in years) + " |")
    (a.results_dir / f"{a.tag}_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote", a.results_dir / f"{a.tag}_summary.md")


if __name__ == "__main__":
    main()
