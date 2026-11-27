#!/usr/bin/env python3
"""Equity trend swing: daily trend filter + 1-hour Supertrend or Fibonacci entry.

Universe: NSE F&O stocks from equity/data/ (yfinance, see equity/README.md),
traded as one futures lot at the CURRENT lot size (equity/fo_lot_sizes.csv),
priced off cash-market bars. Positions are held across days (swing).

Trend   : daily Supertrend direction from the last daily bar dated BEFORE the
          trading day (optionally also daily ADX >= threshold).
Entry ST: a 1h Supertrend flip in the trend direction; market entry at the next
          1h bar's open; initial stop = the 1h Supertrend line at the signal bar.
Entry FB: a confirmed 1h swing (fractal pivots, k bars each side) in the trend
          direction; a resting limit at the retracement level; stop at the
          78.6% level or the swing extreme; target at an extension or none.
Exit    : resting stop (fills at the stop, or at the open if the bar gaps
          through it), resting target likewise; stop wins when one bar touches
          both. 'trail' = no target; the stop ratchets to the 1h Supertrend line
          while that line is on the trade's side.
Controls: random entries (coin-flip direction, or trend direction) with the ST
          exit engine, matched to the ST trade count, averaged over seeds.

Causality: a 1h bar stamped T is known at T+60 min (the 15:15 bar at 15:30).
Every decision made at a bar's close acts from the next bar onward.
Corporate actions (an open more than --break-pct away from the previous close,
e.g. VEDL's demerger) close open trades at the previous close and restart all
indicators.
"""
from __future__ import annotations

import argparse
import bisect
import csv
import math
import random
import statistics
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

# Futures statutory costs (NSE, per order, on turnover).
BROKERAGE = 20.0
EXCHANGE = 0.0000173        # NSE futures transaction charge from 2024-10-01
SEBI = 0.000001
STAMP_BUY = 0.00002
STT_FUT_ERAS = [("2026-03-31", 0.0002), ("9999-12-31", 0.0005)]  # sell side; 0.05% from 2026-04-01


def order_cost(price: float, qty: int, is_sell: bool, day: str) -> float:
    turnover = price * qty
    exchange, sebi = EXCHANGE * turnover, SEBI * turnover
    stt = next(r for cut, r in STT_FUT_ERAS if day <= cut) * turnover if is_sell else 0.0
    stamp = 0.0 if is_sell else STAMP_BUY * turnover
    return BROKERAGE + exchange + sebi + stt + stamp + 0.18 * (BROKERAGE + exchange + sebi)


# --------------------------------------------------------------------------- data

@dataclass
class Bars:
    ts: list
    day: list
    o: list
    h: list
    l: list
    c: list
    v: list


def load_bars(path: Path, end_date: str, intraday: bool) -> Bars:
    b = Bars([], [], [], [], [], [], [])
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ts = r["timestamp"]
            d = ts[:10]
            if d > end_date:
                continue
            o, h, l, c = (float(r[k]) for k in ("open", "high", "low", "close"))
            if min(o, h, l, c) <= 0:
                continue
            b.ts.append(ts); b.day.append(d)
            b.o.append(o); b.h.append(h); b.l.append(l); b.c.append(c); b.v.append(float(r["volume"]))
    return b


def break_days(b: Bars, pct: float) -> set:
    return {b.day[i] for i in range(1, len(b.c)) if abs(b.o[i] / b.c[i - 1] - 1) > pct}


def segments(b: Bars, breaks: set) -> list:
    """Index ranges [s, e) split at the first bar of each break day."""
    cuts = [0] + [i for i in range(1, len(b.day)) if b.day[i] != b.day[i - 1] and b.day[i] in breaks] + [len(b.day)]
    return [(cuts[k], cuts[k + 1]) for k in range(len(cuts) - 1) if cuts[k + 1] > cuts[k]]


# --------------------------------------------------------------------------- indicators

def supertrend(h, l, c, period: int, mult: float):
    """Same recurrence as futures-options-hybrid: Wilder ATR seeded with N TRs."""
    n = len(c)
    direction, line, atr_out = [0] * n, [None] * n, [None] * n
    atr = upper = lower = None
    seed, d = [], -1
    for i in range(n):
        tr = h[i] - l[i] if i == 0 else max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
        if atr is None:
            seed.append(tr)
            if len(seed) < period:
                continue
            atr = sum(seed) / period
        else:
            atr = (atr * (period - 1) + tr) / period
        mid = (h[i] + l[i]) / 2
        bu, bl = mid + mult * atr, mid - mult * atr
        if upper is None:
            upper, lower = bu, bl
        else:
            upper = bu if bu < upper or c[i - 1] > upper else upper
            lower = bl if bl > lower or c[i - 1] < lower else lower
            d = (1 if c[i] > upper else -1) if d == -1 else (-1 if c[i] < lower else 1)
        direction[i] = d
        line[i] = lower if d == 1 else upper
        atr_out[i] = atr
    return direction, line, atr_out


