#!/usr/bin/env python3
"""Bullish candle patterns on NIFTY / SENSEX spot, traded with index options.

Signals (spot, resampled from the 5-minute index file) on 1h / 4h / 1d bars:
  morning star, bullish harami, Ichimoku cloud cross (definitions as in
  run_patterns_timeframes.py), first hit per 10 bars, trend near10 (monthly
  close >= 90% of the prior all-time-high month, from equity/data_max IDX files) or none.
A bar stamped T is known at its close. Entry time E = the bar's close; a close at
15:30 (or after 15:15) moves the entry to the next session at 09:20 (spot = the
09:15 5-minute bar, which closes at 09:20). Option fill at E = close of the 1-minute
bar stamped E - 1 min, falling back only to an earlier same-day bar.

Spot levels (from the 5-minute spot):
  stop   signal-bar low - K x ATR(14) of the signal timeframe, K in 0.5 / 1
  exit   R4 target, R4be (stop to the entry spot once spot touches +1R), hold
         (stop only). A 5-minute bar whose low <= stop (or high >= target) exits at
         that bar's close (the first reachable price); options priced at that minute.
  Every trade also exits at 15:15 on its expiry day (no roll).
Instruments (expiry = nearest expiry after the entry date with both legs priced):
  buy_call      long ATM call
  sell_put      short ATM put
  sell_put_stop short put struck at the spot stop, rounded down to a strike
  put_spread    short ATM put + long put --width points lower (defined risk)
Quantity: fixed at today's lot, NIFTY 65 and SENSEX 20, so rupees compare across
years. Costs: Rs 20/order, exchange, SEBI, STT on option sells by era, stamp, GST
(the office-days-strangle model), plus --slippage points per order side.
Net is also reported at 0 and 2x slippage.
Control: random bars of the same timeframe in the same trend state, the same stop %
of spot and the same instrument and exit, --control-draws per trade.
Drawdown is on the equity marked at each 15:29 close while a trade is open.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import math
import random
import statistics
from bisect import bisect_right
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MON = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
STT_ERAS = [("2023-03-31", 0.000500), ("2024-09-30", 0.000625), ("2026-03-31", 0.001000), ("9999-12-31", 0.001500)]
IDX = {
    "NIFTY": {"spot": "nifty/NIFTY50_INDEX_5m_last_7y.csv", "opt": "NiftyOptions_2020_2026/Options",
              "daily": "equity/data_max/IDX_NIFTY_1d.csv", "step": 50, "qty": 65, "width": 200},
    "SENSEX": {"spot": "nifty/SENSEX_INDEX_5m_last_7y.csv", "opt": "SensexOptions_2024_2026/Options",
               "daily": "equity/data_max/IDX_SENSEX_1d.csv", "step": 100, "qty": 20, "width": 600},
}


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=ROOT, help="repo root holding the data folders")
    ap.add_argument("--indices", nargs="+", default=["NIFTY", "SENSEX"], choices=list(IDX))
    ap.add_argument("--results-dir", type=Path, default=ROOT / "backtesting" / "results" / "equity-chart-patterns")
    ap.add_argument("--start-date", default="2020-01-01")
    ap.add_argument("--split-date", default="2023-01-01")
    ap.add_argument("--slippage", type=float, default=0.5, help="points per order side")
    ap.add_argument("--capital", type=float, default=250_000.0, help="reference base for drawdown %%")
    ap.add_argument("--control-draws", type=int, default=3)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--tag", default="index_pattern_options")
    return ap.parse_args()


def order_cost(price, qty, sell, day):
    turn = max(price, 0.0) * qty
    exch, sebi = 0.0003503 * turn, 0.000001 * turn
    stt = next(r for cut, r in STT_ERAS if day <= cut) * turn if sell else 0.0
    stamp = 0.0 if sell else 0.00003 * turn
    return 20 + exch + sebi + stt + stamp + 0.18 * (20 + exch + sebi)


def add_min(ts, m):
    t = dt.datetime.fromisoformat(ts) + dt.timedelta(minutes=m)
    return t.strftime("%Y-%m-%dT%H:%M")


# ----------------------------------------------------------------------------- spot
def load_spot(path):
    rows = []
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ts = r["timestamp"][:16]
            try:
                x = [float(r[k]) for k in ("open", "high", "low", "close")]
            except ValueError:
                continue
            if min(x) <= 0 or (rows and ts <= rows[-1][0]):
                continue
            rows.append((ts, x[0], max(x), min(x), x[3], float(r.get("volume") or 0)))
    return rows


def resample(rows, tf):
    """-> list of (start_ts, end_ts, o, h, l, c, v)."""
    out, key_prev = [], None
    for ts, o, h, l, c, v in rows:
        d, t = ts[:10], ts[11:16]
        if tf == "1d":
            key = (d, 0)
        elif tf == "4h":
            key = (d, 0 if t < "13:15" else 1)
        else:
            hh, mm = int(t[:2]), int(t[3:])
            key = (d, (hh * 60 + mm - 555) // 60)
        if key == key_prev:
            b = out[-1]
            out[-1] = [b[0], b[1], b[2], max(b[3], h), min(b[4], l), c, b[6] + v]
        else:
            out.append([ts, None, o, h, l, c, v])
            key_prev = key
    for i, b in enumerate(out):
        d = b[0][:10]
        if tf == "1d" or i + 1 == len(out) or out[i + 1][0][:10] != d:
            b[1] = f"{d}T15:30"
        else:
            b[1] = out[i + 1][0]
    return out


def monthly_ok(path):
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
class Bars:
    st: list
    en: list
    o: list
    h: list
    l: list
    c: list
    v: list
    atr: list
    vsma10: list
    spa: list
    spb: list
    near10: list


def build_bars(raw, ok):
    st, en, o, h, l, c, v = (list(z) for z in zip(*raw))
    n = len(c)
    atr, at, trs = [None] * n, None, []
    for i in range(n):
        tr = h[i] - l[i] if i == 0 else max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
        if at is None:
            trs.append(tr)
            if len(trs) == 14:
                at = sum(trs) / 14
        else:
            at = (at * 13 + tr) / 14
        atr[i] = at
    vs, run = [None] * n, 0.0
    for i in range(n):
        run += v[i]
        if i >= 10:
            run -= v[i - 10]
        if i >= 9:
            vs[i] = run / 10

    def mid(k, i):
        return (max(h[i - k + 1:i + 1]) + min(l[i - k + 1:i + 1])) / 2

    spa, spb = [None] * n, [None] * n
    for i in range(n):
        j = i - 26
        if j >= 51:
            spa[i] = (mid(9, j) + mid(26, j)) / 2
            spb[i] = mid(52, j)
    return Bars(st, en, o, h, l, c, v, atr, vs, spa, spb, [ok.get(t[:7], False) for t in st])


def morning_star(s, i):
    o, c, v = s.o, s.c, s.v
    # index volume is often 0 in the spot file; the volume clause applies only when both bars carry volume
    vol_ok = v[i] > v[i - 1] if v[i] > 0 and v[i - 1] > 0 else True
    return (o[i] < c[i] and o[i - 1] < o[i] and c[i - 1] < o[i] and o[i - 1] < c[i - 2] and c[i - 1] < c[i - 2]
            and o[i - 2] > c[i - 2] and c[i - 2] < c[i - 3] and o[i - 3] > c[i - 3] and o[i - 1] < c[i - 1] and vol_ok)


def bullish_harami(s, i):
    o, c = s.o, s.c
    vol_ok = s.vsma10[i] is None or s.vsma10[i] == 0 or s.vsma10[i] <= s.v[i]
    return (c[i] > o[i] and o[i - 1] > c[i - 1] and o[i - 1] > c[i] and o[i] > c[i - 1]
            and c[i] - o[i] >= 0.005 * c[i] and o[i - 5] - c[i - 1] >= 0.05 * o[i - 5] and vol_ok)


def ichimoku_cloud_cross(s, i):
    A, B, c = s.spa, s.spb, s.c
    if A[i] is None or A[i - 1] is None:
        return False
    return c[i] > max(A[i], B[i]) and c[i - 1] <= max(A[i - 1], B[i - 1]) and A[i] > B[i]


SCANS = {"morning_star": morning_star, "bullish_harami": bullish_harami, "ichimoku_cloud_cross": ichimoku_cloud_cross}


def signals(s, scan, trend, start):
    out, last = [], -10**9
    for i in range(80, len(s.c) - 1):
        if not SCANS[scan](s, i):
            continue
        if i - last > 10 and (trend == "none" or s.near10[i]) and s.st[i][:10] >= start:
            out.append(i)
        last = i
    return out


# ----------------------------------------------------------------------------- options
class Chain:
    def __init__(self, cfg, root):
        self.dir = root / cfg["opt"]
        self.step = cfg["step"]
        self.name = "NIFTY" if "Nifty" in cfg["opt"] else "SENSEX"
        self.expiries = sorted(p.name for p in self.dir.iterdir() if p.is_dir())
        self.cache = {}

    def series(self, exp, strike, kind):
        key = (exp, strike, kind)
        if key not in self.cache:
            e = dt.date.fromisoformat(exp)
            p = self.dir / exp / f"{self.name}_{strike}_{kind}_{e.day:02d}_{MON[e.month - 1]}_{e.year % 100:02d}.csv"
            ts, px = [], []
            if p.exists():
                with p.open(encoding="utf-8") as f:
                    for r in csv.DictReader(f):
                        try:
                            x = float(r["close"])
                        except ValueError:
                            continue
                        ts.append(r["timestamp"][:16]); px.append(x)
            self.cache[key] = (ts, px)
        return self.cache[key]

    def price(self, exp, strike, kind, at, same_day=True):
        """price known at time `at` = close of the 1-min bar stamped < at (same day unless same_day=False)."""
        ts, px = self.series(exp, strike, kind)
        k = bisect_right(ts, add_min(at, -1)) - 1
        if k < 0 or (same_day and ts[k][:10] != at[:10]):
            return None
        return px[k]


@dataclass
class Trade:
    index: str
    entry_ts: str
    expiry: str
    spot: float
    stop: float
    exit_ts: str = ""
    reason: str = ""
    gross: float = 0.0
    fees: float = 0.0
    orders: int = 0
    qty: int = 0
    marks: list = None
    stale: int = 0

    def net(self, slip):
        return self.gross - self.fees - slip * self.qty * self.orders


def legs_for(inst, spot, stop, step, width):
    atm = int(round(spot / step) * step)
    if inst == "buy_call":
        return [("CE", atm, +1)]
    if inst == "sell_put":
        return [("PE", atm, -1)]
    if inst == "sell_put_stop":
        return [("PE", int(math.floor(stop / step) * step), -1)]
    return [("PE", atm, -1), ("PE", atm - width, +1)]


def run_option_trade(ix, chain, spot5, bars, i, stop, ex, inst, a):
    """Signal on bars[i]; returns Trade or (None, reason)."""
    cfg = IDX[ix]
    E = bars.en[i]
    if E >= f"{E[:10]}T15:15":
        k = bisect_right(spot5["day"], E[:10])
        if k >= len(spot5["day"]):
            return None, "data_end"
        E = f"{spot5['day'][k]}T09:20"
    # spot known at E: close of the last 5-minute bar ending <= E
    j = bisect_right(spot5["ts"], add_min(E, -5)) - 1
    if j < 0:
        return None, "no_spot"
    spot = spot5["c"][j]
    if spot <= stop:
        return None, "below_stop"
    risk = spot - stop
    target = spot + 4 * risk if ex in ("R4", "R4be") else None
    legs = legs_for(inst, spot, stop, cfg["step"], cfg["width"])
    exp, fills = None, None
    for e in chain.expiries:
        if e <= E[:10]:
            continue
        fl = [chain.price(e, K, kd, E) for kd, K, _ in legs]
        if all(x is not None and x > 0 for x in fl):
            exp, fills = e, fl
        break                                  # only the nearest expiry after today
    if exp is None:
        return None, "no_contract"
    qty = cfg["qty"]
    t = Trade(ix, E, exp, spot, stop, qty=qty, marks=[])
    t.fees = sum(order_cost(p, qty, sg < 0, E[:10]) for (kd, K, sg), p in zip(legs, fills))
    t.orders = len(legs)

    def value(at, same_day=True):
        tot, stale = 0.0, 0
        for (kd, K, sg), p0 in zip(legs, fills):
            p = chain.price(exp, K, kd, at)
            if p is None:
                p = chain.price(exp, K, kd, at, same_day=False)
                stale += 1
            if p is None:
                p = p0
            tot += sg * (p - p0) * qty
        return tot, stale

    def close_out(at, why):
        g, st = value(at)
        t.exit_ts, t.reason, t.gross, t.stale = at, why, g, st
        t.orders += len(legs)
        for (kd, K, sg), p0 in zip(legs, fills):
            p = chain.price(exp, K, kd, at) or chain.price(exp, K, kd, at, same_day=False) or p0
            t.fees += order_cost(p, qty, sg > 0, at[:10])
        t.marks.append((at, t.gross - t.fees))
        return t, ""

    be_done, cur = False, stop
    k = bisect_right(spot5["ts"], add_min(E, -5))       # first 5-minute bar starting at or after E
    last_day = None
    while k < len(spot5["ts"]):
        ts = spot5["ts"][k]
        d = ts[:10]
        end = add_min(ts, 5)
        if last_day is not None and d != last_day:      # mark the previous session's close
            g, _ = value(f"{last_day}T15:30")
            t.marks.append((f"{last_day}T15:30", g - t.fees))
        last_day = d
        if d == exp and end > f"{exp}T15:15":
            return close_out(f"{exp}T15:15", "expiry")
        if d > exp:
            return close_out(f"{exp}T15:15", "expiry")
        lo, hi = spot5["l"][k], spot5["h"][k]
        if lo <= cur:
            return close_out(end, "stop" if not be_done else "breakeven")
        if target is not None and hi >= target:
            return close_out(end, "target")
        if ex == "R4be" and not be_done and hi >= spot + risk:
            be_done, cur = True, max(cur, spot)
        k += 1
    return close_out(f"{last_day}T15:30", "data_end")


def simulate(ix, chain, spot5, bars, sig, sk, ex, inst, a, skips):
    out, busy_until = [], ""
    K = float(sk[3:])
    for i in sig:
        if not bars.atr[i] or bars.en[i] <= busy_until:
            continue
        stop = bars.l[i] - K * bars.atr[i]
        t, why = run_option_trade(ix, chain, spot5, bars, i, stop, ex, inst, a)
        if t is None:
            skips[why] = skips.get(why, 0) + 1
            continue
        out.append(t)
        busy_until = t.exit_ts
    return out


def control(ix, chain, spot5, bars, trades, trend, ex, inst, a, rng, pool_cache):
    key = (id(bars), trend)
    if key not in pool_cache:
        pool_cache[key] = [i for i in range(80, len(bars.c) - 1)
                           if (trend == "none" or bars.near10[i]) and bars.st[i][:10] >= a.start_date]
    pool, out = pool_cache[key], []
    for t in trades:
        frac = t.stop / t.spot
        for _ in range(a.control_draws):
            for _try in range(5):
                i = rng.choice(pool)
                c, _ = run_option_trade(ix, chain, spot5, bars, i, bars.c[i] * frac, ex, inst, a)
                if c is not None:
                    out.append(c.net(a.slippage))
                    break
    return out


def stats(tt, slip, cap):
    delta = {}
    for t in tt:
        prev = 0.0
        for d, m in t.marks:
            m_net = m - slip * t.qty * (t.orders if d == t.exit_ts else t.orders // 2)
            delta[d] = delta.get(d, 0.0) + m_net - prev
            prev = m_net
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
    nets = [t.net(slip) for t in tt]
    ls = cur = 0
    for x in nets:
        cur = cur + 1 if x <= 0 else 0
        ls = max(ls, cur)
    net = sum(nets)
    return {"n": len(tt), "net": net, "mdd": mdd, "ratio": net / mdd if mdd else (float("inf") if net > 0 else 0.0),
            "win": sum(x > 0 for x in nets) / len(nets) * 100 if nets else 0.0, "avg": net / len(tt) if tt else 0.0,
            "streak": ls, "yearly": yearly, "worst": min(nets, default=0.0), "best": max(nets, default=0.0),
            "losing": sum(v < 0 for v in yearly.values())}


def main():
    a = parse_args()
    a.results_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(a.seed)
    tfs, trends = ["1h", "4h", "1d"], ["near10", "none"]
    stops, exits = ["atr0.5", "atr1"], ["R4", "R4be", "hold"]
    insts = ["buy_call", "sell_put", "sell_put_stop", "put_spread"]
    rows, trade_rows = [], []
    for ix in a.indices:
        cfg = IDX[ix]
        raw = load_spot(a.root / cfg["spot"])
        chain = Chain(cfg, a.root)
        first_opt = chain.expiries[0]
        start = max(a.start_date, first_opt)
        spot5 = {"ts": [r[0] for r in raw], "l": [r[3] for r in raw], "h": [r[2] for r in raw], "c": [r[4] for r in raw]}
        spot5["day"] = sorted({r[0][:10] for r in raw})
        ok = monthly_ok(a.root / cfg["daily"])
        print(f"{ix}: spot {raw[0][0]} .. {raw[-1][0]}, options from {first_opt}", flush=True)
        pool_cache = {}
        for tf in tfs:
            bars = build_bars(resample(raw, tf), ok)
            for scan in SCANS:
                for trend in trends:
                    sig = signals(bars, scan, trend, start)
                    for sk in stops:
                        for ex in exits:
                            for inst in insts:
                                skips = {}
                                tt = simulate(ix, chain, spot5, bars, sig, sk, ex, inst, a, skips)
                                ctrl = control(ix, chain, spot5, bars, tt, trend, ex, inst, a, rng, pool_cache) if tt else []
                                row = {"ix": ix, "tf": tf, "scan": scan, "trend": trend, "sk": sk, "ex": ex, "inst": inst,
                                       "signals": len(sig), "skips": skips, "tt": tt,
                                       "ctrl": statistics.mean(ctrl) if ctrl else 0.0,
                                       "s": stats(tt, a.slippage, a.capital), "s0": stats(tt, 0.0, a.capital),
                                       "s2": stats(tt, 2 * a.slippage, a.capital),
                                       "h1": stats([t for t in tt if t.entry_ts < a.split_date], a.slippage, a.capital),
                                       "h2": stats([t for t in tt if t.entry_ts >= a.split_date], a.slippage, a.capital)}
                                rows.append(row)
                                x = row["s"]
                                print(f"{ix:6} {tf} {scan:20} {trend:6} {sk:6} {ex:4} {inst:13} n {x['n']:3} "
                                      f"win {x['win']:5.1f} avg {x['avg']:+7.0f} ctrl {row['ctrl']:+7.0f} net "
                                      f"{x['net'] / 1e5:+6.2f}L DD {x['mdd'] / 1e5:5.2f}L", flush=True)
                                for t in tt:
                                    trade_rows.append([ix, tf, scan, trend, sk, ex, inst, t.entry_ts, t.expiry, f"{t.spot:.2f}",
                                                       f"{t.stop:.2f}", t.exit_ts, t.reason, t.qty, f"{t.gross:.0f}",
                                                       f"{t.fees:.0f}", f"{t.net(a.slippage):.0f}", t.stale])

    # combined NIFTY + SENSEX books for the same cell
    combo = []
    if len(a.indices) > 1:
        by = {}
        for r in rows:
            by.setdefault((r["tf"], r["scan"], r["trend"], r["sk"], r["ex"], r["inst"]), []).append(r)
        for key, rr in by.items():
            tt = [t for r in rr for t in r["tt"]]
            combo.append({"key": key, "s": stats(tt, a.slippage, a.capital)})

    with (a.results_dir / f"{a.tag}_grid.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["index", "timeframe", "scan", "trend", "stop", "exit", "instrument", "signals", "trades", "win_pct",
                    "avg_net", "control_avg_net", "edge_per_trade", "net", "net_slip0", "net_slip2x", "max_dd",
                    "net_over_dd", "losing_years", "loss_streak", "worst", "best", "h1_avg", "h2_avg", "skips"])
        for r in rows:
            x = r["s"]
            w.writerow([r["ix"], r["tf"], r["scan"], r["trend"], r["sk"], r["ex"], r["inst"], r["signals"], x["n"],
                        f"{x['win']:.1f}", f"{x['avg']:.0f}", f"{r['ctrl']:.0f}", f"{x['avg'] - r['ctrl']:.0f}",
                        f"{x['net']:.0f}", f"{r['s0']['net']:.0f}", f"{r['s2']['net']:.0f}", f"{x['mdd']:.0f}",
                        f"{x['ratio']:.2f}", x["losing"], x["streak"], f"{x['worst']:.0f}", f"{x['best']:.0f}",
                        f"{r['h1']['avg']:.0f}", f"{r['h2']['avg']:.0f}",
                        ";".join(f"{k}={v}" for k, v in sorted(r["skips"].items()))])
    with (a.results_dir / f"{a.tag}_trades.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["index", "timeframe", "scan", "trend", "stop", "exit", "instrument", "entry_ts", "expiry", "spot",
                    "spot_stop", "exit_ts", "reason", "qty", "gross", "fees", "net", "stale_legs"])
        w.writerows(trade_rows)

    years = sorted({y for r in rows for y in r["s"]["yearly"]})

    def table(sel):
        out = ["| Index | TF | Scan | Trend | Stop | Exit | Instrument | Trades | Win % | Avg net | Random avg | Edge | "
               "H1 / H2 avg | Net (0 / 0.5 / 1 pt slip) | Max DD | Losing yrs | By year (Rs k) |",
               "|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---|---|---:|---:|---|"]
        for r in sel:
            x = r["s"]
            yr = " · ".join(f"{y[2:]}: {x['yearly'][y] / 1e3:+.0f}" for y in years if y in x["yearly"])
            out.append(f"| {r['ix']} | {r['tf']} | {r['scan']} | {r['trend']} | {r['sk']} | {r['ex']} | {r['inst']} | "
                       f"{x['n']} | {x['win']:.0f} | {x['avg']:+,.0f} | {r['ctrl']:+,.0f} | {x['avg'] - r['ctrl']:+,.0f} | "
                       f"{r['h1']['avg']:+,.0f} / {r['h2']['avg']:+,.0f} | {r['s0']['net'] / 1e5:+.2f}L / "
                       f"{x['net'] / 1e5:+.2f}L / {r['s2']['net'] / 1e5:+.2f}L | {x['mdd'] / 1e5:.2f}L | {x['losing']} | {yr} |")
        return out

    L = ["# Bullish patterns on NIFTY / SENSEX spot, traded with index options", "",
         f"- Indices: {', '.join(a.indices)}. NIFTY options from 2020, SENSEX from Oct 2024; spot to Jun 2026.",
         "- Signals on 1h / 4h / 1d spot bars; entry at the bar's close (next session 09:20 after 15:15); nearest expiry "
         "after the entry date; spot stop / R4 / breakeven / hold, and an exit at 15:15 on expiry day.",
         f"- Fixed qty: NIFTY 65, SENSEX 20. Full statutory costs plus {a.slippage:g} pt slippage per order side. "
         f"Rupees are per 1 lot; drawdown on the daily-marked equity. H1 = before {a.split_date}.",
         "- Random = the same instrument, stop % and exit on random bars of the same timeframe and trend state. "
         "Edge = average net per trade − random average.", ""]
    L += ["## Headline: atr1 stop, every index × timeframe × scan × instrument (near10)", ""]
    L += table([r for r in rows if r["sk"] == "atr1" and r["trend"] == "near10" and r["ex"] in ("R4be", "hold")])
    L += ["", "## Top 30 cells by edge over random (≥ 20 trades)", ""]
    L += table(sorted([r for r in rows if r["s"]["n"] >= 20], key=lambda r: -(r["s"]["avg"] - r["ctrl"]))[:30])
    L += ["", "## Top 30 cells by net ÷ max DD (≥ 20 trades)", ""]
    L += table(sorted([r for r in rows if r["s"]["n"] >= 20], key=lambda r: -r["s"]["ratio"])[:30])
    if combo:
        L += ["", "## NIFTY + SENSEX together, top 20 by net ÷ DD (≥ 20 trades)", "",
              "| TF | Scan | Trend | Stop | Exit | Instrument | Trades | Win % | Net | Max DD | Net ÷ DD | Losing yrs |",
              "|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|"]
        for c in sorted([c for c in combo if c["s"]["n"] >= 20], key=lambda c: -c["s"]["ratio"])[:20]:
            x = c["s"]
            L.append("| " + " | ".join(c["key"]) + f" | {x['n']} | {x['win']:.0f} | {x['net'] / 1e5:+.2f}L | "
                     f"{x['mdd'] / 1e5:.2f}L | {x['ratio']:.1f} | {x['losing']} |")
    L += ["", "## Every cell", ""]
    L += table(rows)
    (a.results_dir / f"{a.tag}_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
