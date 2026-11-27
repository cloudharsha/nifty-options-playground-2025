#!/usr/bin/env python3
"""Uptrend + dip + pattern: monthly all-time high, daily RSI correction, daily pattern breakout.

Universe: today's NSE F&O stocks, full daily history from yfinance
(equity/data_max/<SYM>_1d.csv; split-adjusted, not dividend-adjusted).

Filter (all evaluated from data known before the signal bar's next open):
  monthly  : one of the last N COMPLETED monthly closes is the all-time-high monthly
             close (N = --ath-months), and the stock has >= 36 months of history.
  dip      : daily RSI(14) reached <= thr during the correction that precedes the
             pattern (thr = 35 or 40).
Patterns on the daily chart (each places a buy-stop for the next session):
  flag     : pole >= P% within 7 bars into the pole top, flag 3-12 bars below the top
             retracing <= 50% of the pole; trigger = flag high; stop = flag low;
             MM = pole height above the trigger. Dip = RSI low in the 20 bars before the pole top.
  cup      : left rim L (high), cup 15-130 bars, depth 10-40%, bottom in the middle
             60% of the cup, right rim within 5% of L; handle 3-15 bars after the
             right rim, never above it, depth <= 15% and <= half the cup depth;
             trigger = handle high; stop = handle low; MM = cup depth above the
             trigger. Dip = RSI low inside the cup.
  rsi_turn : no pattern. RSI was <= thr in the last 10 bars and today closes above
             yesterday's high; trigger = today's high; stop = 10-bar low.
             Shows what the dip alone is worth.
Exits: stop (resting), target = R x risk (1-4) or MM, time exit after 60 sessions
at the next open. Gaps fill at the open. A bar that fills the entry and touches
the stop is a stop (pessimistic; --entry-bar optimistic for the bound).
'repeat': keep a signal only if the same stock's previous trade in the same
config (closed before this entry) was a winner; trades are tracked on paper either way.
Control: each filtered pattern trade replayed at a random bar of the same stock
where the same monthly+dip state holds, same stop %, same exits.
Book: Rs 1L notional per trade (fractional shares), max 10 open, cash delivery costs.
"""
from __future__ import annotations

import argparse
import bisect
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
    ap.add_argument("--lots-file", type=Path, default=ROOT / "equity" / "fo_lot_sizes.csv", help="universe list")
    ap.add_argument("--results-dir", type=Path, default=ROOT / "backtesting" / "results" / "equity-chart-patterns")
    ap.add_argument("--start-date", default="2012-01-01")
    ap.add_argument("--end-date", default="2026-11-26")
    ap.add_argument("--recent-date", default="2024-11-27", help="start of the 'last 2 years' column")
    ap.add_argument("--ath-months", type=int, nargs="+", default=[3, 6])
    ap.add_argument("--rsi-thr", type=float, nargs="+", default=[35.0, 40.0])
    ap.add_argument("--flag-poles", type=float, nargs="+", default=[5.0, 10.0])
    ap.add_argument("--targets", nargs="+", default=["R1", "R2", "R3", "R4", "MM"])
    ap.add_argument("--max-hold", type=int, default=60)
    ap.add_argument("--break-pct", type=float, default=0.25)
    ap.add_argument("--entry-bar", choices=["pessimistic", "optimistic"], default="pessimistic")
    ap.add_argument("--notional", type=float, default=100000.0)
    ap.add_argument("--max-positions", type=int, default=10)
    ap.add_argument("--slippage", type=float, default=0.0005, help="fraction per fill side")
    ap.add_argument("--brokerage", type=float, default=20.0)
    ap.add_argument("--seeds", type=int, default=5)
    return ap.parse_args()


# ------------------------------------------------------------------ costs (cash delivery)
def trade_cost(buy_val, sell_val, brok):
    exch = 0.0000297 * (buy_val + sell_val)
    sebi = 0.000001 * (buy_val + sell_val)
    stt = 0.001 * (buy_val + sell_val)
    stamp = 0.00015 * buy_val
    dp = 15.34
    return 2 * brok + exch + sebi + stt + stamp + 0.18 * (2 * brok + exch + sebi + dp) + dp


# ------------------------------------------------------------------ data
@dataclass
class S:
    sym: str
    day: list
    o: list
    h: list
    l: list
    c: list
    seg: list       # segment id per bar
    rsi: list
    month_ok: dict  # ath_months -> list[bool] per bar