def adx(h, l, c, period: int = 14):
    n = len(c)
    out = [None] * n
    if n <= 2 * period:
        return out
    tr_s = pdm_s = mdm_s = 0.0
    dxs = []
    a = None
    for i in range(1, n):
        up, dn = h[i] - h[i - 1], l[i - 1] - l[i]
        pdm = up if up > dn and up > 0 else 0.0
        mdm = dn if dn > up and dn > 0 else 0.0
        tr = max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
        if i <= period:
            tr_s += tr; pdm_s += pdm; mdm_s += mdm
            if i < period:
                continue
        else:
            tr_s = tr_s - tr_s / period + tr
            pdm_s = pdm_s - pdm_s / period + pdm
            mdm_s = mdm_s - mdm_s / period + mdm
        pdi = 100 * pdm_s / tr_s if tr_s else 0.0
        mdi = 100 * mdm_s / tr_s if tr_s else 0.0
        dx = 100 * abs(pdi - mdi) / (pdi + mdi) if pdi + mdi else 0.0
        if a is None:
            dxs.append(dx)
            if len(dxs) == period:
                a = sum(dxs) / period
                out[i] = a
        else:
            a = (a * (period - 1) + dx) / period
            out[i] = a
    return out


def pivots(h, l, k: int):
    """pivot_high[i] / pivot_low[i] true if bar i is a fractal; confirmed at i+k."""
    n = len(h)
    ph, pl = [False] * n, [False] * n
    for i in range(k, n - k):
        if h[i] > max(h[i - k:i]) and h[i] >= max(h[i + 1:i + k + 1]):
            ph[i] = True
        if l[i] < min(l[i - k:i]) and l[i] <= min(l[i + 1:i + k + 1]):
            pl[i] = True
    return ph, pl


# --------------------------------------------------------------------------- stock model

@dataclass
class Stock:
    sym: str
    lot: int
    hb: Bars
    segs: list
    st_dir: list
    st_line: list
    atr: list
    ph: list
    pl: list
    trend: list          # per 1h bar: daily trend dir (0 = unknown)
    trend_adx: list
    liquidity: float


def build_stock(sym, lot, hb: Bars, db: Bars, args) -> Stock:
    breaks = break_days(hb, args.break_pct) | break_days(db, args.break_pct)
    n = len(hb.c)
    st_dir, st_line, atr = [0] * n, [None] * n, [None] * n
    ph, pl = [False] * n, [False] * n
    segs = segments(hb, breaks)
    for s, e in segs:
        d_, ln, at = supertrend(hb.h[s:e], hb.l[s:e], hb.c[s:e], args.st_period, args.st_mult)
        st_dir[s:e], st_line[s:e], atr[s:e] = d_, ln, at
        a_, b_ = pivots(hb.h[s:e], hb.l[s:e], args.pivot_k)
        ph[s:e], pl[s:e] = a_, b_
    # daily trend per daily segment
    dsegs = segments(db, breaks)
    d_dates, d_dir, d_adx, d_seg = [], [], [], []
    for si, (s, e) in enumerate(dsegs):
        dd, _, _ = supertrend(db.h[s:e], db.l[s:e], db.c[s:e], args.dst_period, args.dst_mult)
        ax = adx(db.h[s:e], db.l[s:e], db.c[s:e], 14)
        for j in range(s, e):
            d_dates.append(db.day[j]); d_dir.append(dd[j - s]); d_adx.append(ax[j - s]); d_seg.append(si)
    seg_start_days = [db.day[s] for s, _ in dsegs]
    trend, trend_adx = [0] * n, [None] * n
    for i in range(n):
        k = bisect.bisect_left(d_dates, hb.day[i]) - 1          # last daily bar strictly before today
        if k < 0:
            continue
        today_seg = bisect.bisect_right(seg_start_days, hb.day[i]) - 1
        if d_seg[k] != today_seg:
            continue                                              # trend not re-warmed after a break
        trend[i], trend_adx[i] = d_dir[k], d_adx[k]
    first = hb.day[0] if hb.day else "9999"
    vals = [db.c[j] * db.v[j] for j in range(len(db.c)) if db.day[j] < first]
    liq = statistics.mean(vals[-250:]) if vals else 0.0
    return Stock(sym, lot, hb, segs, st_dir, st_line, atr, ph, pl, trend, trend_adx, liq)


