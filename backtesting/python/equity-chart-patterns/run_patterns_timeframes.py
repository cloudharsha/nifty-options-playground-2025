#!/usr/bin/env python3
"""Do the daily winners (morning star, bullish harami, Ichimoku cloud cross) work on
1-hour and 4-hour candles?

Data: Yahoo 1-hour bars for the F&O list (equity/data_1h_2y, ~Dec 2023 - Nov 2026;
Yahoo keeps no older hourly history). The same file is resampled, so all three
timeframes cover exactly the same window:
  1h   bars stamped 09:15 .. 14:15 plus the short 15:15-15:30 bar (as Yahoo gives them)
  4h   09:15-13:15 and 13:15-15:30 (two bars a day, the NSE/TradingView 4h split)
  1d   one bar a day, built from the hourly bars
A bar stamped T is known only at its close; signals on bar i enter at bar i+1's open.

Rules (as the daily study, run_morning_star_futures_risk.py):
  trend   near10 (last completed monthly close >= 90% of the prior all-time-high month
          close, >= 36 months; from equity/data_max daily) or none
  signal  first hit per 10 bars of the scan on that timeframe
  stop    signal-bar low - K x ATR(14) of that timeframe, K in 0 / 0.5 / 1 / 1.5 / 2
  exit    R2 / R3 / R4 target, R4be (stop to entry once +1R is touched), ch3 (3-ATR
          chandelier), be_ch3 (breakeven at +1R, then chandelier). Stop moves use bar i's
          completed data and apply from bar i+1. Time cap 60 bars (targets) / 120 (trails).
  size    1 stock-futures lot at today's lot value (Dec-26 lot x latest close)
  costs   Rs 20/order, exchange, SEBI, futures STT by era, stamp, GST, 5 bps slippage per
          side, plus a roll (sell + buy) at the close of each monthly expiry day held through.
Books: every trade (A), Rs 10L with at most 3 lots open (B), 1 lot at a time (C).
Drawdown is on the bar-by-bar mark-to-market equity curve.
Control: for every trade, a random bar of the same stock in the same trend state, with
the same stop distance (% of price) and exit; 5 draws per trade.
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


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", type=Path, default=ROOT / "equity" / "data_1h_2y")
    ap.add_argument("--daily-dir", type=Path, default=ROOT / "equity" / "data_max",
                    help="long daily history, used only for the monthly trend filter")
    ap.add_argument("--lots-file", type=Path, default=ROOT / "equity" / "fo_lot_sizes.csv")
    ap.add_argument("--lot-column", default="dec-26")
    ap.add_argument("--results-dir", type=Path, default=ROOT / "backtesting" / "results" / "equity-chart-patterns")
    ap.add_argument("--end-date", default="2026-11-27")
    ap.add_argument("--split-date", default="2025-06-01")
    ap.add_argument("--capital", type=float, default=1_000_000.0)
    ap.add_argument("--margin-pct", type=float, default=0.20)
    ap.add_argument("--slippage", type=float, default=0.0005)
    ap.add_argument("--max-hold", type=int, default=60)
    ap.add_argument("--trail-max-hold", type=int, default=120)
    ap.add_argument("--break-pct", type=float, default=0.25)
    ap.add_argument("--control-draws", type=int, default=5)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--tag", default="patterns_timeframes")
    return ap.parse_args()


def expiry_for_month(y, m):
    wd = 3 if (y, m) < (2025, 9) else 1
    d = dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1)
    while d.weekday() != wd:
        d -= dt.timedelta(days=1)
    return d


def load_hourly(path, end):
    rows = []
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ts = r["timestamp"]
            if ts[:10] > end:
                continue
            try:
                x = [float(r[k]) for k in ("open", "high", "low", "close")]
                vol = float(r.get("volume") or 0)
            except ValueError:
                continue
            if min(x) <= 0 or any(math.isnan(y) for y in x) or math.isnan(vol):
                continue
            if rows and ts <= rows[-1][0]:
                continue
            rows.append((ts[:16], x[0], max(x), min(x), x[3], vol))
    return rows


def resample(rows, tf):
    if tf == "1h":
        return rows
    out, key_prev = [], None
    for ts, o, h, l, c, v in rows:
        d, t = ts[:10], ts[11:16]
        key = (d, "") if tf == "1d" else (d, "A" if t < "13:15" else "B")
        if key == key_prev:
            b = out[-1]
            out[-1] = (b[0], b[1], max(b[2], h), min(b[3], l), c, b[5] + v)
        else:
            stamp = f"{d}T09:15" if tf == "1d" or key[1] == "A" else f"{d}T13:15"
            out.append((stamp, o, h, l, c, v))
            key_prev = key
    return out


def monthly_ok(path):
    """month 'YYYY-MM' -> near10 state, from the long daily file."""
    months, mclose = [], []
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            try:
                x = float(r["close"])
            except ValueError:
                continue
            if x <= 0 or math.isnan(x):
                continue
            m = r["timestamp"][:7]
            if months and months[-1] == m:
                mclose[-1] = x
            else:
                months.append(m); mclose.append(x)
    ok, mx = {}, -1.0
    for k, m in enumerate(months):
        ok[m] = k >= 36 and mclose[k - 1] >= 0.90 * mx
        mx = max(mx, mclose[k])
    return ok


@dataclass
class Series:
    sym: str
    ts: list
    o: list
    h: list
    l: list
    c: list
    v: list
    seg: list = None
    atr: list = None
    vsma10: list = None
    spa: list = None
    spb: list = None
    near10: list = None
    lot_value: float = 0.0
    is_expiry: set = field(default_factory=set)


def build(sym, rows, ok, lot_value, a):
    ts, o, h, l, c, v = (list(z) for z in zip(*rows))
    s = Series(sym, ts, o, h, l, c, v, lot_value=lot_value)
    n = len(c)
    seg, sid = [0] * n, 0
    for i in range(1, n):
        if abs(o[i] / c[i - 1] - 1) > a.break_pct:
            sid += 1
        seg[i] = sid
    s.seg = seg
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
    s.atr = atr
    s.vsma10 = [None] * n
    run = 0.0
    for i in range(n):
        run += v[i]
        if i >= 10:
            run -= v[i - 10]
        if i >= 9:
            s.vsma10[i] = run / 10

    def mid(k, i):
        return (max(h[i - k + 1:i + 1]) + min(l[i - k + 1:i + 1])) / 2

    s.spa, s.spb = [None] * n, [None] * n
    for i in range(n):
        j = i - 26
        if j >= 51:
            s.spa[i] = (mid(9, j) + mid(26, j)) / 2
            s.spb[i] = mid(52, j)
    s.near10 = [ok.get(t[:7], False) for t in ts]
    by_month = {}
    for i, t in enumerate(ts):
        by_month.setdefault((int(t[:4]), int(t[5:7])), []).append(i)
    for (y, m), idx in by_month.items():
        e = expiry_for_month(y, m).isoformat()
        cand = [i for i in idx if ts[i][:10] <= e]
        if cand:
            s.is_expiry.add(cand[-1])
    return s


def morning_star(s, i):
    o, c, v = s.o, s.c, s.v
    return (o[i] < c[i] and o[i - 1] < o[i] and c[i - 1] < o[i] and o[i - 1] < c[i - 2] and c[i - 1] < c[i - 2]
            and o[i - 2] > c[i - 2] and c[i - 2] < c[i - 3] and o[i - 3] > c[i - 3] and o[i - 1] < c[i - 1] and v[i] > v[i - 1])


def bullish_harami(s, i):
    o, c = s.o, s.c
    return (s.vsma10[i] is not None and c[i] > o[i] and o[i - 1] > c[i - 1] and o[i - 1] > c[i] and o[i] > c[i - 1]
            and c[i] - o[i] >= 0.005 * c[i] and o[i - 5] - c[i - 1] >= 0.05 * o[i - 5] and s.vsma10[i] <= s.v[i])


def ichimoku_cloud_cross(s, i):
    A, B, c = s.spa, s.spb, s.c
    if A[i] is None or A[i - 1] is None:
        return False
    return c[i] > max(A[i], B[i]) and c[i - 1] <= max(A[i - 1], B[i - 1]) and A[i] > B[i]


SCANS = {"morning_star": morning_star, "bullish_harami": bullish_harami, "ichimoku_cloud_cross": ichimoku_cloud_cross}
WARMUP = 80


def signals(s, scan, trend):
    fn = SCANS[scan]
    out, last = [], -10**9
    for i in range(WARMUP, len(s.c) - 1):
        if s.seg[i - WARMUP] != s.seg[i] or not fn(s, i):
            continue
        if i - last > 10 and (trend == "none" or s.near10[i]):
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
    entry_ts: str
    entry: float
    stop0: float
    qty: float
    exit_ts: str = ""
    exit_px: float = 0.0
    reason: str = ""
    bars: int = 0
    net: float = 0.0
    marks: list = None

    @property
    def notional(self):
        return self.entry * self.qty

    @property
    def bps(self):
        return self.net / self.notional * 1e4


def run_trade(s, i0, stop, ex, a):
    fill = s.o[i0]
    risk = fill - stop
    stop0 = stop
    target = fill + float(ex[1]) * risk if ex in ("R2", "R3", "R4", "R4be") else None
    cap = a.max_hold if target is not None else a.trail_max_hold
    hh, be_done, n = fill, False, len(s.c)
    for i in range(i0, n):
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
        if i == n - 1:
            return i, s.c[i], "data_end"
        hh = max(hh, h)
        if ex in ("R4be", "be_ch3") and not be_done and h >= fill + risk:
            be_done = True
            stop = max(stop, fill)
        if (ex == "ch3" or (ex == "be_ch3" and be_done)) and s.atr[i]:
            stop = max(stop, hh - 3.0 * s.atr[i])
    return n - 1, s.c[-1], "data_end"


def make_trade(s, i, stop, ex, a, marks=True):
    fill = s.o[i]
    qty = s.lot_value / fill
    ei, px, why = run_trade(s, i, stop, ex, a)
    t = T(s.sym, s.ts[i], fill, stop, qty, s.ts[ei], px, why, ei - i + 1)
    cost = fut_cost(fill, qty, False, s.ts[i][:10], a)
    mk = []
    for k in range(i, ei + 1):
        if k < ei and k in s.is_expiry:
            d = s.ts[k][:10]
            cost += fut_cost(s.c[k], qty, True, d, a) + fut_cost(s.c[k], qty, False, d, a)
        if marks:
            mk.append((s.ts[k], ((px if k == ei else s.c[k]) - fill) * qty - cost))
    cost += fut_cost(px, qty, True, s.ts[ei][:10], a)
    t.net = (px - fill) * qty - cost
    if marks:
        mk[-1] = (s.ts[ei], t.net)
        t.marks = mk
    return t, ei


def simulate(s, sig, sk, ex, a):
    out, free_from = [], 0
    k = float(sk[3:])
    for j in sig:
        i = j + 1
        if i < free_from or i >= len(s.c) or s.seg[i] != s.seg[j] or not s.atr[j]:
            continue
        stop = s.l[j] - k * s.atr[j]
        if s.o[i] <= stop:
            continue
        t, ei = make_trade(s, i, stop, ex, a)
        out.append(t)
        free_from = ei + 1
    return out


def control_bps(s, trades, trend, ex, a, rng, cache):
    key = (id(s), trend)
    if key not in cache:
        cache[key] = [i for i in range(WARMUP + 1, len(s.c) - 1) if s.seg[i] == s.seg[i - 1]
                      and (trend == "none" or s.near10[i - 1])]
    idx = cache[key]
    out = []
    if not idx:
        return out
    for t in trades:
        frac = t.stop0 / t.entry
        for _ in range(a.control_draws):
            i0 = rng.choice(idx)
            c, _ = make_trade(s, i0, s.o[i0] * frac, ex, a, marks=False)
            out.append(c.bps)
    return out


def capped(trades, a, max_open):
    taken, open_, margin = [], [], 0.0
    for t in sorted(trades, key=lambda t: (t.entry_ts, t.sym)):
        still = []
        for x in open_:
            if x.exit_ts < t.entry_ts:
                margin -= a.margin_pct * x.notional
            else:
                still.append(x)
        open_ = still
        need = a.margin_pct * t.notional
        if max_open is None or (len(open_) < max_open and margin + need <= a.capital):
            open_.append(t); taken.append(t); margin += need
    return taken


def stats(tt):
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
    yearly, prev = {}, 0.0
    for y in sorted(ye):
        yearly[y] = ye[y] - prev
        prev = ye[y]
    ls = cur = 0
    for t in sorted(tt, key=lambda t: (t.exit_ts, t.entry_ts)):
        cur = cur + 1 if t.net <= 0 else 0
        ls = max(ls, cur)
    ev = sorted([(t.entry_ts, 1) for t in tt] + [(t.exit_ts, -1) for t in tt], key=lambda e: (e[0], -e[1]))
    conc = peak_conc = 0
    for _, d in ev:
        conc += d
        peak_conc = max(peak_conc, conc)
    net = sum(t.net for t in tt)
    return {"n": len(tt), "net": net, "mdd": mdd, "ratio": net / mdd if mdd else (float("inf") if net > 0 else 0.0),
            "win": sum(t.net > 0 for t in tt) / len(tt) * 100 if tt else 0.0, "streak": ls, "yearly": yearly,
            "bps": statistics.mean(t.bps for t in tt) if tt else 0.0, "conc": peak_conc,
            "hold": statistics.median(t.bars for t in tt) if tt else 0}


def main():
    a = parse_args()
    a.results_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(a.seed)
    raw = {}
    for r in csv.DictReader(a.lots_file.open(encoding="utf-8")):
        sym = r["symbol"].replace("&", "_")
        p, pd = a.data_dir / f"{sym}_1h.csv", a.daily_dir / f"{sym}_1d.csv"
        try:
            lot = int(r[a.lot_column])
        except (ValueError, KeyError):
            continue
        if p.exists() and pd.exists():
            rows = load_hourly(p, a.end_date)
            if len(rows) >= 700:
                raw[sym] = (rows, monthly_ok(pd), lot * rows[-1][4])
    first = min(r[0][0] for r, _, _ in raw.values())
    last = max(r[-1][0] for r, _, _ in raw.values())
    print(f"{len(raw)} stocks, {first} .. {last}")
    tfs = ["1h", "4h", "1d"]
    series = {tf: [build(sym, resample(rows, tf), ok, lv, a) for sym, (rows, ok, lv) in raw.items()] for tf in tfs}
    stops = ["atr0", "atr0.5", "atr1", "atr1.5", "atr2"]
    exits = ["R2", "R3", "R4", "R4be", "ch3", "be_ch3"]
    rows_out, ctrl_cache, trade_rows = [], {}, []
    for tf in tfs:
        for scan in SCANS:
            for trend in ("near10", "none"):
                sigs = {s.sym: signals(s, scan, trend) for s in series[tf]}
                nsig = sum(len(x) for x in sigs.values())
                for sk in stops:
                    for ex in exits:
                        tt, ctrl = [], []
                        for s in series[tf]:
                            st = simulate(s, sigs[s.sym], sk, ex, a)
                            tt += st
                            ctrl += control_bps(s, st, trend, ex, a, rng, ctrl_cache)
                        if not tt:
                            continue
                        row = {"tf": tf, "scan": scan, "trend": trend, "sk": sk, "ex": ex, "signals": nsig,
                               "ctrl": statistics.mean(ctrl) if ctrl else 0.0,
                               "A": stats(tt), "B": stats(capped(tt, a, 3)), "C": stats(capped(tt, a, 1)),
                               "h1": stats([t for t in tt if t.entry_ts < a.split_date]),
                               "h2": stats([t for t in tt if t.entry_ts >= a.split_date])}
                        rows_out.append(row)
                        if sk == "atr1" and ex in ("R4", "R4be"):
                            for t in tt:
                                trade_rows.append([tf, scan, trend, sk, ex, t.sym, t.entry_ts, f"{t.entry:.2f}", f"{t.stop0:.2f}",
                                                   t.exit_ts, f"{t.exit_px:.2f}", t.reason, t.bars, f"{t.qty:.1f}", f"{t.net:.0f}"])
                        x = row["A"]
                        print(f"{tf} {scan:20} {trend:6} {sk:6} {ex:6} n {x['n']:4} win {x['win']:4.1f} "
                              f"bps {x['bps']:+6.1f} ctrl {row['ctrl']:+6.1f} | A net {x['net'] / 1e5:6.1f}L DD "
                              f"{x['mdd'] / 1e5:5.2f}L | B net {row['B']['net'] / 1e5:6.1f}L DD {row['B']['mdd'] / 1e5:5.2f}L",
                              flush=True)

    with (a.results_dir / f"{a.tag}_grid.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        hdr = ["timeframe", "scan", "trend", "stop", "exit", "signals", "trades", "win_pct", "net_bps", "control_bps",
               "edge_bps", "h1_bps", "h2_bps", "median_bars_held"]
        for b in "ABC":
            hdr += [f"{b}_trades", f"{b}_net", f"{b}_max_dd", f"{b}_net_over_dd", f"{b}_loss_streak"]
        hdr += ["A_peak_open"]
        w.writerow(hdr)
        for r in rows_out:
            x = r["A"]
            line = [r["tf"], r["scan"], r["trend"], r["sk"], r["ex"], r["signals"], x["n"], f"{x['win']:.1f}",
                    f"{x['bps']:.1f}", f"{r['ctrl']:.1f}", f"{x['bps'] - r['ctrl']:.1f}", f"{r['h1']['bps']:.1f}",
                    f"{r['h2']['bps']:.1f}", x["hold"]]
            for b in "ABC":
                y = r[b]
                line += [y["n"], f"{y['net']:.0f}", f"{y['mdd']:.0f}", f"{y['ratio']:.2f}", y["streak"]]
            line += [x["conc"]]
            w.writerow(line)
    with (a.results_dir / f"{a.tag}_trades.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["timeframe", "scan", "trend", "stop", "exit", "symbol", "entry_ts", "entry", "stop0", "exit_ts",
                    "exit_px", "reason", "bars", "qty", "net"])
        w.writerows(trade_rows)

    years = sorted({y for r in rows_out for y in r["B"]["yearly"]})

    def table(title, sel, note=None):
        out = ["", f"## {title}", ""]
        if note:
            out += [note, ""]
        out += ["| TF | Scan | Trend | Stop | Exit | Trades | Win % | Net bps | Control | Edge | H1 / H2 bps | "
                "Every trade: net / DD | 3 lots on 10L: net / DD | 1 lot: net / DD | 3-lot by year |",
                "|---|---|---|---|---|---:|---:|---:|---:|---:|---|---|---|---|---|"]
        for r in sel:
            x, b, c = r["A"], r["B"], r["C"]
            yr = " · ".join(f"{y[2:]}: {b['yearly'].get(y, 0) / 1e5:+.1f}" for y in years)
            out.append(f"| {r['tf']} | {r['scan']} | {r['trend']} | {r['sk']} | {r['ex']} | {x['n']} | {x['win']:.1f} | "
                       f"{x['bps']:+.0f} | {r['ctrl']:+.0f} | {x['bps'] - r['ctrl']:+.0f} | "
                       f"{r['h1']['bps']:+.0f} / {r['h2']['bps']:+.0f} | {x['net'] / 1e5:.1f}L / {x['mdd'] / 1e5:.2f}L | "
                       f"{b['net'] / 1e5:.1f}L / {b['mdd'] / 1e5:.2f}L | {c['net'] / 1e5:.1f}L / {c['mdd'] / 1e5:.2f}L | {yr} |")
        return out

    def pick(tf=None, scan=None, trend=None, sk=None, ex=None):
        return [r for r in rows_out if (tf is None or r["tf"] == tf) and (scan is None or r["scan"] == scan)
                and (trend is None or r["trend"] == trend) and (sk is None or r["sk"] == sk) and (ex is None or r["ex"] == ex)]

    L = ["# Daily winners on 1h and 4h candles (stock futures, 1 lot)", "",
         f"- {len(raw)} F&O stocks, Yahoo hourly bars {first[:10]} .. {last[:10]} (about 3 years; no older hourly data). "
         "4h and 1d bars are resampled from the same hourly file, so all timeframes share one window.",
         "- Entry at the next bar's open; stop = signal-bar low − K × ATR(14) of that timeframe; time cap "
         f"{a.max_hold} bars (targets) / {a.trail_max_hold} (trails). Futures costs + 5 bps slippage per side + expiry rolls.",
         "- Net bps = net rupees ÷ lot notional per trade, after costs. Control = random bar, same stock and trend "
         f"state, same stop % and exit ({a.control_draws} draws per trade). Edge = net bps − control.",
         f"- H1 = entries before {a.split_date}, H2 = after. Books: every trade; Rs {a.capital / 1e5:g}L with ≤ 3 lots "
         "open; 1 lot at a time. Year columns are the 3-lot book, Rs lakh.", ""]
    L += table("Headline: ATR-1 stop, R4 and R4 + breakeven, every scan × timeframe × trend",
               [r for r in rows_out if r["sk"] == "atr1" and r["ex"] in ("R4", "R4be")])
    for tf in tfs:
        sel = sorted([r for r in rows_out if r["tf"] == tf and r["A"]["n"] >= 30],
                     key=lambda r: -(r["A"]["bps"] - r["ctrl"]))[:12]
        L += table(f"{tf}: top 12 by edge over control (≥ 30 trades)", sel)
    L += ["", "## Every cell, by timeframe / scan / trend / stop / exit", ""]
    L += table("All cells", rows_out)[2:]
    (a.results_dir / f"{a.tag}_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