def load(path, end):
    day, o, h, l, c = [], [], [], [], []
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d = r["timestamp"][:10]
            if d > end:
                continue
            try:
                vals = [float(r[k]) for k in ("open", "high", "low", "close")]
            except ValueError:
                continue
            if min(vals) <= 0:
                continue
            day.append(d); o.append(vals[0]); h.append(max(vals)); l.append(min(vals)); c.append(vals[3])
    return day, o, h, l, c


def rsi_series(c, seg, n=14):
    out = [None] * len(c)
    ag = al = None
    gains = []
    for i in range(len(c)):
        if i == 0 or seg[i] != seg[i - 1]:
            ag = al = None; gains = []
            continue
        ch = c[i] - c[i - 1]
        g, ls = max(ch, 0.0), max(-ch, 0.0)
        if ag is None:
            gains.append((g, ls))
            if len(gains) == n:
                ag = sum(x[0] for x in gains) / n; al = sum(x[1] for x in gains) / n
            else:
                continue
        else:
            ag = (ag * (n - 1) + g) / n; al = (al * (n - 1) + ls) / n
        out[i] = 100.0 if al == 0 else 100 - 100 / (1 + ag / al)
    return out


def monthly_ok(day, c, n_months):
    """Per bar: one of the last n COMPLETED monthly closes is the all-time-high monthly close."""
    months, mclose = [], []
    for d, x in zip(day, c):
        m = d[:7]
        if months and months[-1] == m:
            mclose[-1] = x
        else:
            months.append(m); mclose.append(x)
    ok_by_month = {}
    run_max = []
    mx = -1.0
    for x in mclose:
        mx = max(mx, x); run_max.append(mx)
    for k, m in enumerate(months):
        # completed months before m are indices < k
        if k < 36:
            ok_by_month[m] = False
            continue
        recent = max(mclose[k - n_months:k])
        ok_by_month[m] = recent >= run_max[k - 1] - 1e-9
    return [ok_by_month[d[:7]] for d in day]


def build(sym, path, a):
    day, o, h, l, c = load(path, a.end_date)
    if len(c) < 900:
        return None
    seg, sid = [0] * len(c), 0
    for i in range(1, len(c)):
        if abs(o[i] / c[i - 1] - 1) > a.break_pct:
            sid += 1
        seg[i] = sid
    return S(sym, day, o, h, l, c, seg, rsi_series(c, seg), {n: monthly_ok(day, c, n) for n in a.ath_months})


# ------------------------------------------------------------------ pattern signals
# signal: (i, trigger, stop, mm_height, pid, dip_rsi)   order active for bar i+1

def min_rsi(s, lo, hi):
    vals = [x for x in s.rsi[max(lo, 0):hi + 1] if x is not None]
    return min(vals) if vals else 999.0


def flag_signals(s, pole_pct):
    out = []
    n = len(s.c)
    for i in range(20, n - 1):
        lo = i - 12
        p = max(range(lo, i + 1), key=lambda k: (s.h[k], k))
        k = i - p
        if k < 3 or p - 7 < 0 or s.seg[p - 27 if p >= 27 else 0] != s.seg[i]:
            continue
        top = s.h[p]
        base = min(s.l[p - 7:p + 1])
        height = top - base
        if height / base < pole_pct:
            continue
        flo, fhi = min(s.l[p + 1:i + 1]), max(s.h[p + 1:i + 1])
        if (top - flo) / height > 0.5:
            continue
        out.append((i, fhi, flo, height, ("flag", p), min_rsi(s, p - 27, p)))
    return out


def cup_signals(s):
    out = []
    n = len(s.c)
    for i in range(150, n - 1):
        r = max(range(i - 15, i + 1), key=lambda k: (s.h[k], k))
        hl = i - r
        if hl < 3 or hl > 15:
            continue
        rim = s.h[r]
        a0, a1 = r - 130, r - 15
        if a0 < 0 or s.seg[a0] != s.seg[i]:
            continue
        lw = s.h[a0:a1 + 1]
        L = a0 + max(range(len(lw)), key=lambda k: (lw[k], k))
        left = s.h[L]
        if max(s.h[L + 1:r]) > max(left, rim):
            continue
        if abs(rim / left - 1) > 0.05:
            continue
        bseg = s.l[L:r + 1]
        bi = min(range(len(bseg)), key=lambda k: bseg[k])
        bottom = bseg[bi]
        depth = (left - bottom) / left
        if depth < 0.10 or depth > 0.40:
            continue
        frac = bi / (r - L)
        if frac < 0.2 or frac > 0.8:
            continue
        hlo, hhi = min(s.l[r + 1:i + 1]), max(s.h[r + 1:i + 1])
        hdepth = (rim - hlo) / rim
        if hdepth > 0.15 or (rim - hlo) > 0.5 * (left - bottom):
            continue
        out.append((i, hhi, hlo, left - bottom, ("cup", L, r), min_rsi(s, L, r)))
    return out