# --------------------------------------------------------------------------- simulation

@dataclass
class Config:
    name: str
    entry: str            # st | fib | rand_coin | rand_trend
    filt: str             # none | dst | dst_adx
    direction: str        # long | both
    target: str           # trail | 3R | 2R | ext1.618 | ext1.272
    retr: float = 0.618
    stop: str = "swing"   # swing | 786 (fib only)
    rand_p: float = 0.0
    seed: int = 0


@dataclass
class Trade:
    cfg: str
    sym: str
    side: int
    signal_ts: str
    entry_ts: str
    entry_px: float
    stop0: float
    target: float | None
    exit_ts: str = ""
    exit_px: float = 0.0
    reason: str = ""
    bars: int = 0
    lot: int = 0


def trend_ok(stk: Stock, i: int, side: int, cfg: Config, args) -> bool:
    if cfg.direction == "long" and side != 1:
        return False
    if cfg.filt == "none":
        return True
    if stk.trend[i] != side:
        return False
    if cfg.filt == "dst_adx":
        a = stk.trend_adx[i]
        return a is not None and a >= args.adx_min
    return True


def simulate(stk: Stock, cfg: Config, args, rng: random.Random | None) -> list:
    hb = stk.hb
    trades = []
    for s, e in stk.segs:
        pos: Trade | None = None
        stop = target = None
        pending = None        # ("mkt", side, stop0, signal_ts) | ("lim", side, E, stop0, tgt, H_or_L, expires_i, signal_ts)
        last_ph = last_pl = None   # (idx, price) of last confirmed pivots
        for i in range(s, e):
            o, h, l, c = hb.o[i], hb.h[i], hb.l[i], hb.c[i]

            # ---- 1) entry orders resting from the previous close
            if pos is None and pending is not None:
                if pending[0] == "mkt":
                    _, side, stop0, sig = pending
                    pending = None
                    if (side == 1 and o > stop0) or (side == -1 and o < stop0):
                        risk = abs(o - stop0)
                        tgt = None
                        if cfg.target.endswith("R"):
                            tgt = o + side * float(cfg.target[:-1]) * risk
                        pos = Trade(cfg.name, stk.sym, side, sig, hb.ts[i], o, stop0, tgt, lot=stk.lot)
                        stop, target, entry_i = stop0, tgt, i
                else:
                    _, side, E, stop0, tgt, extreme, exp_i, sig = pending
                    if i > exp_i or not trend_ok(stk, i, side, cfg, args):
                        pending = None
                    elif (side == 1 and o > extreme) or (side == -1 and o < extreme):
                        pending = None                       # broke the swing before filling
                    elif (side == 1 and l <= E) or (side == -1 and h >= E):
                        fill = min(o, E) if side == 1 else max(o, E)
                        pending = None
                        if (side == 1 and fill > stop0) or (side == -1 and fill < stop0):
                            pos = Trade(cfg.name, stk.sym, side, sig, hb.ts[i], fill, stop0, tgt, lot=stk.lot)
                            stop, target, entry_i = stop0, tgt, i
                            # the bar's open preceded the fill only if we filled at the open
                    elif (side == 1 and h > extreme) or (side == -1 and l < extreme):
                        pending = None

            # ---- 2) manage the open position on this bar
            if pos is not None:
                side = pos.side
                filled_at_open = pos.entry_ts == hb.ts[i] and pos.entry_px == o
                same_bar_limit = pos.entry_ts == hb.ts[i] and not filled_at_open
                exit_px = reason = None
                if side == 1:
                    if not same_bar_limit and o <= stop:
                        exit_px, reason = o, "stop_gap"
                    elif l <= stop:
                        exit_px, reason = stop, "stop"
                    elif target is not None and not same_bar_limit and o >= target:
                        exit_px, reason = o, "target_gap"
                    elif target is not None and h >= target and not same_bar_limit:
                        exit_px, reason = target, "target"
                else:
                    if not same_bar_limit and o >= stop:
                        exit_px, reason = o, "stop_gap"
                    elif h >= stop:
                        exit_px, reason = stop, "stop"
                    elif target is not None and not same_bar_limit and o <= target:
                        exit_px, reason = o, "target_gap"
                    elif target is not None and l <= target and not same_bar_limit:
                        exit_px, reason = target, "target"
                if exit_px is not None:
                    pos.exit_ts, pos.exit_px, pos.reason, pos.bars = hb.ts[i], exit_px, reason, i - entry_i + 1
                    trades.append(pos)
                    pos = None

            # ---- 3) decisions at this bar's close (act from bar i+1)
            if i == e - 1:
                if pos is not None:
                    pos.exit_ts, pos.exit_px = hb.ts[i], c
                    pos.reason = "data_end" if e == len(hb.c) else "corp_action"
                    pos.bars = i - entry_i + 1
                    trades.append(pos)
                    pos = None
                break

            # pivots confirmed at this close (tracked whether or not a trade is open)
            j = i - args.pivot_k
            new_ph = new_pl = False
            if cfg.entry == "fib" and j >= s:
                if stk.pl[j]:
                    new_pl, prev_pl = True, last_pl
                    last_pl = (j, hb.l[j])
                if stk.ph[j]:
                    new_ph, prev_ph = True, last_ph
                    last_ph = (j, hb.h[j])

            if pos is not None:
                side = pos.side
                d, ln = stk.st_dir[i], stk.st_line[i]
                if cfg.target == "trail" and d == side and ln is not None:
                    stop = max(stop, ln) if side == 1 else min(stop, ln)
                if cfg.entry in ("st", "rand_coin", "rand_trend") and cfg.target == "trail":
                    prev = stk.st_dir[i - 1] if i > s else 0
                    if d == -side and prev == side:
                        # Supertrend flipped against the trade at this close: exit at the next open
                        nxt = i + 1
                        pos.exit_ts, pos.exit_px, pos.reason = hb.ts[nxt], hb.o[nxt], "st_flip"
                        pos.bars = nxt - entry_i + 1
                        trades.append(pos)
                        pos = None
                        # the exit consumes bar i+1's open; no new entry on the same open
                        continue
                continue

            if cfg.entry == "st":
                d, prev = stk.st_dir[i], (stk.st_dir[i - 1] if i > s else 0)
                if d != 0 and prev != 0 and d != prev and stk.st_line[i] is not None and trend_ok(stk, i, d, cfg, args):
                    pending = ("mkt", d, stk.st_line[i], hb.ts[i])

            elif cfg.entry in ("rand_coin", "rand_trend"):
                if stk.atr[i] is not None and rng.random() < cfg.rand_p:
                    side = rng.choice((1, -1)) if cfg.entry == "rand_coin" else stk.trend[i]
                    if side != 0 and (cfg.direction == "both" or side == 1):
                        stop0 = hb.c[i] - side * args.st_mult * stk.atr[i]
                        pending = ("mkt", side, stop0, hb.ts[i])

            elif cfg.entry == "fib":
                if j >= s:
                    # the opposite pivot must predate this one (a pivot confirmed on this same
                    # bar at an earlier index is fine; last_* already holds it)
                    for side, newp, other in ((1, new_ph, last_pl), (-1, new_pl, last_ph)):
                        if not newp or other is None or other[0] >= j:
                            continue
                        if not trend_ok(stk, i, side, cfg, args):
                            continue
                        lo_i = other[0]
                        if side == 1:
                            H, L = hb.h[j], other[1]
                            if max(hb.h[lo_i:j + 1]) > H or min(hb.l[lo_i:j + 1]) < L:
                                continue
                        else:
                            L, H = hb.l[j], other[1]
                            if min(hb.l[lo_i:j + 1]) < L or max(hb.h[lo_i:j + 1]) > H:
                                continue
                        swing = H - L
                        if stk.atr[i] is None or swing < args.swing_min_atr * stk.atr[i]:
                            continue
                        if side == 1:
                            E = H - cfg.retr * swing
                            stop0 = L if cfg.stop == "swing" else H - 0.786 * swing
                            tgt = None if cfg.target == "trail" else L + float(cfg.target[3:]) * swing
                            if min(hb.l[j + 1:i + 1]) <= E:
                                continue                     # retrace happened before the pivot was knowable
                            pending = ("lim", 1, E, stop0, tgt, H, i + args.setup_bars, hb.ts[i])
                        else:
                            E = L + cfg.retr * swing
                            stop0 = H if cfg.stop == "swing" else L + 0.786 * swing
                            tgt = None if cfg.target == "trail" else H - float(cfg.target[3:]) * swing
                            if max(hb.h[j + 1:i + 1]) >= E:
                                continue
                            pending = ("lim", -1, E, stop0, tgt, L, i + args.setup_bars, hb.ts[i])
    return trades


