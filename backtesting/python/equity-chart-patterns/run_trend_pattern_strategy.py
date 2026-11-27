#!/usr/bin/env python3
"""Trend Pattern Trading Strategy (draft of 27 Nov 2026), backtested as written.

Universe: today's F&O stocks + indices (NIFTY, BANKNIFTY, SENSEX, NIFTY IT, NIFTY
Midcap 50) + commodities (GOLDBEES, SILVERBEES, and COMEX/NYMEX continuous futures
for gold, silver, copper, crude, natural gas), full yfinance daily history in
equity/data_max/ (IDX_* and CMD_* files for the non-stocks).

1. Monthly trend filter (completed months only):
     ath3   an all-time-high monthly close within the last 3 completed months
     near5  last completed monthly close within 5% of the all-time-high monthly close
     near10 the same within 10%
2. Oversold during the correction (window before the pattern, see each pattern):
     d40 / d35  daily RSI(14) <= 40 / 35
     w45        weekly RSI(14) <= 45 (weekly bar to date, knowable at the daily close)
3. Daily pattern, entry by buy-stop next session at the trigger:
     flag     pole >= 5% in 7 bars, flag 3-12 bars retracing <= 50%; pivot = flag low;
              oversold window = 20 bars before the pole top
     cup      cup 15-130 bars, 10-40% deep, rims within 5%; handle 3-15 bars, <= 15%;
              pivot = handle low; oversold window = the cup
     rsi_turn no pattern: oversold in the last 10 bars and today closes above
              yesterday's high; pivot = 10-bar low (baseline: is the pattern needed?)
4. Stop = pivot low - 1 x daily ATR(14) at the signal bar.
5. Exits: R2 / R3 targets (60-session time exit), or 'trail': no target, the stop
   ratchets up to (latest confirmed 3-bar pivot low - 1 ATR), 250-session cap.
6. Repetition: 'last' = previous trade on the same instrument (same config) won;
   'rate' = at least 2 prior closed trades there and >= 50% of them won.
7. Sizing: risk 1% or 2% of current (closed-trade) equity per trade;
   notional = risk / stop distance, capped by free cash (no leverage); Rs 10L start.
Costs: stocks cash delivery (Rs 20/order, STT 0.1% both sides, stamp, exchange,
SEBI, DP, GST) + 5 bps slippage per side; indices and commodities as futures,
flat 10 bps round trip including slippage.
Fills: gaps fill at the open; a bar that fills the entry and touches the stop is a
stop; targets cannot fill on the entry bar.
Control: per pattern trade, a random entry on the same instrument at a bar where
the same trend + oversold state holds, same stop %, same exit rule.
"""
from __future__ import annotations

import argparse
import csv
import math
import random
import statistics
from dataclasses import dataclass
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
    ap.add_argument("--atr-mult", type=float, default=1.0)
    ap.add_argument("--max-hold", type=int, default=60)
    ap.add_argument("--trail-max-hold", type=int, default=250)
    ap.add_argument("--break-pct", type=float, default=0.25)
    ap.add_argument("--stock-slippage", type=float, default=0.0005)
    ap.add_argument("--fut-cost", type=float, default=0.0010, help="round trip, indices/commodities")
    ap.add_argument("--seeds", type=int, default=3)
    return ap.parse_args()


# ------------------------------------------------------------------ data + indicators
@dataclass
class Inst:
    sym: str
    group: str
    day: list
    o: list
    h: list
    l: list
    c: list
    seg: list
    rsi: list
    wrsi: list
    atr: list
    piv: list        # piv[i] = latest pivot low confirmed by bar i's close (k=3), or None
    trend: dict      # name -> list[bool]


def load(path, end):
    day, o, h, l, c = [], [], [], [], []
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d = r["timestamp"][:10]
            if d > end:
                continue
            try:
                v = [float(r[k]) for k in ("open", "high", "low", "close")]
            except ValueError:
                continue
            if min(v) <= 0 or any(math.isnan(x) for x in v):
                continue
            if day and d == day[-1]:
                continue
            day.append(d); o.append(v[0]); h.append(max(v)); l.append(min(v)); c.append(v[3])
    return day, o, h, l, c