def rsi_turn_signals(s):
    out = []
    for i in range(15, len(s.c) - 1):
        if s.seg[i - 10] != s.seg[i] or s.c[i] <= s.h[i - 1]:
            continue
        m = min_rsi(s, i - 10, i)
        out.append((i, s.h[i], min(s.l[i - 9:i + 1]), None, ("turn", i), m))
    return out


# ------------------------------------------------------------------ trading
@dataclass
class T:
    sym: str
    pat: str
    signal_day: str
    entry_i: int
    entry_day: str
    entry: float
    stop: float
    target: float | None
    exit_day: str = ""
    exit_px: float = 0.0
    reason: str = ""
    bars: int = 0


def simulate(s, sigs, tgt, a, start):
    """sigs sorted by i; one position at a time; one trade per pid."""
    trades, used = [], set()
    by_i = {}
    for sg in sigs:
        by_i.setdefault(sg[0], sg)        # first signal for a bar wins
    i = 0
    n = len(s.c)
    pos = None
    pessimistic = a.entry_bar == "pessimistic"
    while i < n:
        if pos is None:
            sg = by_i.get(i - 1)
            if sg is not None and sg[4] not in used and s.day[i] >= start and s.seg[i] == s.seg[i - 1]:
                _, trig, stp, mm, pid, _ = sg
                if s.h[i] >= trig:
                    fill = max(s.o[i], trig)
                    risk = fill - stp
                    if risk > 0:
                        if tgt == "MM":
                            target = trig + mm if mm else None
                            if target is not None and target <= fill:
                                target = None
                        else:
                            target = fill + float(tgt[1:]) * risk
                        if tgt != "MM" or target is not None:
                            used.add(pid)
                            pos = T(s.sym, pid[0], s.day[i - 1], i, s.day[i], fill, stp, target)
        if pos is not None:
            o, h, l = s.o[i], s.h[i], s.l[i]
            ex = None
            first = i == pos.entry_i
            if s.seg[i] != s.seg[pos.entry_i]:
                ex = (s.c[i - 1], "corp_action")
            elif not first and o <= pos.stop:
                ex = (o, "stop_gap")
            elif l <= pos.stop and (not first or pessimistic):
                ex = (pos.stop, "stop")
            elif pos.target is not None and not first and o >= pos.target:
                ex = (o, "target_gap")
            elif pos.target is not None and not first and h >= pos.target:
                ex = (pos.target, "target")
            elif i - pos.entry_i >= a.max_hold:
                ex = (o, "time")
            elif i == n - 1:
                ex = (s.c[i], "data_end")
            if ex is not None:
                pos.exit_day = s.day[i] if ex[1] != "corp_action" else s.day[i - 1]
                pos.exit_px, pos.reason, pos.bars = ex[0], ex[1], i - pos.entry_i + 1
                trades.append(pos)
                pos = None
        i += 1
    return trades


def net_bps(t, a):
    q = a.notional / t.entry
    buy = t.entry * (1 + a.slippage) * q
    sell = t.exit_px * (1 - a.slippage) * q
    return (sell - buy - trade_cost(buy, sell, a.brokerage)) / a.notional * 1e4


def gross_r(t):
    return (t.exit_px - t.entry) / (t.entry - t.stop)


def repeat_filter_causal(trades):
    """Keep t if the most recent trade of the same stock that closed before t's entry was a winner."""
    by_sym = {}
    for t in trades:
        by_sym.setdefault(t.sym, []).append(t)
    out = []
    for sym, ts in by_sym.items():
        ts.sort(key=lambda t: t.entry_day)
        for k, t in enumerate(ts):
            closed = [x for x in ts[:k] if x.exit_day < t.entry_day]
            if closed and max(closed, key=lambda x: x.exit_day)._bps > 0:
                out.append(t)
    return out