# --------------------------------------------------------------------------- accounting

def trade_net(t: Trade, slip: float) -> tuple:
    """(net_rs, cost_rs, notional) for one lot with slippage `slip` (fraction per side)."""
    q = t.lot
    ef = t.entry_px * (1 + t.side * slip)
    xf = t.exit_px * (1 - t.side * slip)
    gross = t.side * (xf - ef) * q
    buy_px, sell_px = (ef, xf) if t.side == 1 else (xf, ef)
    buy_day, sell_day = (t.entry_ts[:10], t.exit_ts[:10]) if t.side == 1 else (t.exit_ts[:10], t.entry_ts[:10])
    cost = order_cost(buy_px, q, False, buy_day) + order_cost(sell_px, q, True, sell_day)
    return gross - cost, cost, t.entry_px * q


def stats(trades: list, slip: float, split: str) -> dict:
    if not trades:
        return {"n": 0}
    rows = [(t, *trade_net(t, slip)) for t in trades]
    bps = [r[1] / r[3] * 1e4 for r in rows]
    nets = [r[1] for r in rows]
    wins = [x for x in nets if x > 0]
    losses = [x for x in nets if x <= 0]
    rmult = [t.side * (t.exit_px - t.entry_px) / abs(t.entry_px - t.stop0) for t in trades if abs(t.entry_px - t.stop0) > 0]
    sd = statistics.stdev(bps) if len(bps) > 1 else 0.0
    h1 = [b for t, b in zip(trades, bps) if t.entry_ts[:10] < split]
    h2 = [b for t, b in zip(trades, bps) if t.entry_ts[:10] >= split]
    lo = [b for t, b in zip(trades, bps) if t.side == 1]
    sh = [b for t, b in zip(trades, bps) if t.side == -1]
    return {
        "n": len(trades),
        "win": len(wins) / len(nets) * 100,
        "avg_bps": statistics.mean(bps),
        "t": statistics.mean(bps) / (sd / math.sqrt(len(bps))) if sd else 0.0,
        "pf": sum(wins) / -sum(losses) if losses and sum(losses) < 0 else float("inf"),
        "avg_r": statistics.mean(rmult) if rmult else 0.0,
        "net": sum(nets),
        "cost": sum(r[2] for r in rows),
        "h1": statistics.mean(h1) if h1 else float("nan"), "n1": len(h1),
        "h2": statistics.mean(h2) if h2 else float("nan"), "n2": len(h2),
        "long_bps": statistics.mean(lo) if lo else float("nan"), "nl": len(lo),
        "short_bps": statistics.mean(sh) if sh else float("nan"), "ns": len(sh),
        "bars": statistics.median([t.bars for t in trades]),
        "risk_pct": statistics.median([abs(t.entry_px - t.stop0) / t.entry_px * 100 for t in trades]),
    }