def wilder_rsi(closes, n=14):
    out = [None] * len(closes)
    ag = al = None
    buf = []
    for i in range(1, len(closes)):
        ch = closes[i] - closes[i - 1]
        g, ls = max(ch, 0.0), max(-ch, 0.0)
        if ag is None:
            buf.append((g, ls))
            if len(buf) < n:
                continue
            ag, al = sum(x[0] for x in buf) / n, sum(x[1] for x in buf) / n
        else:
            ag, al = (ag * (n - 1) + g) / n, (al * (n - 1) + ls) / n
        out[i] = 100.0 if al == 0 else 100 - 100 / (1 + ag / al)
    return out


def build(sym, group, path, a):
    day, o, h, l, c = load(path, a.end_date)
    if len(c) < 900:
        return None
    n = len(c)
    seg, sid = [0] * n, 0
    for i in range(1, n):
        if abs(o[i] / c[i - 1] - 1) > a.break_pct:
            sid += 1
        seg[i] = sid
    # daily RSI and ATR per segment
    rsi, atr = [None] * n, [None] * n
    starts = [0] + [i for i in range(1, n) if seg[i] != seg[i - 1]] + [n]
    for s, e in zip(starts[:-1], starts[1:]):
        r = wilder_rsi(c[s:e])
        rsi[s:e] = r
        at = None
        trs = []
        for i in range(s, e):
            tr = h[i] - l[i] if i == s else max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
            if at is None:
                trs.append(tr)
                if len(trs) == 14:
                    at = sum(trs) / 14
            else:
                at = (at * 13 + tr) / 14
            atr[i] = at
    # weekly RSI to date: completed ISO weeks + today's close as the forming week's close
    import datetime as _dt
    wk = [_dt.date.fromisoformat(d).isocalendar()[:2] for d in day]
    wrsi = [None] * n
    ag = al = None
    buf = []
    last_wclose = None          # close of the last completed week
    for i in range(n):
        if i > 0 and wk[i] != wk[i - 1]:
            # week i-1 completed with close c[i-1]
            if last_wclose is not None:
                ch = c[i - 1] - last_wclose
                g, ls = max(ch, 0.0), max(-ch, 0.0)
                if ag is None:
                    buf.append((g, ls))
                    if len(buf) == 14:
                        ag, al = sum(x[0] for x in buf) / 14, sum(x[1] for x in buf) / 14
                else:
                    ag, al = (ag * 13 + g) / 14, (al * 13 + ls) / 14
            last_wclose = c[i - 1]
        if ag is not None and last_wclose is not None:
            ch = c[i] - last_wclose
            g, ls = max(ch, 0.0), max(-ch, 0.0)
            pag, pal = (ag * 13 + g) / 14, (al * 13 + ls) / 14
            wrsi[i] = 100.0 if pal == 0 else 100 - 100 / (1 + pag / pal)
    # pivots (k=3) confirmed at i
    piv = [None] * n
    last = None
    for i in range(n):
        j = i - 3
        if j >= 3 and seg[j - 3] == seg[i] and l[j] < min(l[j - 3:j]) and l[j] <= min(l[j + 1:i + 1]):
            last = l[j]
        if i > 0 and seg[i] != seg[i - 1]:
            last = None
        piv[i] = last
    # monthly trend filters (completed months)
    months, mclose = [], []
    for d, x in zip(day, c):
        if months and months[-1] == d[:7]:
            mclose[-1] = x
        else:
            months.append(d[:7]); mclose.append(x)
    runmax, mx = [], -1.0
    for x in mclose:
        mx = max(mx, x); runmax.append(mx)
    tm = {"ath3": {}, "near5": {}, "near10": {}}
    for k, m in enumerate(months):
        ok_hist = k >= 36
        ath = runmax[k - 1] if k else 0
        tm["ath3"][m] = ok_hist and max(mclose[k - 3:k]) >= ath - 1e-9
        tm["near5"][m] = ok_hist and mclose[k - 1] >= 0.95 * ath
        tm["near10"][m] = ok_hist and mclose[k - 1] >= 0.90 * ath
    trend = {name: [tm[name][d[:7]] for d in day] for name in tm}
    inst = Inst(sym, group, day, o, h, l, c, seg, rsi, wrsi, atr, piv, trend)
    inst.rsi_f = [999.0 if x is None else x for x in rsi]
    inst.wrsi_f = [999.0 if x is None else x for x in wrsi]
    return inst