def control(s, trades, state, a, rng, tgt):
    """Random entries at bars where `state` holds; same stop %, same target rule."""
    idx = [i for i in range(1, len(s.c) - 1) if state[i - 1] and s.seg[i] == s.seg[i - 1]]
    out = []
    if not idx:
        return out
    for t in trades:
        i0 = rng.choice(idx)
        fill = s.o[i0]
        rp = (t.entry - t.stop) / t.entry
        stp = fill * (1 - rp)
        if tgt == "MM":
            target = fill * (t.target / t.entry) if t.target else None
        else:
            target = fill + float(tgt[1:]) * (fill - stp)
        c = T(s.sym, "ctrl", s.day[i0 - 1], i0, s.day[i0], fill, stp, target)
        for i in range(i0, len(s.c)):
            o, h, l = s.o[i], s.h[i], s.l[i]
            first = i == i0
            ex = None
            if s.seg[i] != s.seg[i0]:
                ex = (s.c[i - 1], "corp_action")
            elif not first and o <= stp:
                ex = (o, "stop_gap")
            elif l <= stp and (not first or a.entry_bar == "pessimistic"):
                ex = (stp, "stop")
            elif target is not None and not first and o >= target:
                ex = (o, "target_gap")
            elif target is not None and not first and h >= target:
                ex = (target, "target")
            elif i - i0 >= a.max_hold:
                ex = (o, "time")
            elif i == len(s.c) - 1:
                ex = (s.c[i], "data_end")
            if ex:
                c.exit_day, c.exit_px, c.reason, c.bars = s.day[i], ex[0], ex[1], i - i0 + 1
                break
        out.append(c)
    return out


def book(trades, a):
    order = sorted(trades, key=lambda t: (t.entry_day, t.sym))
    open_, taken = [], []
    for t in order:
        open_ = [x for x in open_ if x.exit_day > t.entry_day]
        if len(open_) >= a.max_positions or any(x.sym == t.sym for x in open_):
            continue
        open_.append(t); taken.append(t)
    ev = sorted(taken, key=lambda t: t.exit_day)
    eq = pk = dd = 0.0
    yearly = {}
    for t in ev:
        p = t._bps / 1e4 * a.notional
        eq += p; pk = max(pk, eq); dd = max(dd, pk - eq)
        yearly[t.exit_day[:4]] = yearly.get(t.exit_day[:4], 0.0) + p
    return {"n": len(taken), "net": eq, "dd": dd, "yearly": yearly}


def st(trades, recent):
    if not trades:
        return {"n": 0}
    b = [t._bps for t in trades]
    sd = statistics.stdev(b) if len(b) > 1 else 0.0
    rb = [t._bps for t in trades if t.entry_day >= recent]
    return {"n": len(b), "win": sum(x > 0 for x in b) / len(b) * 100, "bps": statistics.mean(b),
            "t": statistics.mean(b) / (sd / math.sqrt(len(b))) if sd else 0.0,
            "r": statistics.mean(gross_r(t) for t in trades),
            "tgt": sum(t.reason.startswith("target") for t in trades) / len(b) * 100,
            "risk": statistics.median((t.entry - t.stop) / t.entry * 100 for t in trades),
            "bars": statistics.median(t.bars for t in trades),
            "rn": len(rb), "rbps": statistics.mean(rb) if rb else float("nan"),
            "years_pos": None}


def fmt(x, nd=1):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "-"
    return f"{x:,.{nd}f}"


def rs(x):
    return ("−Rs " if x < 0 else "Rs ") + f"{abs(x):,.0f}"