def book(trades: list, liq: dict, max_pos: int, slip: float, margin_rate: float) -> dict:
    """Take signals in entry order (ties: more liquid first) while < max_pos are open."""
    order = sorted(trades, key=lambda t: (t.entry_ts, -liq.get(t.sym, 0.0), t.sym))
    open_, taken = [], []
    events = []
    for t in order:
        open_ = [x for x in open_ if x.exit_ts > t.entry_ts]
        if len(open_) >= max_pos or any(x.sym == t.sym for x in open_):
            continue
        open_.append(t)
        taken.append(t)
    # closed-trade equity and peak margin
    for t in taken:
        net, _, notional = trade_net(t, slip)
        events.append((t.entry_ts, 1, notional * margin_rate))
        events.append((t.exit_ts, 0, -notional * margin_rate, net))
    events.sort(key=lambda x: (x[0], x[1]))
    margin = peak_margin = eq = peak = dd = 0.0
    for ev in events:
        margin += ev[2]
        peak_margin = max(peak_margin, margin)
        if ev[1] == 0:
            eq += ev[3]
            peak = max(peak, eq)
            dd = max(dd, peak - eq)
    return {"n": len(taken), "net": eq, "dd": dd, "peak_margin": peak_margin, "taken": taken}


# --------------------------------------------------------------------------- main