# ------------------------------------------------------------------ signals: (i, trigger, pivot, pid, win_lo, win_hi)
def flag_signals(s, pole=0.05):
    out = []
    for i in range(30, len(s.c) - 1):
        p = max(range(i - 12, i + 1), key=lambda k: (s.h[k], k))
        if i - p < 3 or s.seg[p - 27] != s.seg[i]:
            continue
        top, base = s.h[p], min(s.l[p - 7:p + 1])
        hgt = top - base
        if hgt / base < pole:
            continue
        flo, fhi = min(s.l[p + 1:i + 1]), max(s.h[p + 1:i + 1])
        if (top - flo) / hgt > 0.5:
            continue
        out.append((i, fhi, flo, ("flag", p), p - 27, p))
    return out


def cup_signals(s):
    out = []
    for i in range(150, len(s.c) - 1):
        r = max(range(i - 15, i + 1), key=lambda k: (s.h[k], k))
        if not 3 <= i - r <= 15:
            continue
        a0, a1 = r - 130, r - 15
        if a0 < 0 or s.seg[a0] != s.seg[i]:
            continue
        lw = s.h[a0:a1 + 1]
        L = a0 + max(range(len(lw)), key=lambda k: (lw[k], k))
        left, rim = s.h[L], s.h[r]
        if max(s.h[L + 1:r]) > max(left, rim) or abs(rim / left - 1) > 0.05:
            continue
        bseg = s.l[L:r + 1]
        bi = min(range(len(bseg)), key=lambda k: bseg[k])
        depth = (left - bseg[bi]) / left
        if not 0.10 <= depth <= 0.40 or not 0.2 <= bi / (r - L) <= 0.8:
            continue
        hlo, hhi = min(s.l[r + 1:i + 1]), max(s.h[r + 1:i + 1])
        if (rim - hlo) / rim > 0.15 or (rim - hlo) > 0.5 * (left - bseg[bi]):
            continue
        out.append((i, hhi, hlo, ("cup", L, r), L, r))
    return out


def turn_signals(s):
    out = []
    for i in range(15, len(s.c) - 1):
        if s.seg[i - 10] == s.seg[i] and s.c[i] > s.h[i - 1]:
            out.append((i, s.h[i], min(s.l[i - 9:i + 1]), ("turn", i), i - 10, i))
    return out


def oversold(s, kind, lo, hi):
    lo = max(lo, 0)
    if kind == "d40" or kind == "d35":
        return min(s.rsi_f[lo:hi + 1]) <= (40 if kind == "d40" else 35)
    return min(s.wrsi_f[lo:hi + 1]) <= 45


# ------------------------------------------------------------------ trade engine
@dataclass
class T:
    sym: str
    group: str
    entry_day: str
    entry: float
    stop0: float
    exit_day: str = ""
    exit_px: float = 0.0
    reason: str = ""
    bars: int = 0
    net_ret: float = 0.0     # net return on notional (costs at Rs 1L notional for stocks)
    ctrl: bool = False


