#!/usr/bin/env python3
"""Flag-and-pole (bull and bear flag) breakout scan on NSE F&O stocks.

Universe: equity/data/<SYM>_<tf>.csv (yfinance, see equity/README.md); 1h covers
~1 year, 15m the last ~60 sessions. Traded as 1 futures lot at the CURRENT lot
size (equity/fo_lot_sizes.csv), priced off cash bars, full futures costs.

Pattern (bull; bear is the mirror), evaluated at each bar close i:
  pole top p  = the highest high of bars [i-max_flag, i]; the flag is bars p+1..i
                and must be min_flag..max_flag bars long.
  pole base   = lowest low of the pole_bars bars ending at p; pole height =
                top - base; rise = height / base must be >= pole_pct.
  flag        = never trades above the pole top (true by construction), its
                deepest low retraces <= max_retr of the pole height.
  order       = buy-stop at the flag's highest high for the NEXT bar; re-placed
                each close while the flag is valid; one trade per pole.
  stop        = flag low.  Target = entry + R x risk (R = 1,2,3,4), or the
                measured move (pole height added to the breakout level).
  time exit   = next bar's open after max_hold bars.

Fill rules: a bar opening beyond the trigger fills at its open, otherwise at the
trigger. A bar that fills the entry AND touches the stop is a stop (the bar's
path is unknown, so the pessimistic order is assumed). A target cannot fill on
the entry bar. Stop beats target when one bar touches both. Gaps through stop or
target fill at the open.

Control: for every pattern trade, random entries on the same stock and side at
a random bar's open, same stop distance in %, same exit rules, averaged over
seeds. If the pattern adds nothing, its numbers match the control.

Causality: a bar stamped T is known at T+interval; every order placed at bar i's
close acts from bar i+1. The partial last session is dropped (--end-date).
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

BROKERAGE = 20.0
EXCHANGE = 0.0000173
SEBI = 0.000001
STAMP_BUY = 0.00002
STT_FUT_ERAS = [("2026-03-31", 0.0002), ("9999-12-31", 0.0005)]

TF_DEFAULTS = {
    "1h": dict(max_hold=35, min_bars=500, label="1-hour, ~1 year"),     # ~5 sessions
    "15m": dict(max_hold=50, min_bars=1000, label="15-minute, ~60 sessions"),  # ~2 sessions
}


def order_cost(price, qty, is_sell, day):
    t = price * qty
    ex, se = EXCHANGE * t, SEBI * t
    stt = next(r for cut, r in STT_FUT_ERAS if day <= cut) * t if is_sell else 0.0
    stamp = 0.0 if is_sell else STAMP_BUY * t
    return BROKERAGE + ex + se + stt + stamp + 0.18 * (BROKERAGE + ex + se)


@dataclass
class Bars:
    ts: list
    day: list
    o: list
    h: list
    l: list
    c: list
    v: list


def load_bars(path, end_date):
    b = Bars([], [], [], [], [], [], [])
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d = r["timestamp"][:10]
            if d > end_date:
                continue
            o, h, l, c = (float(r[k]) for k in ("open", "high", "low", "close"))
            if min(o, h, l, c) <= 0:
                continue
            b.ts.append(r["timestamp"]); b.day.append(d)
            b.o.append(o); b.h.append(h); b.l.append(l); b.c.append(c); b.v.append(float(r["volume"] or 0))
    return b


def segments(b, pct):
    cuts = [0] + [i for i in range(1, len(b.c)) if abs(b.o[i] / b.c[i - 1] - 1) > pct] + [len(b.c)]
    return [(cuts[k], cuts[k + 1]) for k in range(len(cuts) - 1) if cuts[k + 1] > cuts[k]]


@dataclass
class Trade:
    sym: str
    side: int
    signal_ts: str
    entry_ts: str
    entry_px: float
    stop: float
    target: float | None
    pole_pct: float
    retr: float
    flag_bars: int
    exit_ts: str = ""
    exit_px: float = 0.0
    reason: str = ""
    bars: int = 0
    lot: int = 0


ENTRY_BAR_STOP = True   # False = optimistic bound: the entry bar cannot stop the trade


def manage(b, i, entry_i, side, stop, target, max_hold):
    """Exit check on bar i for an open trade. Returns (px, reason) or None."""
    o, h, l = b.o[i], b.h[i], b.l[i]
    entry_bar = i == entry_i
    if entry_bar and not ENTRY_BAR_STOP:
        return None
    if side == 1:
        if not entry_bar and o <= stop: return o, "stop_gap"
        if l <= stop: return stop, "stop"
        if target is not None and not entry_bar:
            if o >= target: return o, "target_gap"
            if h >= target: return target, "target"
    else:
        if not entry_bar and o >= stop: return o, "stop_gap"
        if h >= stop: return stop, "stop"
        if target is not None and not entry_bar:
            if o <= target: return o, "target_gap"
            if l <= target: return target, "target"
    return None


def scan(sym, lot, b, segs, a, pole_pct, max_retr, tgt):
    """Pattern trades for one stock and one config. tgt = 'R1'.. or 'MM'."""
    out = []
    for s, e in segs:
        pos = None
        order = None     # (side, trigger, stop, mm_target, pole_id, signal_ts, pole_rise, retr, flag_bars)
        used = set()
        for i in range(s, e):
            # 1) entry order from the previous close
            if pos is None and order is not None:
                side, trig, stp, mm, pid, sig, pr, rt, fb = order
                order = None
                o, h, l = b.o[i], b.h[i], b.l[i]
                hit = (h >= trig) if side == 1 else (l <= trig)
                if hit:
                    fill = max(o, trig) if side == 1 else min(o, trig)
                    risk = (fill - stp) * side
                    target = None
                    if tgt == "MM":
                        target = mm
                        if (target - fill) * side <= 0:
                            target = None
                    else:
                        target = fill + side * float(tgt[1:]) * risk
                    if risk > 0 and (tgt != "MM" or target is not None):
                        used.add(pid)
                        pos = Trade(sym, side, sig, b.ts[i], fill, stp, target, pr, rt, fb, lot=lot)
                        entry_i = i
            # 2) manage
            if pos is not None:
                ex = manage(b, i, entry_i, pos.side, pos.stop, pos.target, a.max_hold)
                if ex is None and i - entry_i >= a.max_hold and i > entry_i:
                    ex = (b.o[i], "time")
                if ex is not None:
                    pos.exit_ts, pos.exit_px, pos.reason, pos.bars = b.ts[i], ex[0], ex[1], i - entry_i + 1
                    out.append(pos); pos = None
            if i == e - 1:
                if pos is not None:
                    pos.exit_ts, pos.exit_px, pos.bars = b.ts[i], b.c[i], i - entry_i + 1
                    pos.reason = "data_end" if e == len(b.c) else "corp_action"
                    out.append(pos); pos = None
                break
            if pos is not None:
                continue
            # 3) pattern at this close
            lo = max(s, i - a.max_flag)
            for side in (1, -1):
                if side == 1:
                    p = max(range(lo, i + 1), key=lambda k: (b.h[k], k))
                else:
                    p = min(range(lo, i + 1), key=lambda k: (b.l[k], -k))
                k = i - p
                if k < a.min_flag or k > a.max_flag or p - a.pole_bars < s or (side, p) in used:
                    continue
                if side == 1:
                    top = b.h[p]
                    base = min(b.l[p - a.pole_bars:p + 1])
                    height = top - base
                    if base <= 0 or height / base < pole_pct:
                        continue
                    flo, fhi = min(b.l[p + 1:i + 1]), max(b.h[p + 1:i + 1])
                    retr = (top - flo) / height
                    if retr > max_retr:
                        continue
                    order = (1, fhi, flo, fhi + height, (1, p), b.ts[i], height / base, retr, k)
                else:
                    bot = b.l[p]
                    top = max(b.h[p - a.pole_bars:p + 1])
                    height = top - bot
                    if height / top < pole_pct:
                        continue
                    fhi, flo = max(b.h[p + 1:i + 1]), min(b.l[p + 1:i + 1])
                    retr = (fhi - bot) / height
                    if retr > max_retr:
                        continue
                    order = (-1, flo, fhi, flo - height, (-1, p), b.ts[i], height / top, retr, k)
                break   # one order per bar; bull checked first
    return out


def control(sym, lot, b, segs, a, ref_trades, tgt, rng):
    """One random trade per pattern trade: same stock/side/stop %, random bar."""
    out = []
    starts = [(s, e) for s, e in segs if e - s > a.max_hold + 2]
    if not starts:
        return out
    for t in ref_trades:
        s, e = rng.choice(starts)
        i0 = rng.randrange(s + 1, e - 1)
        fill = b.o[i0]
        risk_pct = abs(t.entry_px - t.stop) / t.entry_px
        stp = fill * (1 - t.side * risk_pct)
        risk = fill * risk_pct
        if tgt == "MM":
            target = fill + t.side * abs(t.target - t.entry_px) / t.entry_px * fill if t.target else None
        else:
            target = fill + t.side * float(tgt[1:]) * risk
        pos = Trade(sym, t.side, b.ts[i0], b.ts[i0], fill, stp, target, 0, 0, 0, lot=lot)
        for i in range(i0, e):
            ex = manage(b, i, i0, t.side, stp, target, a.max_hold)
            if ex is None and i - i0 >= a.max_hold and i > i0:
                ex = (b.o[i], "time")
            if ex is None and i == e - 1:
                ex = (b.c[i], "data_end")
            if ex is not None:
                pos.exit_ts, pos.exit_px, pos.reason, pos.bars = b.ts[i], ex[0], ex[1], i - i0 + 1
                break
        out.append(pos)
    return out


def trade_net(t, slip):
    q = t.lot
    ef = t.entry_px * (1 + t.side * slip)
    xf = t.exit_px * (1 - t.side * slip)
    gross = t.side * (xf - ef) * q
    buy_px, sell_px = (ef, xf) if t.side == 1 else (xf, ef)
    bd, sd = (t.entry_ts[:10], t.exit_ts[:10]) if t.side == 1 else (t.exit_ts[:10], t.entry_ts[:10])
    cost = order_cost(buy_px, q, False, bd) + order_cost(sell_px, q, True, sd)
    return gross - cost, cost, t.entry_px * q


def stats(trades, slip, split=None):
    if not trades:
        return {"n": 0}
    rows = [trade_net(t, slip) for t in trades]
    bps = [r[0] / r[2] * 1e4 for r in rows]
    nets = [r[0] for r in rows]
    wins = [x for x in nets if x > 0]
    losses = [x for x in nets if x <= 0]
    sd = statistics.stdev(bps) if len(bps) > 1 else 0.0
    gross_r = [t.side * (t.exit_px - t.entry_px) / abs(t.entry_px - t.stop) for t in trades]
    out = {
        "n": len(trades), "win": len(wins) / len(nets) * 100, "bps": statistics.mean(bps),
        "t": statistics.mean(bps) / (sd / math.sqrt(len(bps))) if sd else 0.0,
        "pf": sum(wins) / -sum(losses) if losses and sum(losses) < 0 else float("inf"),
        "net": sum(nets), "cost_bps": statistics.mean(r[1] / r[2] * 1e4 for r in rows),
        "gross_r": statistics.mean(gross_r),
        "tgt_hit": sum(t.reason.startswith("target") for t in trades) / len(trades) * 100,
        "risk_pct": statistics.median(abs(t.entry_px - t.stop) / t.entry_px * 100 for t in trades),
        "bars": statistics.median(t.bars for t in trades),
        "long_n": sum(t.side == 1 for t in trades),
    }
    if split:
        h1 = [x for t, x in zip(trades, bps) if t.entry_ts[:10] < split]
        h2 = [x for t, x in zip(trades, bps) if t.entry_ts[:10] >= split]
        out["h1"] = statistics.mean(h1) if h1 else float("nan")
        out["h2"] = statistics.mean(h2) if h2 else float("nan")
    for side, key in ((1, "long"), (-1, "short")):
        xs = [x for t, x in zip(trades, bps) if t.side == side]
        out[key + "_bps"] = statistics.mean(xs) if xs else float("nan")
    return out


def book(trades, liq, max_pos, slip, margin_rate):
    order = sorted(trades, key=lambda t: (t.entry_ts, -liq.get(t.sym, 0.0), t.sym))
    open_, taken, events = [], [], []
    for t in order:
        open_ = [x for x in open_ if x.exit_ts > t.entry_ts]
        if len(open_) >= max_pos or any(x.sym == t.sym for x in open_):
            continue
        open_.append(t); taken.append(t)
    for t in taken:
        net, _, notional = trade_net(t, slip)
        events.append((t.entry_ts, 1, notional * margin_rate, 0.0))
        events.append((t.exit_ts, 0, -notional * margin_rate, net))
    events.sort(key=lambda x: (x[0], x[1]))
    m = pm = eq = pk = dd = 0.0
    for ts_, kind, dm, net in events:
        m += dm; pm = max(pm, m)
        if kind == 0:
            eq += net; pk = max(pk, eq); dd = max(dd, pk - eq)
    return {"n": len(taken), "net": eq, "dd": dd, "pm": pm}


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--timeframe", choices=sorted(TF_DEFAULTS), default="1h")
    ap.add_argument("--data-dir", type=Path, default=ROOT / "equity" / "data")
    ap.add_argument("--lots-file", type=Path, default=ROOT / "equity" / "fo_lot_sizes.csv")
    ap.add_argument("--lot-column", default="dec-26")
    ap.add_argument("--results-dir", type=Path, default=ROOT / "backtesting" / "results" / "equity-chart-patterns")
    ap.add_argument("--end-date", default="2026-11-26", help="last complete session")
    ap.add_argument("--pole-pcts", type=float, nargs="+", default=[2.0, 3.0, 5.0], help="min pole rise, %%")
    ap.add_argument("--max-retrs", type=float, nargs="+", default=[0.38, 0.50], help="max flag retracement of the pole")
    ap.add_argument("--targets", nargs="+", default=["R1", "R2", "R3", "R4", "MM"])
    ap.add_argument("--pole-bars", type=int, default=7, help="pole length window in bars")
    ap.add_argument("--min-flag", type=int, default=3)
    ap.add_argument("--max-flag", type=int, default=12)
    ap.add_argument("--max-hold", type=int, default=None, help="bars; default per timeframe")
    ap.add_argument("--min-bars", type=int, default=None)
    ap.add_argument("--break-pct", type=float, default=0.25)
    ap.add_argument("--slippage", type=float, default=0.0002, help="fraction per fill side")
    ap.add_argument("--max-positions", type=int, default=10)
    ap.add_argument("--margin-rate", type=float, default=0.20)
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--entry-bar", choices=["pessimistic", "optimistic"], default="pessimistic",
                    help="pessimistic: a bar that fills the entry and touches the stop is a stop; optimistic: it is not")
    ap.add_argument("--split-date", default=None, help="halves boundary; default = midpoint of the data")
    a = ap.parse_args()
    d = TF_DEFAULTS[a.timeframe]
    a.max_hold = a.max_hold or d["max_hold"]
    a.min_bars = a.min_bars or d["min_bars"]
    a.label = d["label"]
    return a


def fmt(x, nd=1):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "-"
    return "inf" if x == float("inf") else f"{x:,.{nd}f}"


def rs(x):
    return ("-Rs " if x < 0 else "Rs ") + f"{abs(x):,.0f}"


def main():
    global ENTRY_BAR_STOP
    a = parse_args()
    ENTRY_BAR_STOP = a.entry_bar == "pessimistic"
    a.results_dir.mkdir(parents=True, exist_ok=True)
    lots = {}
    with a.lots_file.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            v = (r.get(a.lot_column) or "").strip()
            if v.isdigit():
                lots[r["symbol"].replace("&", "_")] = int(v)
    stocks, skipped = [], []
    for p in sorted(a.data_dir.glob(f"*_{a.timeframe}.csv")):
        sym = p.name[: -len(f"_{a.timeframe}.csv")]
        if sym not in lots:
            skipped.append((sym, "no lot size")); continue
        b = load_bars(p, a.end_date)
        if len(b.c) < a.min_bars:
            skipped.append((sym, f"{len(b.c)} bars")); continue
        segs = segments(b, a.break_pct)
        liq = statistics.mean(b.c[i] * b.v[i] for i in range(len(b.c)))
        stocks.append((sym, lots[sym], b, segs, liq))
    first = min(s[2].day[0] for s in stocks)
    last = max(s[2].day[-1] for s in stocks)
    days = sorted({d for s in stocks for d in s[2].day})
    split = a.split_date or days[len(days) // 2]
    liq = {s[0]: s[4] for s in stocks}
    bh = [s[2].c[-1] / s[2].o[0] - 1 for s in stocks if len(s[3]) == 1]
    bh_med = statistics.median(bh) * 100
    print(f"{a.timeframe}: {len(stocks)} stocks {first} -> {last}, skipped {len(skipped)}")

    rows = []
    all_trades = {}
    for pp in a.pole_pcts:
        for mr in a.max_retrs:
            for tg in a.targets:
                tr = []
                for sym, lot, b, segs, _ in stocks:
                    tr += scan(sym, lot, b, segs, a, pp / 100, mr, tg)
                ctrl = []
                for seed in range(a.seeds):
                    rng = random.Random(seed)
                    ct = []
                    by_sym = {}
                    for t in tr:
                        by_sym.setdefault(t.sym, []).append(t)
                    for sym, lot, b, segs, _ in stocks:
                        if sym in by_sym:
                            ct += control(sym, lot, b, segs, a, by_sym[sym], tg, rng)
                    ctrl.append(stats(ct, a.slippage))
                key = (pp, mr, tg)
                all_trades[key] = tr
                st = stats(tr, a.slippage, split)
                st0 = stats(tr, 0.0)
                st5 = stats(tr, 0.0005)
                bk = book(tr, liq, a.max_positions, a.slippage, a.margin_rate) if tr else {"n": 0, "net": 0, "dd": 0, "pm": 0}
                cbps = statistics.mean(c["bps"] for c in ctrl if c["n"]) if any(c["n"] for c in ctrl) else float("nan")
                cwin = statistics.mean(c["win"] for c in ctrl if c["n"]) if any(c["n"] for c in ctrl) else float("nan")
                rows.append((key, st, st0, st5, bk, cbps, cwin))
                print(f"pole {pp}% retr {mr} {tg}: {st.get('n', 0)} trades, {fmt(st.get('bps'))} bps, ctrl {fmt(cbps)}")

    tag = f"flag_pole_{a.timeframe}" + ("" if ENTRY_BAR_STOP else "_optimistic")
    with (a.results_dir / f"{tag}_grid.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pole_pct", "max_retr", "target", "trades", "win_pct", "breakeven_win_pct", "avg_net_bps", "t", "pf",
                    "avg_gross_r", "target_hit_pct", "median_risk_pct", "median_bars", "cost_bps", "bps_slip0", "bps_slip5",
                    "h1_bps", "h2_bps", "long_bps", "short_bps", "net_all_1lot", "book_trades", "book_net", "book_dd",
                    "book_peak_margin", "control_bps", "control_win_pct"])
        for (pp, mr, tg), st, st0, st5, bk, cb, cw in rows:
            if not st["n"]:
                w.writerow([pp, mr, tg, 0]); continue
            be = 100 / (1 + float(tg[1:])) if tg != "MM" else ""
            w.writerow([pp, mr, tg, st["n"], f"{st['win']:.1f}", f"{be:.1f}" if be != "" else "", f"{st['bps']:.2f}",
                        f"{st['t']:.2f}", f"{st['pf']:.3f}", f"{st['gross_r']:.3f}", f"{st['tgt_hit']:.1f}",
                        f"{st['risk_pct']:.2f}", st["bars"], f"{st['cost_bps']:.2f}", f"{st0['bps']:.2f}", f"{st5['bps']:.2f}",
                        f"{st['h1']:.2f}", f"{st['h2']:.2f}", f"{st['long_bps']:.2f}", f"{st['short_bps']:.2f}",
                        f"{st['net']:.0f}", bk["n"], f"{bk['net']:.0f}", f"{bk['dd']:.0f}", f"{bk['pm']:.0f}",
                        f"{cb:.2f}", f"{cw:.1f}"])

    ref = (3.0, 0.5, "R2") if (3.0, 0.5, "R2") in all_trades else rows[0][0]
    with (a.results_dir / f"{tag}_trades.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pole_pct", "max_retr", "target_rule", "symbol", "side", "signal_ts", "entry_ts", "entry_px", "stop",
                    "target", "exit_ts", "exit_px", "exit_reason", "bars_held", "lot", "pole_rise_pct", "flag_retr",
                    "flag_bars", "risk_pct", "r_multiple", "cost_rs", "net_rs", "net_bps", "status"])
        for key in [k for k in all_trades if k[0] == ref[0] and k[1] == ref[1]]:
            for t in sorted(all_trades[key], key=lambda t: t.entry_ts):
                net, cost, notional = trade_net(t, a.slippage)
                risk = abs(t.entry_px - t.stop)
                w.writerow([key[0], key[1], key[2], t.sym, "LONG" if t.side == 1 else "SHORT", t.signal_ts, t.entry_ts,
                            f"{t.entry_px:.2f}", f"{t.stop:.2f}", "" if t.target is None else f"{t.target:.2f}",
                            t.exit_ts, f"{t.exit_px:.2f}", t.reason, t.bars, t.lot, f"{t.pole_pct * 100:.2f}",
                            f"{t.retr:.3f}", t.flag_bars, f"{risk / t.entry_px * 100:.2f}",
                            f"{t.side * (t.exit_px - t.entry_px) / risk:.2f}", f"{cost:.2f}", f"{net:.2f}",
                            f"{net / notional * 1e4:.2f}", "TRADED"])

    L = [f"# Flag & pole breakout scan — NSE F&O stocks, {a.label}", ""]
    L.append(f"- Universe: {len(stocks)} stocks with >= {a.min_bars} {a.timeframe} bars, {first} to {last} "
             f"(partial session after {a.end_date} dropped). Skipped {len(skipped)}: "
             + (", ".join(f"{s} ({r})" for s, r in skipped) or "none") + ".")
    L.append(f"- Context: median stock buy & hold over the window {bh_med:+.1f}%.")
    L.append(f"- Pole: rise >= pole % within {a.pole_bars} bars into the pole top. Flag: {a.min_flag}–{a.max_flag} bars, "
             f"never beyond the pole top, retracing <= max_retr of the pole. Entry: stop order at the flag high "
             f"(bear: flag low) for the next bar. Stop: the other side of the flag. Target: R x risk, or MM = pole "
             f"height from the breakout level. Time exit after {a.max_hold} bars.")
    L.append(f"- 1 futures lot at the {a.lot_column} lot size, priced off cash bars. Costs: Rs 20/order, exchange, SEBI, "
             f"stamp, STT 0.05% on the sell side, GST. Slippage {a.slippage * 1e4:.0f} bps per fill (sweep 0 / 5 bps).")
    L.append(f"- Control: each pattern trade replayed at a random bar of the same stock, same side, same stop %, same "
             f"exits; {a.seeds} seeds. Halves split at {split}.")
    L.append(f"- Entry-bar rule: {a.entry_bar} (a bar that both fills the entry and touches the stop "
             + ("counts as a stop)." if ENTRY_BAR_STOP else "does NOT stop the trade; an upper bound)."))
    L.append(f"- Book: max {a.max_positions} open, one per stock, margin {a.margin_rate * 100:.0f}% of notional.")
    L.append("")
    L.append("Breakeven win % for a target of R (ignoring costs) is 1/(1+R): 50% at 1:1, 33% at 1:2, 25% at 1:3, 20% at 1:4.")
    L.append("")
    L.append("| Pole | Retr | Target | Trades | Win % | Breakeven % | Net bps/trade | t | PF | Gross R | Target hit % | Risk % | Bars | Cost bps | Control bps | H1 / H2 bps | Long / Short bps | Net all (1 lot) | Book net | Book DD |")
    L.append("|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---:|---:|---:|")
    for (pp, mr, tg), st, st0, st5, bk, cb, cw in rows:
        if not st["n"]:
            L.append(f"| {pp:g}% | {mr:g} | {tg} | 0 |" + " |" * 16); continue
        be = f"{100 / (1 + float(tg[1:])):.0f}" if tg != "MM" else "-"
        tgl = f"1:{tg[1:]}" if tg != "MM" else "measured move"
        L.append(f"| {pp:g}% | {mr:g} | {tgl} | {st['n']} | {fmt(st['win'])} | {be} | {fmt(st['bps'])} | {fmt(st['t'], 2)} | "
                 f"{fmt(st['pf'], 2)} | {fmt(st['gross_r'], 2)} | {fmt(st['tgt_hit'])} | {fmt(st['risk_pct'], 2)} | {st['bars']} | "
                 f"{fmt(st['cost_bps'])} | {fmt(cb)} | {fmt(st['h1'])} / {fmt(st['h2'])} | {fmt(st['long_bps'])} / {fmt(st['short_bps'])} | "
                 f"{rs(st['net'])} | {rs(bk['net'])} | {rs(bk['dd'])} |")
    L.append("")
    L.append(f"Trades file: every target rule for pole {ref[0]:g}% / retr {ref[1]:g}. Grid CSV has the 0 and 5 bps slippage columns and peak book margin.")
    (a.results_dir / f"{tag}_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote", a.results_dir / f"{tag}_summary.md")


if __name__ == "__main__":
    main()