def parse_args():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", type=Path, default=ROOT / "equity" / "data")
    ap.add_argument("--lots-file", type=Path, default=ROOT / "equity" / "fo_lot_sizes.csv")
    ap.add_argument("--lot-column", default="dec-26")
    ap.add_argument("--results-dir", type=Path, default=ROOT / "backtesting" / "results" / "equity-trend-swing")
    ap.add_argument("--end-date", default="2026-11-26", help="last complete session to use")
    ap.add_argument("--split-date", default="2026-05-27", help="first half / second half boundary")
    ap.add_argument("--min-bars", type=int, default=500, help="skip stocks with fewer 1h bars")
    ap.add_argument("--st-period", type=int, default=10)
    ap.add_argument("--st-mult", type=float, default=3.0)
    ap.add_argument("--dst-period", type=int, default=10)
    ap.add_argument("--dst-mult", type=float, default=3.0)
    ap.add_argument("--adx-min", type=float, default=25.0)
    ap.add_argument("--pivot-k", type=int, default=3)
    ap.add_argument("--swing-min-atr", type=float, default=2.0)
    ap.add_argument("--setup-bars", type=int, default=21, help="fib limit order lifetime in 1h bars (~3 sessions)")
    ap.add_argument("--break-pct", type=float, default=0.25)
    ap.add_argument("--slippage", type=float, default=0.0002, help="fraction of price per fill side")
    ap.add_argument("--max-positions", type=int, default=10)
    ap.add_argument("--margin-rate", type=float, default=0.20, help="futures margin as a fraction of notional")
    ap.add_argument("--seeds", type=int, default=20)
    return ap.parse_args()


def fmt(x, nd=1):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "-"
    if x == float("inf"):
        return "inf"
    return f"{x:,.{nd}f}"


def rs(x):
    s = f"{abs(x):,.0f}"
    return ("-Rs " if x < 0 else "Rs ") + s


def main() -> int:
    args = parse_args()
    args.results_dir.mkdir(parents=True, exist_ok=True)
    lots = {}
    with args.lots_file.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            v = (r.get(args.lot_column) or "").strip()
            if v.isdigit():
                lots[r["symbol"].replace("&", "_")] = int(v)

    stocks, skipped = [], []
    for p in sorted(args.data_dir.glob("*_1h.csv")):
        sym = p.name[:-7]
        if sym not in lots:
            skipped.append((sym, "no lot size")); continue
        dpath = args.data_dir / f"{sym}_1d.csv"
        if not dpath.exists():
            skipped.append((sym, "no daily file")); continue
        hb = load_bars(p, args.end_date, True)
        if len(hb.c) < args.min_bars:
            skipped.append((sym, f"{len(hb.c)} 1h bars")); continue
        db = load_bars(dpath, args.end_date, False)
        stocks.append(build_stock(sym, lots[sym], hb, db, args))
    liq = {s.sym: s.liquidity for s in stocks}
    first_day = min(s.hb.day[0] for s in stocks)
    last_day = max(s.hb.day[-1] for s in stocks)
    breaks = [(s.sym, s.hb.day[a]) for s in stocks for a, _ in s.segs[1:]]
    print(f"{len(stocks)} stocks, {first_day} -> {last_day}; skipped {len(skipped)}; breaks {breaks}")

    # universe buy & hold (context for long bias)
    bh = [s.hb.c[-1] / s.hb.o[0] - 1 for s in stocks if len(s.segs) == 1]
    bh_med, bh_up = statistics.median(bh) * 100, sum(1 for x in bh if x > 0) / len(bh) * 100

    configs = []
    for filt in ("none", "dst", "dst_adx"):
        for direction in ("long", "both"):
            for tgt in ("trail", "3R"):
                configs.append(Config(f"st|{filt}|{direction}|{tgt}", "st", filt, direction, tgt))
    for filt in ("dst", "dst_adx"):
        for direction in ("long", "both"):
            for retr in (0.5, 0.618):
                for stp in ("786", "swing"):
                    for tgt in ("ext1.618", "trail"):
                        configs.append(Config(f"fib|{filt}|{direction}|r{retr}|s{stp}|{tgt}", "fib", filt, direction, tgt, retr, stp))

    results = {}
    for cfg in configs:
        tr = [t for s in stocks for t in simulate(s, cfg, args, None)]
        results[cfg.name] = tr
        print(f"{cfg.name:<45} {len(tr):>6} trades")

    # random controls matched to the default ST trade count
    total_bars = sum(len(s.hb.c) for s in stocks)
    controls = {}
    for kind in ("rand_coin", "rand_trend"):
        for direction in ("long", "both"):
            ref = len(results[f"st|dst|{direction}|trail"])
            p = ref / total_bars * 1.6   # entries are blocked while a trade is open; scale up to match counts
            per_seed = []
            for seed in range(args.seeds):
                rng = random.Random(seed)
                cfg = Config(f"{kind}|{direction}|trail", kind, "none", direction, "trail", rand_p=p, seed=seed)
                tr = [t for s in stocks for t in simulate(s, cfg, args, rng)]
                per_seed.append(stats(tr, args.slippage, args.split_date))
            controls[f"{kind}|{direction}"] = per_seed
            avg = statistics.mean(x["avg_bps"] for x in per_seed)
            print(f"control {kind}|{direction}: mean {avg:.1f} bps over {args.seeds} seeds, ~{per_seed[0]['n']} trades")

    write_outputs(args, stocks, skipped, breaks, results, controls, liq, first_day, last_day, bh_med, bh_up)
    return 0