def run_trade(s, i0, fill, stop, exit_rule, a):
    """Walk from entry bar i0. Returns (exit_i, exit_px, reason)."""
    risk = fill - stop
    stop0 = stop
    target = fill + float(exit_rule[1:]) * risk if exit_rule != "trail" else None
    cap = a.trail_max_hold if exit_rule == "trail" else a.max_hold
    n = len(s.c)
    for i in range(i0, n):
        o, h, l = s.o[i], s.h[i], s.l[i]
        first = i == i0
        if s.seg[i] != s.seg[i0]:
            return i - 1, s.c[i - 1], "corp_action"
        if not first and o <= stop:
            return i, o, "stop_gap"
        if l <= stop:
            return i, stop, "stop" if stop <= stop0 + 1e-12 else "trail_stop"
        if target is not None and not first:
            if o >= target:
                return i, o, "target_gap"
            if h >= target:
                return i, target, "target"
        if i - i0 >= cap:
            return i, o, "time"
        if i == n - 1:
            return i, s.c[i], "data_end"
        if exit_rule == "trail" and s.piv[i] is not None and s.atr[i] is not None:
            stop = max(stop, s.piv[i] - a.atr_mult * s.atr[i])
    return n - 1, s.c[n - 1], "data_end"


def cost_frac(s, entry, exit_px, a):
    if s.group == "stock":
        notional = 100000.0
        q = notional / entry
        buy, sell = entry * (1 + a.stock_slippage) * q, exit_px * (1 - a.stock_slippage) * q
        exch = 0.0000297 * (buy + sell); sebi = 0.000001 * (buy + sell)
        cost = 40 + exch + sebi + 0.001 * (buy + sell) + 0.00015 * buy + 0.18 * (40 + exch + sebi + 15.34) + 15.34
        return (sell - buy - cost) / notional
    return (exit_px - entry) / entry - a.fut_cost


def simulate(s, sigs, exit_rule, a):
    by_i = {}
    for sg in sigs:
        by_i.setdefault(sg[0], sg)
    trades, used = [], set()
    i, n = 1, len(s.c)
    while i < n:
        sg = by_i.get(i - 1)
        if sg is not None and sg[3] not in used and s.day[i] >= a.start_date and s.seg[i] == s.seg[i - 1] \
                and s.atr[i - 1] is not None and s.h[i] >= sg[1]:
            fill = max(s.o[i], sg[1])
            stop = sg[2] - a.atr_mult * s.atr[i - 1]
            if fill > stop:
                used.add(sg[3])
                ei, px, why = run_trade(s, i, fill, stop, exit_rule, a)
                t = T(s.sym, s.group, s.day[i], fill, stop, s.day[ei], px, why, ei - i + 1)
                t.net_ret = cost_frac(s, fill, px, a)
                trades.append(t)
                i = ei + 1
                continue
        i += 1
    return trades


def control(s, trades, state, exit_rule, a, rng):
    idx = [i for i in range(1, len(s.c) - 1) if state[i - 1] and s.seg[i] == s.seg[i - 1] and s.day[i] >= a.start_date]
    out = []
    if not idx:
        return out
    for t in trades:
        i0 = rng.choice(idx)
        fill = s.o[i0]
        stop = fill * (t.stop0 / t.entry)
        ei, px, why = run_trade(s, i0, fill, stop, exit_rule, a)
        c = T(s.sym, s.group, s.day[i0], fill, stop, s.day[ei], px, why, ei - i0 + 1, ctrl=True)
        c.net_ret = cost_frac(s, fill, px, a)
        out.append(c)
    return out


def net_r(t):
    return t.net_ret / ((t.entry - t.stop0) / t.entry)


def repeat_keep(trades, mode):
    if mode == "none":
        return list(trades)
    by = {}
    for t in trades:
        by.setdefault(t.sym, []).append(t)
    out = []
    for ts in by.values():
        ts.sort(key=lambda t: t.entry_day)
        for k, t in enumerate(ts):
            closed = [x for x in ts[:k] if x.exit_day < t.entry_day]
            if mode == "last":
                if closed and max(closed, key=lambda x: x.exit_day).net_ret > 0:
                    out.append(t)
            else:
                if len(closed) >= 2 and sum(x.net_ret > 0 for x in closed) / len(closed) >= 0.5:
                    out.append(t)
    return out