def main():
    a = parse_args()
    a.results_dir.mkdir(parents=True, exist_ok=True)
    syms = [r["symbol"].replace("&", "_") for r in csv.DictReader(a.lots_file.open(encoding="utf-8"))]
    stocks, skipped = [], []
    for sym in syms:
        p = a.data_dir / f"{sym}_1d.csv"
        if not p.exists():
            skipped.append((sym, "no file")); continue
        s = build(sym, p, a)
        if s is None:
            skipped.append((sym, "< 900 daily bars")); continue
        stocks.append(s)
    print(f"{len(stocks)} stocks; skipped {skipped}")

    pats = {f"flag{p:g}": (lambda s, p=p: flag_signals(s, p / 100)) for p in a.flag_poles}
    pats["cup"] = cup_signals
    pats["rsi_turn"] = rsi_turn_signals
    sigs = {}
    for name, fn in pats.items():
        for s in stocks:
            sigs[(name, s.sym)] = fn(s)
        print(f"signals {name}: {sum(len(sigs[(name, s.sym)]) for s in stocks)} bars")

    # filter configs: (label, ath_months or None, rsi_thr or None)
    filts = [("all stocks, no filter", None, None)]
    for n in a.ath_months:
        filts.append((f"ATH {n}m, no dip", n, None))
        for thr in a.rsi_thr:
            filts.append((f"ATH {n}m + RSI<={thr:g}", n, thr))
    # rsi_turn needs a dip by definition
    rows, keep = [], {}
    for pname in pats:
        for flabel, nm, thr in filts:
            if pname == "rsi_turn" and thr is None:
                continue
            for tg in a.targets:
                if pname == "rsi_turn" and tg == "MM":
                    continue
                allt, ctrl_seeds = [], [[] for _ in range(a.seeds)]
                for s in stocks:
                    sg = sigs[(pname, s.sym)]
                    if nm is not None:
                        sg = [x for x in sg if s.month_ok[nm][x[0]]]
                    if thr is not None:
                        sg = [x for x in sg if x[5] <= thr]
                    tr = simulate(s, sg, tg, a, a.start_date)
                    for t in tr:
                        t._bps = net_bps(t, a)
                    allt += tr
                    if nm is not None and thr is not None and tr:
                        state = [s.month_ok[nm][i] and min_rsi(s, i - 20, i) <= thr for i in range(len(s.c))] \
                            if (s.sym, nm, thr) not in keep else keep[(s.sym, nm, thr)]
                        keep[(s.sym, nm, thr)] = state
                        for k in range(a.seeds):
                            rng = random.Random(f"{s.sym}|{k}|{pname}|{tg}")
                            cs = control(s, tr, state, a, rng, tg)
                            for c in cs:
                                c._bps = net_bps(c, a)
                            ctrl_seeds[k] += cs
                rep = repeat_filter_causal(allt)
                S0, SR = st(allt, a.recent_date), st(rep, a.recent_date)
                bk, bkr = book(allt, a), book(rep, a)
                cb = statistics.mean(statistics.mean(c._bps for c in cs) for cs in ctrl_seeds if cs) \
                    if any(ctrl_seeds) else float("nan")
                rows.append((pname, flabel, tg, S0, SR, bk, bkr, cb, allt))
                print(f"{pname:9} {flabel:24} {tg}: {S0.get('n', 0)} tr {fmt(S0.get('bps'))} bps | repeat {SR.get('n', 0)} "
                      f"{fmt(SR.get('bps'))} | ctrl {fmt(cb)} | book {rs(bk['net'])} dd {rs(bk['dd'])}")

    tag = "uptrend_dip_patterns" + ("" if a.entry_bar == "pessimistic" else "_optimistic")
    with (a.results_dir / f"{tag}_grid.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pattern", "filter", "target", "trades", "win_pct", "avg_net_bps", "t", "avg_gross_r", "target_hit_pct",
                    "median_risk_pct", "median_bars", "recent_trades", "recent_bps", "control_bps",
                    "repeat_trades", "repeat_bps", "repeat_t", "book_trades", "book_net", "book_dd",
                    "repeat_book_net", "repeat_book_dd"])
        for p, fl, tg, S0, SR, bk, bkr, cb, _ in rows:
            if not S0["n"]:
                w.writerow([p, fl, tg, 0]); continue
            w.writerow([p, fl, tg, S0["n"], f"{S0['win']:.1f}", f"{S0['bps']:.2f}", f"{S0['t']:.2f}", f"{S0['r']:.3f}",
                        f"{S0['tgt']:.1f}", f"{S0['risk']:.2f}", S0["bars"], S0["rn"], f"{S0['rbps']:.2f}", f"{cb:.2f}",
                        SR.get("n", 0), f"{SR['bps']:.2f}" if SR.get("n") else "", f"{SR['t']:.2f}" if SR.get("n") else "",
                        bk["n"], f"{bk['net']:.0f}", f"{bk['dd']:.0f}", f"{bkr['net']:.0f}", f"{bkr['dd']:.0f}"])

    # trades for the main filtered configs
    with (a.results_dir / f"{tag}_trades.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pattern", "filter", "target_rule", "symbol", "signal_day", "entry_day", "entry", "stop", "target",
                    "exit_day", "exit_px", "exit_reason", "bars", "risk_pct", "r_multiple", "net_bps", "net_rs", "status"])
        for p, fl, tg, S0, SR, bk, bkr, cb, allt in rows:
            if fl != f"ATH {a.ath_months[0]}m + RSI<={a.rsi_thr[-1]:g}":
                continue
            for t in sorted(allt, key=lambda t: t.entry_day):
                w.writerow([p, fl, tg, t.sym, t.signal_day, t.entry_day, f"{t.entry:.2f}", f"{t.stop:.2f}",
                            "" if t.target is None else f"{t.target:.2f}", t.exit_day, f"{t.exit_px:.2f}", t.reason,
                            t.bars, f"{(t.entry - t.stop) / t.entry * 100:.2f}", f"{gross_r(t):.2f}",
                            f"{t._bps:.2f}", f"{t._bps / 1e4 * a.notional:.2f}", "TRADED"])

    years = [str(y) for y in range(int(a.start_date[:4]), int(a.end_date[:4]) + 1)]
    L = ["# Uptrend + dip + pattern — NSE F&O stocks, daily, " f"{a.start_date[:4]}–{a.end_date[:4]}", ""]
    L.append(f"- Universe: {len(stocks)} of today's F&O stocks with full yfinance daily history (`equity/data_max/`); "
             f"skipped {len(skipped)}: " + (", ".join(f"{s} ({r})" for s, r in skipped) or "none") + ". "
             "Today's list applied to the past: survivorship bias, which the same-state control partly absorbs.")
    L.append(f"- Trades entered {a.start_date} to {a.end_date}; 'recent' = entries from {a.recent_date}.")
    L.append(f"- Monthly filter: an all-time-high monthly close within the last N completed months (N = {a.ath_months}). "
             f"Dip: daily RSI(14) <= {a.rsi_thr} during the correction before the pattern.")
    L.append(f"- Entry: buy-stop at the trigger next session (gap = open). Exits: stop, target, or {a.max_hold}-session time exit. "
             f"Entry-bar rule: {a.entry_bar}.")
    L.append(f"- Cash delivery: Rs {a.notional:,.0f} per trade, Rs {a.brokerage:.0f}/order, STT 0.1% both sides, stamp 0.015% buy, "
             f"exchange, SEBI, DP Rs 15.34, GST; slippage {a.slippage * 1e4:.0f} bps per side (~37 bps round trip in all).")
    L.append(f"- Book: max {a.max_positions} open (Rs {a.notional * a.max_positions:,.0f} deployed at most), one per stock, "
             "first come first served. 'Repeat' = only signals whose previous trade on the same stock (same config) was a winner.")
    L.append(f"- Control: same-stock random entries where the same ATH + RSI state holds, same stop %, same exits ({a.seeds} seeds).")
    L.append("")
    L.append("| Pattern | Filter | Target | Trades | Win % | Net bps | t | Gross R | Target hit % | Risk % | Days | Recent n / bps | Control bps | Repeat n / bps | Book net | Book DD | Repeat book net / DD |")
    L.append("|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---|---:|---:|---|")
    for p, fl, tg, S0, SR, bk, bkr, cb, _ in rows:
        tgl = f"1:{tg[1:]}" if tg != "MM" else "MM"
        if not S0["n"]:
            L.append(f"| {p} | {fl} | {tgl} | 0 |" + " |" * 13); continue
        L.append(f"| {p} | {fl} | {tgl} | {S0['n']} | {fmt(S0['win'])} | {fmt(S0['bps'])} | {fmt(S0['t'], 2)} | "
                 f"{fmt(S0['r'], 2)} | {fmt(S0['tgt'])} | {fmt(S0['risk'], 2)} | {S0['bars']} | {S0['rn']} / {fmt(S0['rbps'])} | "
                 f"{fmt(cb)} | {SR.get('n', 0)} / {fmt(SR.get('bps'))} | {rs(bk['net'])} | {rs(bk['dd'])} | "
                 f"{rs(bkr['net'])} / {rs(bkr['dd'])} |")
    L.append("")
    L.append(f"## Book P/L by exit year (Rs {a.notional:,.0f} per trade, max {a.max_positions} open)")
    L.append("")
    sel = [r for r in rows if r[1] in ("all stocks, no filter", f"ATH {a.ath_months[0]}m + RSI<={a.rsi_thr[-1]:g}") and r[2] in ("R2", "R3")]
    L.append("| Pattern | Filter | Target | " + " | ".join(years) + " |")
    L.append("|---|---|---|" + "---:|" * len(years))
    for p, fl, tg, S0, SR, bk, bkr, cb, _ in sel:
        L.append(f"| {p} | {fl} | 1:{tg[1:]} | " + " | ".join(rs(bk['yearly'].get(y, 0.0)) for y in years) + " |")
    (a.results_dir / f"{tag}_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote", a.results_dir / f"{tag}_summary.md")


if __name__ == "__main__":
    main()
