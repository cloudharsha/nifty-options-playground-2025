#!/usr/bin/env python3
"""Short-term breakout (Chartink 'SHORT TERM BREAKOUTS' scan) + monthly uptrend filter.

Universe: today's NSE F&O stocks, full yfinance daily history in equity/data_max/.

Scan, evaluated at the close of day i (all daily bars, so knowable at i's close):
  1. Max(5, close)[i] > 1.05 x Max(120, close) as of 6 sessions ago
     (highest close of the last 5 days beats the 120-day closing high that ended
     6 days ago by 5%; i.e. a fresh breakout above the ~4-month high)
  2. volume[i] > SMA(volume, 5)[i]       (Chartink's SMA includes today)
  3. close[i] > close[i-1]
Signal modes:
  all    every day the scan passes (what the Chartink screener lists daily)
  first  only the first scan hit after 10 sessions without one (one per breakout)
Monthly trend filter (completed months only, same definitions as
run_trend_pattern_strategy.py):
  none   no filter (baseline)
  ath3   an all-time-high monthly close within the last 3 completed months
  near10 last completed monthly close within 10% of the all-time-high monthly close
Trade:
  entry  next session's open (skipped if it opens at or below the stop)
  stop   the signal (breakout) day's low
  exits  R2 / R3 / R4 target (60-session time exit), or
         trailP   stop ratchets to the latest confirmed 3-bar swing low (250-session cap)
         trailC   chandelier: highest high since entry - 3 x ATR(14) (250-session cap)
  Trailing stops are updated from bar i's close and apply from bar i+1. A bar that
  touches both stop and target counts as a stop. Gaps through the stop fill at the open.
Costs: cash delivery (Rs 20/order, STT 0.1% both sides, stamp, exchange, SEBI, DP, GST)
+ 5 bps slippage per side, about 37 bps round trip on Rs 1L.
Control: each trade replayed at a random session of the same stock where the same
monthly trend state holds, entry at the open, same stop %, same exit rule (3 seeds).
Book: risk 1% / 2% of closed-trade equity per trade, notional = risk / stop distance,
capped by free cash (no leverage), one position per stock, Rs 10L start.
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


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", type=Path, default=ROOT / "equity" / "data_max")
    ap.add_argument("--lots-file", type=Path, default=ROOT / "equity" / "fo_lot_sizes.csv", help="stock universe")
    ap.add_argument("--results-dir", type=Path, default=ROOT / "backtesting" / "results" / "equity-chart-patterns")
    ap.add_argument("--start-date", default="2012-01-01")
    ap.add_argument("--end-date", default="2026-11-26")
    ap.add_argument("--recent-date", default="2024-11-27")
    ap.add_argument("--capital", type=float, default=1_000_000.0)
    ap.add_argument("--risks", type=float, nargs="+", default=[0.01, 0.02])
    ap.add_argument("--breakout-pct", type=float, default=0.05, help="scan condition 1 margin (Chartink 1.05)")
    ap.add_argument("--lookback", type=int, default=120)
    ap.add_argument("--recent-window", type=int, default=5)
    ap.add_argument("--chandelier-atr", type=float, default=3.0)
    ap.add_argument("--max-hold", type=int, default=60)
    ap.add_argument("--trail-max-hold", type=int, default=250)
    ap.add_argument("--break-pct", type=float, default=0.25, help="split history at open/prev-close gaps above this")
    ap.add_argument("--stock-slippage", type=float, default=0.0005)
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--tag", default="short_term_breakout")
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
    atr: list = field(default_factory=list)
    piv: list = field(default_factory=list)
    trend: dict = field(default_factory=dict)
    scan: list = field(default_factory=list)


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


def build(sym, path, a):
    day, o, h, l, c, v = load(path, a.end_date)
    if len(c) < 900:
        return None
    n = len(c)
    seg, sid = [0] * n, 0
    for i in range(1, n):
        if abs(o[i] / c[i - 1] - 1) > a.break_pct:
            sid += 1
        seg[i] = sid
    s = Stock(sym, day, o, h, l, c, v, seg)
    # ATR(14), Wilder, per segment
    atr, at, trs = [None] * n, None, []
    for i in range(n):
        if i == 0 or seg[i] != seg[i - 1]:
            at, trs = None, []
            tr = h[i] - l[i]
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
    # latest 3-bar swing low confirmed by bar i's close
    piv, last = [None] * n, None
    for i in range(n):
        if i > 0 and seg[i] != seg[i - 1]:
            last = None
        j = i - 3
        if j >= 3 and seg[j - 3] == seg[i] and l[j] < min(l[j - 3:j]) and l[j] <= min(l[j + 1:i + 1]):
            last = l[j]
        piv[i] = last
    s.piv = piv
    # monthly trend (completed months only)
    months, mclose = [], []
    for d, x in zip(day, c):
        if months and months[-1] == d[:7]:
            mclose[-1] = x
        else:
            months.append(d[:7]); mclose.append(x)
    tm = {"ath3": {}, "near10": {}}
    mx, runmax = -1.0, []
    for x in mclose:
        mx = max(mx, x); runmax.append(mx)
    for k, m in enumerate(months):
        ok = k >= 36
        ath = runmax[k - 1] if k else 0
        tm["ath3"][m] = ok and max(mclose[k - 3:k]) >= ath - 1e-9
        tm["near10"][m] = ok and mclose[k - 1] >= 0.90 * ath
    s.trend = {"none": [True] * n, **{k: [tm[k][d[:7]] for d in day] for k in tm}}
    # Chartink scan
    W, LB = a.recent_window, a.lookback
    first_i = W + LB          # needs c[i-W-LB+1 .. i]
    scan = [False] * n
    for i in range(first_i, n):
        if seg[i - first_i] != seg[i]:
            continue
        mx5 = max(c[i - W + 1:i + 1])
        ref = max(c[i - W - LB + 1:i - W + 1])     # 120 closes ending 6 sessions ago
        if mx5 <= (1 + a.breakout_pct) * ref:
            continue
        if v[i] <= 0 or v[i] <= sum(v[i - 4:i + 1]) / 5:
            continue
        if c[i] <= c[i - 1]:
            continue
        scan[i] = True
    s.scan = scan
    return s


# ------------------------------------------------------------------ trades
@dataclass
class T:
    sym: str
    sig_day: str
    entry_day: str
    entry: float
    stop0: float
    exit_day: str = ""
    exit_px: float = 0.0
    reason: str = ""
    bars: int = 0
    net_ret: float = 0.0


def run_trade(s, i0, fill, stop, ex, a):
    risk = fill - stop
    stop0 = stop
    target = fill + float(ex[1:]) * risk if ex.startswith("R") else None
    cap = a.max_hold if target is not None else a.trail_max_hold
    hh = fill
    n = len(s.c)
    for i in range(i0, n):
        o, h, l = s.o[i], s.h[i], s.l[i]
        if s.seg[i] != s.seg[i0]:
            return i - 1, s.c[i - 1], "corp_action"
        if i > i0 and o <= stop:
            return i, o, "stop_gap" if stop <= stop0 + 1e-12 else "trail_gap"
        if l <= stop:
            return i, stop, "stop" if stop <= stop0 + 1e-12 else "trail_stop"
        if target is not None:
            if i > i0 and o >= target:
                return i, o, "target_gap"
            if h >= target:
                return i, target, "target"
        if i - i0 >= cap:
            return i, s.c[i], "time"
        if i == n - 1:
            return i, s.c[i], "data_end"
        # update trailing stop from this bar's completed data, effective next bar
        hh = max(hh, h)
        if ex == "trailP" and s.piv[i] is not None:
            stop = max(stop, s.piv[i])
        elif ex == "trailC" and s.atr[i] is not None:
            stop = max(stop, hh - a.chandelier_atr * s.atr[i])
    return n - 1, s.c[n - 1], "data_end"


def cost_frac(entry, exit_px, a):
    notional = 100000.0
    q = notional / entry
    buy, sell = entry * (1 + a.stock_slippage) * q, exit_px * (1 - a.stock_slippage) * q
    exch = 0.0000297 * (buy + sell); sebi = 0.000001 * (buy + sell)
    cost = 40 + exch + sebi + 0.001 * (buy + sell) + 0.00015 * buy + 0.18 * (40 + exch + sebi + 15.34) + 15.34
    return (sell - buy - cost) / notional


def signals(s, trend, mode):
    tr = s.trend[trend]
    out, last_hit = [], -10**9
    for i in range(len(s.c) - 1):
        if not s.scan[i]:
            continue
        fresh = i - last_hit > 10
        last_hit = i
        if mode == "first" and not fresh:
            continue
        if tr[i]:
            out.append(i)
    return out


def simulate(s, sig, ex, a, gaps):
    sig = set(sig)
    trades = []
    i, n = 1, len(s.c)
    while i < n:
        j = i - 1
        if j in sig and s.day[i] >= a.start_date and s.seg[i] == s.seg[j]:
            fill, stop = s.o[i], s.l[j]
            if fill <= stop:
                gaps[0] += 1
                i += 1
                continue
            ei, px, why = run_trade(s, i, fill, stop, ex, a)
            t = T(s.sym, s.day[j], s.day[i], fill, stop, s.day[ei], px, why, ei - i + 1)
            t.net_ret = cost_frac(fill, px, a)
            trades.append(t)
            i = ei + 1
            continue
        i += 1
    return trades


def control(s, trades, state, ex, a, rng):
    idx = [i for i in range(1, len(s.c) - 1) if state[i - 1] and s.seg[i] == s.seg[i - 1] and s.day[i] >= a.start_date]
    out = []
    if not idx:
        return out
    for t in trades:
        i0 = rng.choice(idx)
        fill = s.o[i0]
        stop = fill * (t.stop0 / t.entry)
        ei, px, why = run_trade(s, i0, fill, stop, ex, a)
        c = T(s.sym, s.day[i0 - 1], s.day[i0], fill, stop, s.day[ei], px, why, ei - i0 + 1)
        c.net_ret = cost_frac(fill, px, a)
        out.append(c)
    return out


def net_r(t):
    return t.net_ret / ((t.entry - t.stop0) / t.entry)


def _date(x):
    return dt.date.fromisoformat(x)


def book(trades, a, risk):
    evs = []
    for k, t in enumerate(trades):
        evs.append((t.entry_day, 1, k))
        evs.append((t.exit_day, 2 if t.exit_day == t.entry_day else 0, k))
    evs.sort(key=lambda e: (e[0], e[1], e[2]))
    eq = peak = a.capital
    mdd = mdd_rs = 0.0
    open_notional, open_ = 0.0, {}
    taken, yearly = 0, {}
    for d, kind, k in evs:
        t = trades[k]
        if kind == 1:
            if any(trades[j].sym == t.sym for j in open_):
                continue
            want = risk * eq / ((t.entry - t.stop0) / t.entry)
            free = eq - open_notional
            if free < 0.1 * want:
                continue
            notional = min(want, free)
            open_[k] = notional
            open_notional += notional
            taken += 1
        elif k in open_:
            notional = open_.pop(k)
            open_notional -= notional
            pnl = notional * t.net_ret
            eq += pnl
            yearly[d[:4]] = yearly.get(d[:4], 0.0) + pnl
            peak = max(peak, eq)
            mdd = max(mdd, (peak - eq) / peak)
            mdd_rs = max(mdd_rs, peak - eq)
    yrs = (_date(a.end_date) - _date(a.start_date)).days / 365.25
    cagr = ((eq / a.capital) ** (1 / yrs) - 1) * 100 if eq > 0 else -100.0
    return {"n": taken, "final": eq, "cagr": cagr, "mdd": mdd * 100, "mdd_rs": mdd_rs, "yearly": yearly}


def tstats(trades, recent):
    if not trades:
        return {"n": 0}
    r = [net_r(t) for t in trades]
    sd = statistics.stdev(r) if len(r) > 1 else 0.0
    rr = [net_r(t) for t in trades if t.entry_day >= recent]
    return {"n": len(r), "win": sum(x > 0 for x in r) / len(r) * 100, "r": statistics.mean(r),
            "bps": statistics.mean(t.net_ret for t in trades) * 1e4,
            "t": statistics.mean(r) / (sd / math.sqrt(len(r))) if sd else 0.0,
            "stop": statistics.median((t.entry - t.stop0) / t.entry * 100 for t in trades),
            "bars": statistics.median(t.bars for t in trades),
            "rn": len(rr), "rr": statistics.mean(rr) if rr else float("nan")}


def fmt(x, nd=2):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "-"
    return f"{x:,.{nd}f}"


def main():
    a = parse_args()
    a.results_dir.mkdir(parents=True, exist_ok=True)
    stocks, skipped = [], []
    for r in csv.DictReader(a.lots_file.open(encoding="utf-8")):
        sym = r["symbol"].replace("&", "_")
        p = a.data_dir / f"{sym}_1d.csv"
        if not p.exists():
            skipped.append((sym, "no file")); continue
        s = build(sym, p, a)
        if s is None:
            skipped.append((sym, "< 900 bars")); continue
        stocks.append(s)
    nscan = sum(sum(1 for i, x in enumerate(s.scan) if x and s.day[i] >= a.start_date) for s in stocks)
    print(f"{len(stocks)} stocks; skipped {len(skipped)}; raw scan hits since {a.start_date}: {nscan}")

    trends, modes, exits = ["none", "ath3", "near10"], ["all", "first"], ["R2", "R3", "R4", "trailP", "trailC"]
    rows, keep = [], {}
    for tr in trends:
        for md in modes:
            for ex in exits:
                allt, ctrl, gaps = [], [], [0]
                for s in stocks:
                    tt = simulate(s, signals(s, tr, md), ex, a, gaps)
                    allt += tt
                    for k in range(a.seeds if tt else 0):
                        ctrl += control(s, tt, s.trend[tr], ex, a, random.Random(f"{s.sym}|{k}|{tr}|{md}|{ex}"))
                keep[(tr, md, ex)] = allt
                row = {"tr": tr, "md": md, "ex": ex, "gaps": gaps[0], "all": tstats(allt, a.recent_date),
                       "ctrl": tstats(ctrl, a.recent_date), "reasons": {}}
                for t in allt:
                    row["reasons"][t.reason] = row["reasons"].get(t.reason, 0) + 1
                yr = {}
                for t in allt:
                    yr.setdefault(t.entry_day[:4], []).append(net_r(t))
                row["year_r"] = {y: (len(v), statistics.mean(v)) for y, v in yr.items()}
                for risk in a.risks:
                    row[f"book_{risk}"] = book(sorted(allt, key=lambda t: t.entry_day), a, risk)
                rows.append(row)
                x, b = row["all"], row[f"book_{a.risks[0]}"]
                print(f"{tr:6} {md:5} {ex:6}: n {x.get('n', 0):5} win {fmt(x.get('win'), 1)} R {fmt(x.get('r'))} "
                      f"ctrl {fmt(row['ctrl'].get('r'))} recent {fmt(x.get('rr'))} | book CAGR {b['cagr']:.2f}% DD {b['mdd']:.1f}%")

    tag = a.tag
    with (a.results_dir / f"{tag}_grid.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        hdr = ["trend", "signal_mode", "exit", "trades", "win_pct", "net_R", "net_bps", "t_stat", "median_stop_pct",
               "median_bars", "recent_n", "recent_net_R", "ctrl_n", "ctrl_net_R", "ctrl_net_bps", "gap_below_stop_skips"]
        for risk in a.risks:
            hdr += [f"book_{risk:g}_trades", f"book_{risk:g}_final", f"book_{risk:g}_cagr", f"book_{risk:g}_mdd_pct",
                    f"book_{risk:g}_mdd_rs"]
        w.writerow(hdr)
        for r in rows:
            x, c = r["all"], r["ctrl"]
            line = [r["tr"], r["md"], r["ex"], x.get("n", 0), fmt(x.get("win"), 1), fmt(x.get("r"), 3), fmt(x.get("bps"), 1),
                    fmt(x.get("t")), fmt(x.get("stop")), x.get("bars", ""), x.get("rn", 0), fmt(x.get("rr"), 3),
                    c.get("n", 0), fmt(c.get("r"), 3), fmt(c.get("bps"), 1), r["gaps"]]
            for risk in a.risks:
                b = r[f"book_{risk}"]
                line += [b["n"], f"{b['final']:.0f}", f"{b['cagr']:.2f}", f"{b['mdd']:.1f}", f"{b['mdd_rs']:.0f}"]
            w.writerow(line)

    with (a.results_dir / f"{tag}_trades.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["trend", "signal_mode", "exit", "symbol", "signal_day", "entry_day", "entry", "stop", "stop_pct",
                    "exit_day", "exit_px", "exit_reason", "bars", "net_ret_pct", "net_R", "status"])
        for (tr, md, ex), tt in keep.items():
            if tr != "near10" or md != "first":
                continue
            for t in sorted(tt, key=lambda t: t.entry_day):
                w.writerow([tr, md, ex, t.sym, t.sig_day, t.entry_day, f"{t.entry:.4f}", f"{t.stop0:.4f}",
                            f"{(t.entry - t.stop0) / t.entry * 100:.2f}", t.exit_day, f"{t.exit_px:.4f}", t.reason,
                            t.bars, f"{t.net_ret * 100:.3f}", f"{net_r(t):.3f}", "TRADED"])

    L = ["# Short-term breakout (Chartink scan) + monthly uptrend — daily, F&O stocks", ""]
    L.append(f"- Stocks: {len(stocks)} of today's F&O list (yfinance daily, `equity/data_max/`). Skipped {len(skipped)}: "
             + ", ".join(f"{s} ({r})" for s, r in skipped) + ". Survivorship bias applies.")
    L.append(f"- Scan: Max({a.recent_window}, close) > {1 + a.breakout_pct:g} x Max({a.lookback}, close) "
             f"{a.recent_window + 1} sessions ago; volume > SMA(volume, 5); close > previous close. "
             f"Raw scan hits since {a.start_date}: {nscan:,}.")
    L.append("- Signal modes: `all` = every scan day; `first` = first hit after 10 quiet sessions. "
             "Trend: `none`, `ath3` (ATH monthly close in the last 3 completed months), `near10` (last monthly close within 10% of ATH).")
    L.append(f"- Entry next session's open (skipped if at/below the stop); stop = signal-day low. Exits R2/R3/R4 "
             f"(time exit {a.max_hold} sessions), trailP (latest 3-bar swing low), trailC (highest high − "
             f"{a.chandelier_atr:g} ATR); trails capped at {a.trail_max_hold} sessions.")
    L.append(f"- Entries {a.start_date} to {a.end_date}; 'recent' = from {a.recent_date}. Costs: cash delivery + "
             f"{a.stock_slippage * 1e4:g} bps slippage per side (~37 bps round trip).")
    L.append(f"- Book: Rs {a.capital:,.0f} start, risk {', '.join(f'{x * 100:g}%' for x in a.risks)} of closed-trade equity "
             "per trade, notional = risk / stop distance, capped by free cash, one position per stock. Max DD in Rs on that book.")
    L.append("- Control: random open entries on the same stock in the same monthly-trend state, same stop %, same exit.")
    L.append("")
    L.append("| Trend | Signals | Exit | Trades | Win % | Net R | Net bps | t | Control R | Stop % | Days | Recent n / R | "
             + " | ".join(f"Book {x * 100:g}% CAGR / DD % / DD Rs" for x in a.risks) + " |")
    L.append("|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|" + "---|" * len(a.risks))
    for r in rows:
        x = r["all"]
        if not x.get("n"):
            continue
        bk = " | ".join(f"{r[f'book_{k}']['cagr']:.1f}% / {r[f'book_{k}']['mdd']:.1f}% / {r[f'book_{k}']['mdd_rs'] / 1e5:.2f}L"
                        for k in a.risks)
        L.append(f"| {r['tr']} | {r['md']} | {r['ex']} | {x['n']:,} | {fmt(x['win'], 1)} | {fmt(x['r'])} | {fmt(x['bps'], 0)} | "
                 f"{fmt(x['t'])} | {fmt(r['ctrl'].get('r'))} | {fmt(x['stop'])} | {x['bars']} | {x['rn']} / {fmt(x['rr'])} | {bk} |")
    years = [str(y) for y in range(int(a.start_date[:4]), int(a.end_date[:4]) + 1)]
    L += ["", "## Net R per trade by entry year (n / R), signals = first", "",
          "| Trend | Exit | " + " | ".join(years) + " |", "|---|---|" + "---|" * len(years)]
    for r in rows:
        if r["md"] == "first":
            L.append(f"| {r['tr']} | {r['ex']} | " + " | ".join(
                f"{r['year_r'][y][0]} / {r['year_r'][y][1]:+.2f}" if y in r["year_r"] else "-" for y in years) + " |")
    L += ["", f"## {a.risks[0] * 100:g}%-risk book P/L by year (Rs thousands), signals = first", "",
          "| Trend | Exit | " + " | ".join(years) + " |", "|---|---|" + "---:|" * len(years)]
    for r in rows:
        if r["md"] == "first":
            y = r[f"book_{a.risks[0]}"]["yearly"]
            L.append(f"| {r['tr']} | {r['ex']} | " + " | ".join(f"{y.get(k, 0) / 1000:,.0f}" for k in years) + " |")
    L += ["", "## Exit reasons, signals = first", ""]
    for r in rows:
        if r["md"] == "first":
            L.append(f"- {r['tr']} / {r['ex']}: " + ", ".join(f"{k} {v}" for k, v in sorted(r["reasons"].items())))
    (a.results_dir / f"{tag}_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote", a.results_dir / f"{tag}_summary.md")


if __name__ == "__main__":
    main()