def write_outputs(args, stocks, skipped, breaks, results, controls, liq, first_day, last_day, bh_med, bh_up):
    out = args.results_dir
    base = "equity_trend_swing"
    rows = []
    for name, tr in results.items():
        st = {k: stats(tr, s, args.split_date) for k, s in (("s0", 0.0), ("s", args.slippage), ("s5", 0.0005))}
        bk = book(tr, liq, args.max_positions, args.slippage, args.margin_rate)
        rows.append((name, st, bk))

    # grid CSV
    with (out / f"{base}_grid.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["config", "trades", "win_pct", "avg_net_bps", "t_stat", "pf", "avg_r", "median_risk_pct",
                    "median_bars_held", "net_rs_all_1lot", "bps_slip0", "bps_slip5bp", "h1_bps", "h1_n", "h2_bps", "h2_n",
                    "long_bps", "long_n", "short_bps", "short_n", "book_trades", "book_net_rs", "book_dd_rs", "book_peak_margin_rs"])
        for name, st, bk in rows:
            s = st["s"]
            if s["n"] == 0:
                w.writerow([name, 0]); continue
            w.writerow([name, s["n"], f"{s['win']:.1f}", f"{s['avg_bps']:.2f}", f"{s['t']:.2f}", f"{s['pf']:.3f}",
                        f"{s['avg_r']:.3f}", f"{s['risk_pct']:.2f}", s["bars"], f"{s['net']:.0f}",
                        f"{st['s0']['avg_bps']:.2f}", f"{st['s5']['avg_bps']:.2f}",
                        f"{s['h1']:.2f}", s["n1"], f"{s['h2']:.2f}", s["n2"],
                        f"{s['long_bps']:.2f}", s["nl"], f"{s['short_bps']:.2f}", s["ns"],
                        bk["n"], f"{bk['net']:.0f}", f"{bk['dd']:.0f}", f"{bk['peak_margin']:.0f}"])

    # trades for the two headline configs
    headline = ["st|dst|both|trail", "fib|dst|both|r0.618|sswing|trail"]
    for name in headline:
        tag = name.replace("|", "_").replace(".", "")
        with (out / f"{base}_{tag}_trades.csv").open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["symbol", "side", "signal_ts", "entry_ts", "entry_px", "stop0", "target", "exit_ts", "exit_px",
                        "exit_reason", "bars_held", "lot", "risk_pct", "r_multiple", "cost_rs", "net_rs", "net_bps", "status"])
            for t in sorted(results[name], key=lambda t: t.entry_ts):
                net, cost, notional = trade_net(t, args.slippage)
                risk = abs(t.entry_px - t.stop0)
                w.writerow([t.sym, "LONG" if t.side == 1 else "SHORT", t.signal_ts, t.entry_ts, f"{t.entry_px:.2f}",
                            f"{t.stop0:.2f}", "" if t.target is None else f"{t.target:.2f}", t.exit_ts, f"{t.exit_px:.2f}",
                            t.reason, t.bars, t.lot, f"{risk / t.entry_px * 100:.2f}",
                            f"{t.side * (t.exit_px - t.entry_px) / risk:.2f}" if risk else "",
                            f"{cost:.2f}", f"{net:.2f}", f"{net / notional * 1e4:.2f}", "TRADED"])

    # summary markdown
    L = []
    L.append("# Equity trend swing — daily trend + 1h Supertrend / Fibonacci entry\n")
    L.append(f"- Universe: {len(stocks)} NSE F&O stocks (yfinance 1h + daily, `equity/data/`); skipped {len(skipped)}: "
             + ", ".join(f"{s} ({r})" for s, r in skipped) + ".")
    L.append(f"- Period (1h entries): {first_day} to {last_day}. Halves split at {args.split_date}.")
    L.append(f"- Corporate-action breaks (indicators restart, open trades closed): {', '.join(f'{s} {d}' for s, d in breaks) or 'none'}.")
    L.append(f"- Context: universe buy & hold over the period, median stock {bh_med:+.1f}%, {bh_up:.0f}% of stocks up.")
    L.append(f"- Instrument: 1 futures lot at the {args.lot_column} lot size, priced off cash bars (no basis/roll). "
             f"Costs: Rs 20/order, exchange 0.00173%, SEBI, stamp 0.002% buy, STT 0.02% sell (0.05% from 2026-04-01), 18% GST.")
    L.append(f"- Slippage {args.slippage * 1e4:.0f} bps per fill side (sweep columns at 0 and 5 bps).")
    L.append(f"- 1h Supertrend({args.st_period},{args.st_mult:g}); daily Supertrend({args.dst_period},{args.dst_mult:g}); "
             f"ADX filter >= {args.adx_min:g}; fractal pivots k={args.pivot_k}; swing >= {args.swing_min_atr:g} x 1h ATR; "
             f"fib orders live {args.setup_bars} bars.")
    L.append(f"- Book: max {args.max_positions} open positions, one per stock, ties go to the more liquid stock; "
             f"margin {args.margin_rate * 100:.0f}% of notional; drawdown on closed-trade equity.\n")
    L.append("Per-trade numbers are net of costs, in bps of entry notional. `all signals` takes every trade (1 lot each, "
             "unbounded capital); `book` is the capped portfolio.\n")
    L.append("| Config | Trades | Win % | Avg bps | t | PF | Avg R | Risk % | Bars | H1 bps | H2 bps | Long bps (n) | Short bps (n) | 0/5 bp slip | Net all | Book net | Book DD | Peak margin |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for name, st, bk in rows:
        s = st["s"]
        if s["n"] == 0:
            L.append(f"| {name} | 0 |" + " |" * 17); continue
        L.append(f"| {name} | {s['n']} | {fmt(s['win'])} | {fmt(s['avg_bps'])} | {fmt(s['t'], 2)} | {fmt(s['pf'], 2)} | "
                 f"{fmt(s['avg_r'], 2)} | {fmt(s['risk_pct'], 2)} | {s['bars']} | {fmt(s['h1'])} | {fmt(s['h2'])} | "
                 f"{fmt(s['long_bps'])} ({s['nl']}) | {fmt(s['short_bps'])} ({s['ns']}) | "
                 f"{fmt(st['s0']['avg_bps'])} / {fmt(st['s5']['avg_bps'])} | {rs(s['net'])} | {rs(bk['net'])} | {rs(bk['dd'])} | {rs(bk['peak_margin'])} |")
    L.append("\n## Random-entry controls (ST trailing exit, initial stop 3 x 1h ATR)\n")
    L.append(f"{args.seeds} seeds each; entry probability tuned to roughly match the ST trade count.\n")
    L.append("| Control | Trades (avg) | Avg bps: mean | min | max | Win % | Long bps | Short bps |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for k, per in controls.items():
        a = [x["avg_bps"] for x in per]
        L.append(f"| {k} | {statistics.mean(x['n'] for x in per):.0f} | {statistics.mean(a):.1f} | {min(a):.1f} | {max(a):.1f} | "
                 f"{statistics.mean(x['win'] for x in per):.1f} | {statistics.mean(x['long_bps'] for x in per):.1f} | "
                 f"{statistics.mean(x['short_bps'] for x in per if not math.isnan(x['short_bps'])) if any(not math.isnan(x['short_bps']) for x in per) else float('nan'):.1f} |")
    L.append("")
    L.append("Exit reasons and per-stock concentration for the headline configs:\n")
    for name in ("st|dst|both|trail", "fib|dst|both|r0.618|sswing|trail"):
        tr = results[name]
        reasons = {}
        by_sym = {}
        for t in tr:
            net = trade_net(t, args.slippage)[0]
            reasons[t.reason] = reasons.get(t.reason, 0) + 1
            by_sym[t.sym] = by_sym.get(t.sym, 0.0) + net
        tot = sum(by_sym.values())
        top = sorted(by_sym.items(), key=lambda x: -x[1])[:5]
        L.append(f"- `{name}`: exits {dict(sorted(reasons.items()))}; top-5 stocks {rs(sum(v for _, v in top))} of {rs(tot)} "
                 f"({', '.join(f'{s} {rs(v)}' for s, v in top)}).")
    (out / f"{base}_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {out / (base + '_summary.md')}")


if __name__ == "__main__":
    sys.exit(main())