def book(trades, a, risk):
    """Risk-based sizing on closed-trade equity, no leverage. Returns dict."""
    evs = []
    for k, t in enumerate(trades):
        evs.append((t.entry_day, 1, k))
        # exits of older trades free cash before today's entries; same-day round trips close after opening
        evs.append((t.exit_day, 2 if t.exit_day == t.entry_day else 0, k))
    evs.sort(key=lambda e: (e[0], e[1], e[2]))
    eq, peak, mdd = a.capital, a.capital, 0.0
    open_notional, open_ = 0.0, {}
    taken = 0
    yearly = {}
    for d, kind, k in evs:
        t = trades[k]
        if kind == 1:
            if any(trades[j].sym == t.sym for j in open_):
                continue
            stop_frac = (t.entry - t.stop0) / t.entry
            want = risk * eq / stop_frac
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
    yrs = (_date(a.end_date) - _date(a.start_date)).days / 365.25
    cagr = ((eq / a.capital) ** (1 / yrs) - 1) * 100 if eq > 0 else -100.0
    return {"n": taken, "final": eq, "cagr": cagr, "mdd": mdd * 100, "yearly": yearly}


def _date(s):
    import datetime as _dt
    return _dt.date.fromisoformat(s)


def tstats(trades, recent):
    if not trades:
        return {"n": 0}
    r = [net_r(t) for t in trades]
    sd = statistics.stdev(r) if len(r) > 1 else 0.0
    rr = [net_r(t) for t in trades if t.entry_day >= recent]
    return {"n": len(r), "win": sum(x > 0 for x in r) / len(r) * 100, "r": statistics.mean(r),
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
    insts, skipped = [], []
    stocks = [r["symbol"].replace("&", "_") for r in csv.DictReader(a.lots_file.open(encoding="utf-8"))]
    files = [(s, "stock") for s in stocks]
    files += [(p.name[:-7], "index") for p in sorted(a.data_dir.glob("IDX_*_1d.csv"))]
    files += [(p.name[:-7], "commodity") for p in sorted(a.data_dir.glob("CMD_*_1d.csv"))]
    for sym, g in files:
        p = a.data_dir / f"{sym}_1d.csv"
        if not p.exists():
            skipped.append((sym, "no file")); continue
        s = build(sym, g, p, a)
        if s is None:
            skipped.append((sym, "< 900 bars")); continue
        insts.append(s)
    print(f"{len(insts)} instruments ({sum(s.group == 'stock' for s in insts)} stocks); skipped {len(skipped)}")

    sigfns = {"flag": flag_signals, "cup": cup_signals, "rsi_turn": turn_signals}
    sigs = {(p, s.sym): fn(s) for p, fn in sigfns.items() for s in insts}
    trends, ovs, exits = ["ath3", "near5", "near10"], ["d40", "d35", "w45"], ["R2", "R3", "trail"]
    state_cache = {}

    def state(s, tr, ov):
        key = (s.sym, tr, ov)
        if key not in state_cache:
            st = [False] * len(s.c)
            for i in range(20, len(s.c)):
                st[i] = s.trend[tr][i] and oversold(s, ov, i - 20, i)
            state_cache[key] = st
        return state_cache[key]

    rows = []
    keep_trades = {}
    for p in sigfns:
        for tr in trends:
            for ov in ovs:
                for ex in exits:
                    allt, ctrl = [], []
                    for s in insts:
                        sg = [x for x in sigs[(p, s.sym)] if s.trend[tr][x[0]] and oversold(s, ov, x[4], x[5])]
                        tt = simulate(s, sg, ex, a)
                        allt += tt
                        if tt:
                            stt = state(s, tr, ov)
                            for k in range(a.seeds):
                                ctrl += control(s, tt, stt, ex, a, random.Random(f"{s.sym}|{k}|{p}|{tr}|{ov}|{ex}"))
                    keep_trades[(p, tr, ov, ex)] = allt
                    row = {"p": p, "tr": tr, "ov": ov, "ex": ex}
                    for g in ("all", "stock", "index", "commodity"):
                        sub = allt if g == "all" else [t for t in allt if t.group == g]
                        row[g] = tstats(sub, a.recent_date)
                    row["ctrl"] = tstats(ctrl, a.recent_date)
                    for rep in ("none", "last", "rate"):
                        kept = repeat_keep(allt, rep)
                        row["rep_" + rep] = tstats(kept, a.recent_date)
                        for risk in a.risks:
                            row[f"book_{rep}_{risk}"] = book(sorted(kept, key=lambda t: t.entry_day), a, risk)
                    rows.append(row)
                    b = row["book_none_0.01"]
                    print(f"{p:8} {tr:6} {ov} {ex:5}: n {row['all'].get('n', 0):5} R {fmt(row['all'].get('r'))} "
                          f"ctrl {fmt(row['ctrl'].get('r'))} recent {fmt(row['all'].get('rr'))} | 1% book CAGR {b['cagr']:.2f}% "
                          f"DD {b['mdd']:.1f}%")

    # NIFTY buy & hold benchmark
    nifty = next((s for s in insts if s.sym == "IDX_NIFTY"), None)
    bench = ""
    if nifty:
        i0 = next(i for i, d in enumerate(nifty.day) if d >= a.start_date)
        yrs = (_date(nifty.day[-1]) - _date(nifty.day[i0])).days / 365.25
        cg = ((nifty.c[-1] / nifty.o[i0]) ** (1 / yrs) - 1) * 100
        pk, mdd = 0.0, 0.0
        for x in nifty.c[i0:]:
            pk = max(pk, x); mdd = max(mdd, (pk - x) / pk)
        bench = f"NIFTY 50 buy & hold {nifty.day[i0]} → {nifty.day[-1]}: CAGR {cg:.2f}%, max DD {mdd * 100:.1f}% (price index, no dividends)."

    tag = "trend_pattern_strategy"
    with (a.results_dir / f"{tag}_grid.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        hdr = ["pattern", "trend", "oversold", "exit"]
        for g in ("all", "stock", "index", "commodity", "ctrl", "rep_last", "rep_rate"):
            hdr += [f"{g}_n", f"{g}_win", f"{g}_netR", f"{g}_t", f"{g}_recent_n", f"{g}_recent_netR"]
        hdr += ["median_stop_pct", "median_bars"]
        for rep in ("none", "last", "rate"):
            for risk in a.risks:
                hdr += [f"book_{rep}_{risk:g}_trades", f"book_{rep}_{risk:g}_cagr", f"book_{rep}_{risk:g}_mdd_pct"]
        w.writerow(hdr)
        for r in rows:
            line = [r["p"], r["tr"], r["ov"], r["ex"]]
            for g in ("all", "stock", "index", "commodity", "ctrl", "rep_last", "rep_rate"):
                x = r[g]
                line += [x.get("n", 0), fmt(x.get("win"), 1), fmt(x.get("r"), 3), fmt(x.get("t")), x.get("rn", 0), fmt(x.get("rr"), 3)]
            line += [fmt(r["all"].get("stop")), r["all"].get("bars", "")]
            for rep in ("none", "last", "rate"):
                for risk in a.risks:
                    b = r[f"book_{rep}_{risk}"]
                    line += [b["n"], f"{b['cagr']:.2f}", f"{b['mdd']:.1f}"]
            w.writerow(line)

    with (a.results_dir / f"{tag}_trades.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pattern", "trend", "oversold", "exit", "symbol", "group", "entry_day", "entry", "stop", "stop_pct",
                    "exit_day", "exit_px", "exit_reason", "bars", "net_ret_pct", "net_R", "status"])
        for (p, tr, ov, ex), tt in keep_trades.items():
            if tr != "near10" or ov != "d40":
                continue
            for t in sorted(tt, key=lambda t: t.entry_day):
                w.writerow([p, tr, ov, ex, t.sym, t.group, t.entry_day, f"{t.entry:.4f}", f"{t.stop0:.4f}",
                            f"{(t.entry - t.stop0) / t.entry * 100:.2f}", t.exit_day, f"{t.exit_px:.4f}", t.reason,
                            t.bars, f"{t.net_ret * 100:.3f}", f"{net_r(t):.3f}", "TRADED"])

    L = ["# Trend Pattern Trading Strategy — backtest of the 27 Nov 2026 draft", ""]
    L.append(f"- Instruments: {sum(s.group == 'stock' for s in insts)} F&O stocks, "
             f"{sum(s.group == 'index' for s in insts)} indices, {sum(s.group == 'commodity' for s in insts)} commodities "
             f"(yfinance daily, `equity/data_max/`). Skipped {len(skipped)}: "
             + ", ".join(f"{s} ({r})" for s, r in skipped) + ".")
    L.append(f"- Entries {a.start_date} to {a.end_date}; 'recent' = from {a.recent_date}. Stocks are today's F&O list (survivorship bias).")
    L.append(f"- Stop = pivot low − {a.atr_mult:g} × ATR(14). Exits R2/R3 (time exit {a.max_hold} sessions) or ATR trail "
             f"(latest pivot low − ATR, cap {a.trail_max_hold}).")
    L.append(f"- Book: Rs {a.capital:,.0f} start, risk {', '.join(f'{x * 100:g}%' for x in a.risks)} of closed-trade equity per "
             "trade, notional = risk / stop distance, capped by free cash (no leverage), one position per instrument.")
    L.append("- Costs: stocks cash delivery + 5 bps slippage per side (~37 bps round trip); indices/commodities 10 bps round trip.")
    L.append(f"- Net R = net return / stop distance (1R = the risk taken). {bench}")
    L.append("")
    L.append("| Pattern | Trend | Oversold | Exit | Trades | Win % | Net R/trade | t | Control R | Recent n / R | Stocks R | Indices n / R | Commod n / R | Stop % | Days | 'last' n / R | 'rate' n / R | Book 1% CAGR / DD | Book 2% CAGR / DD |")
    L.append("|---|---|---|---|---:|---:|---:|---:|---:|---|---:|---|---|---:|---:|---|---|---|---|")
    for r in rows:
        x = r["all"]
        if not x.get("n"):
            L.append(f"| {r['p']} | {r['tr']} | {r['ov']} | {r['ex']} | 0 |" + " |" * 15); continue
        b1, b2 = r["book_none_0.01"], r["book_none_0.02"]
        L.append(f"| {r['p']} | {r['tr']} | {r['ov']} | {r['ex']} | {x['n']} | {fmt(x['win'], 1)} | {fmt(x['r'])} | {fmt(x['t'])} | "
                 f"{fmt(r['ctrl'].get('r'))} | {x['rn']} / {fmt(x['rr'])} | {fmt(r['stock'].get('r'))} | "
                 f"{r['index'].get('n', 0)} / {fmt(r['index'].get('r'))} | {r['commodity'].get('n', 0)} / {fmt(r['commodity'].get('r'))} | "
                 f"{fmt(x['stop'])} | {x['bars']} | {r['rep_last'].get('n', 0)} / {fmt(r['rep_last'].get('r'))} | "
                 f"{r['rep_rate'].get('n', 0)} / {fmt(r['rep_rate'].get('r'))} | {b1['cagr']:.1f}% / {b1['mdd']:.1f}% | "
                 f"{b2['cagr']:.1f}% / {b2['mdd']:.1f}% |")
    years = [str(y) for y in range(int(a.start_date[:4]), int(a.end_date[:4]) + 1)]
    L += ["", "## 1%-risk book P/L by year (Rs), trend near10 / oversold d40", "",
          "| Pattern | Exit | " + " | ".join(years) + " |", "|---|---|" + "---:|" * len(years)]
    for r in rows:
        if r["tr"] == "near10" and r["ov"] == "d40":
            y = r["book_none_0.01"]["yearly"]
            L.append(f"| {r['p']} | {r['ex']} | " + " | ".join(f"{y.get(k, 0) / 1000:,.0f}k" for k in years) + " |")
    (a.results_dir / f"{tag}_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(bench)
    print("wrote", a.results_dir / f"{tag}_summary.md")


if __name__ == "__main__":
    main()
