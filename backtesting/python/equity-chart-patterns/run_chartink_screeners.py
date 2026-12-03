#!/usr/bin/env python3
"""Chartink's public bullish daily screeners + the monthly uptrend filter, on F&O stocks.

The 28 screeners are the daily, long-side scans from chartink.com/screeners (admin
lists: bullish, crossovers, range breakouts, candlesticks, top loved), transcribed
from each scan's atlas_query on 28 Nov 2026. Absolute price/volume floors
(close > 50, volume > 100000, ...) are dropped: they are liquidity filters, every F&O
stock passes them today, and on split-adjusted history they would wrongly cut old bars.
Fundamental, intraday, bearish and non-directional scans (doji, plain NR7) are out.

Metric: net bps per trade at equal rupee size (mean R is distorted by near-zero stops).
Per screener, evaluated at the daily close of the signal day i:
  signals    first scan hit after 10 sessions without one (one trade per episode)
  trend      none | ath3 (ATH monthly close in the last 3 completed months)
             | near10 (last completed monthly close within 10% of the ATH)
  entry      next session's open (skipped if at/below the stop)
  stop       low  = signal-day low
             atr  = signal-day low - 1 x ATR(14)
  exit       R3 / R4 (60-session time exit) | trailP (stop ratchets to each new
             3-bar swing low, 250-session cap)
Weekly/monthly indicators use the forming bar with today's close (what the scanner
sees at the close). Ichimoku cloud at bar i is the one plotted there (spans computed
26 bars earlier). Costs: cash delivery + 5 bps slippage per side (~37 bps round trip).
Control: each trade replayed at a random open on the same stock in the same monthly
trend state, same stop %, same exit (3 seeds). Halves: entries before / from --split-date.
Book: 1% risk of closed-trade equity per trade, no leverage, Rs 10L start.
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


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", type=Path, default=ROOT / "equity" / "data_max")
    ap.add_argument("--lots-file", type=Path, default=ROOT / "equity" / "fo_lot_sizes.csv", help="stock universe")
    ap.add_argument("--results-dir", type=Path, default=ROOT / "backtesting" / "results" / "equity-chart-patterns")
    ap.add_argument("--start-date", default="2012-01-01")
    ap.add_argument("--end-date", default="2026-11-26")
    ap.add_argument("--split-date", default="2019-07-01", help="first half / second half boundary")
    ap.add_argument("--recent-date", default="2024-11-27")
    ap.add_argument("--capital", type=float, default=1_000_000.0)
    ap.add_argument("--risk", type=float, default=0.01)
    ap.add_argument("--max-position", type=float, default=0.20, help="cap per position, share of equity")
    ap.add_argument("--max-hold", type=int, default=60)
    ap.add_argument("--trail-max-hold", type=int, default=250)
    ap.add_argument("--break-pct", type=float, default=0.25)
    ap.add_argument("--stock-slippage", type=float, default=0.0005)
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--screeners", nargs="*", default=None, help="subset of screener names")
    ap.add_argument("--tag", default="chartink_screeners")
    return ap.parse_args()


# ------------------------------------------------------------------ indicators (lists, None during warm-up)
def sma(x, n):
    out, s = [None] * len(x), 0.0
    for i, v in enumerate(x):
        s += v
        if i >= n:
            s -= x[i - n]
        if i >= n - 1:
            out[i] = s / n
    return out


def ema(x, n):
    out = [None] * len(x)
    if len(x) < n:
        return out
    e = sum(x[:n]) / n
    out[n - 1] = e
    k = 2 / (n + 1)
    for i in range(n, len(x)):
        e += k * (x[i] - e)
        out[i] = e
    return out


def ema_opt(x, n):
    """EMA over a list that starts with Nones."""
    first = next((i for i, v in enumerate(x) if v is not None), None)
    out = [None] * len(x)
    if first is None:
        return out
    out[first:] = ema(x[first:], n)
    return out


def wma(x, n):
    out = [None] * len(x)
    den = n * (n + 1) / 2
    for i in range(n - 1, len(x)):
        out[i] = sum(x[i - n + 1 + k] * (k + 1) for k in range(n)) / den
    return out


def rsi(c, n=14):
    out = [None] * len(c)
    ag = al = None
    g0 = l0 = 0.0
    for i in range(1, len(c)):
        ch = c[i] - c[i - 1]
        g, ls = max(ch, 0.0), max(-ch, 0.0)
        if i < n:
            g0 += g; l0 += ls
            continue
        if ag is None:
            ag, al = (g0 + g) / n, (l0 + ls) / n
        else:
            ag, al = (ag * (n - 1) + g) / n, (al * (n - 1) + ls) / n
        out[i] = 100.0 if al == 0 else 100 - 100 / (1 + ag / al)
    return out


def true_range(h, l, c):
    return [h[0] - l[0]] + [max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1])) for i in range(1, len(c))]


def wilder(x, n):
    out = [None] * len(x)
    if len(x) < n:
        return out
    a = sum(x[:n]) / n
    out[n - 1] = a
    for i in range(n, len(x)):
        a = (a * (n - 1) + x[i]) / n
        out[i] = a
    return out


def adx(h, l, c, n=14):
    N = len(c)
    pdm, mdm = [0.0] * N, [0.0] * N
    for i in range(1, N):
        up, dn = h[i] - h[i - 1], l[i - 1] - l[i]
        pdm[i] = up if up > dn and up > 0 else 0.0
        mdm[i] = dn if dn > up and dn > 0 else 0.0
    tr = true_range(h, l, c)
    atr_, sp, sm = wilder(tr, n), wilder(pdm, n), wilder(mdm, n)
    dip, dim, dx = [None] * N, [None] * N, [None] * N
    for i in range(N):
        if atr_[i]:
            dip[i], dim[i] = 100 * sp[i] / atr_[i], 100 * sm[i] / atr_[i]
            s = dip[i] + dim[i]
            dx[i] = 100 * abs(dip[i] - dim[i]) / s if s else 0.0
    first = next((i for i, v in enumerate(dx) if v is not None), None)
    ad = [None] * N
    if first is not None:
        ad[first:] = wilder(dx[first:], n)
    return dip, dim, ad


def macd(c, f=12, s=26, g=9):
    ef, es = ema(c, f), ema(c, s)
    line = [None if a is None or b is None else a - b for a, b in zip(ef, es)]
    return line, ema_opt(line, g)


def cci(h, l, c, n):
    tp = [(a + b + d) / 3 for a, b, d in zip(h, l, c)]
    out = [None] * len(c)
    for i in range(n - 1, len(c)):
        w = tp[i - n + 1:i + 1]
        m = sum(w) / n
        md = sum(abs(x - m) for x in w) / n
        out[i] = (tp[i] - m) / (0.015 * md) if md else 0.0
    return out


def supertrend(h, l, c, n, m):
    at = wilder(true_range(h, l, c), n)
    N = len(c)
    st = [None] * N
    fu = fl = None
    up_trend = True
    for i in range(N):
        if at[i] is None:
            continue
        mid = (h[i] + l[i]) / 2
        bu, bl = mid + m * at[i], mid - m * at[i]
        if fu is None:
            fu, fl = bu, bl
        else:
            fu = bu if bu < fu or c[i - 1] > fu else fu
            fl = bl if bl > fl or c[i - 1] < fl else fl
        if up_trend and c[i] < fl:
            up_trend = False
        elif not up_trend and c[i] > fu:
            up_trend = True
        st[i] = fl if up_trend else fu
    return st


def ichimoku_cloud(h, l, a=9, b=26, d=52):
    N = len(h)

    def mid(n, i):
        return (max(h[i - n + 1:i + 1]) + min(l[i - n + 1:i + 1])) / 2

    spa, spb = [None] * N, [None] * N
    for i in range(N):
        j = i - b                    # the spans plotted at i were computed at i - 26
        if j >= d - 1:
            spa[i] = (mid(a, j) + mid(b, j)) / 2
            spb[i] = mid(d, j)
    return spa, spb


def htf(day, o, c, key, n_rsi=14):
    """Forming higher-timeframe bar to date. Returns per day: open of the period, RSI to
    date, RSI of completed periods (list per day: [1 ago, 2 ago, 3 ago]), MACD line/signal to date."""
    N = len(c)
    per_open, rsi_now, rsi_prev, mline, msig = [None] * N, [None] * N, [None] * N, [None] * N, [None] * N
    closes = []                 # completed period closes
    rsis = []                   # RSI of each completed period
    ag = al = None
    g0 = l0 = 0.0
    e12 = e26 = sig = None
    nmacd = 0
    cur_key, cur_open = None, None
    k12, k26, k9 = 2 / 13, 2 / 27, 2 / 10
    for i in range(N):
        kk = key(day[i])
        if kk != cur_key:
            if cur_key is not None:
                pc = c[i - 1]
                # complete the period: RSI state
                if closes:
                    ch = pc - closes[-1]
                    g, ls = max(ch, 0.0), max(-ch, 0.0)
                    if len(closes) < n_rsi:
                        g0 += g; l0 += ls
                    elif ag is None:
                        ag, al = (g0 + g) / n_rsi, (l0 + ls) / n_rsi
                    else:
                        ag, al = (ag * (n_rsi - 1) + g) / n_rsi, (al * (n_rsi - 1) + ls) / n_rsi
                rsis.append(None if ag is None else (100.0 if al == 0 else 100 - 100 / (1 + ag / al)))
                closes.append(pc)
                # MACD state (EMAs seeded with the first close)
                e12 = pc if e12 is None else e12 + k12 * (pc - e12)
                e26 = pc if e26 is None else e26 + k26 * (pc - e26)
                nmacd += 1
                ml = e12 - e26
                sig = ml if sig is None else sig + k9 * (ml - sig)
            cur_key, cur_open = kk, o[i]
        per_open[i] = cur_open
        x = c[i]
        if ag is not None and closes:
            ch = x - closes[-1]
            g, ls = max(ch, 0.0), max(-ch, 0.0)
            pag, pal = (ag * (n_rsi - 1) + g) / n_rsi, (al * (n_rsi - 1) + ls) / n_rsi
            rsi_now[i] = 100.0 if pal == 0 else 100 - 100 / (1 + pag / pal)
        rsi_prev[i] = rsis[-3:][::-1] if len(rsis) >= 3 else None
        if e12 is not None and nmacd >= 35:
            t12, t26 = e12 + k12 * (x - e12), e26 + k26 * (x - e26)
            ml = t12 - t26
            mline[i], msig[i] = ml, sig + k9 * (ml - sig)
    return per_open, rsi_now, rsi_prev, mline, msig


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


def per_segment(s, fn):
    """Apply fn(slice_dict) -> dict of lists per segment, concatenated."""
    starts = [0] + [i for i in range(1, len(s.c)) if s.seg[i] != s.seg[i - 1]] + [len(s.c)]
    out = {}
    for a, b in zip(starts[:-1], starts[1:]):
        part = fn(s.day[a:b], s.o[a:b], s.h[a:b], s.l[a:b], s.c[a:b], s.v[a:b])
        for k, lst in part.items():
            out.setdefault(k, []).extend(lst)
    return out


def indicators(day, o, h, l, c, v):
    X = {}
    for n in (3, 5, 12, 13, 14, 20, 24, 26, 200):
        X[f"ema{n}"] = ema(c, n)
    for n in (10, 20, 40, 50, 60, 200):
        X[f"sma{n}"] = sma(c, n)
    X["wma10"] = wma(c, 10)
    for n in (5, 10, 20, 50):
        X[f"vsma{n}"] = sma(v, n)
    X["smah20"], X["smal20"], X["smah50"], X["smal50"] = sma(h, 20), sma(l, 20), sma(h, 50), sma(l, 50)
    X["rsi14"], X["rsi7"] = rsi(c, 14), rsi(c, 7)
    X["dip14"], X["dim14"], X["adx14"] = adx(h, l, c, 14)
    X["adx24"] = adx(h, l, c, 24)[2]
    X["macd"], X["macds"] = macd(c)
    X["cci34"] = cci(h, l, c, 34)
    X["st73"], X["st103"], X["st112"] = supertrend(h, l, c, 7, 3), supertrend(h, l, c, 10, 3), supertrend(h, l, c, 11, 2)
    X["spa"], X["spb"] = ichimoku_cloud(h, l)
    X["atr14"] = wilder(true_range(h, l, c), 14)
    wk = lambda d: dt.date.fromisoformat(d).isocalendar()[:2]
    X["w_open"], _, _, X["w_macd"], X["w_macds"] = htf(day, o, c, wk)
    X["m_open"], X["m_rsi"], X["m_rsi_prev"], X["m_macd"], X["m_macds"] = htf(day, o, c, lambda d: d[:7])
    return X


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
    s.X = per_segment(s, indicators)
    piv, last = [None] * n, None
    for i in range(n):
        if i > 0 and seg[i] != seg[i - 1]:
            last = None
        j = i - 3
        if j >= 3 and seg[j - 3] == seg[i] and l[j] < min(l[j - 3:j]) and l[j] <= min(l[j + 1:i + 1]):
            last = l[j]
        piv[i] = last
    s.piv = piv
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
    return s


# ------------------------------------------------------------------ screeners: fn(s, i) -> bool, i has >= LB bars of same segment
def screeners():
    def g(s, k, i):
        return s.X[k][i]

    def cross_up(s, i, a, b):
        """series a crosses above series b at bar i (a, b: names or 'c')."""
        A = s.c if a == "c" else s.X[a]
        B = s.c if b == "c" else s.X[b]
        if None in (A[i], B[i], A[i - 1], B[i - 1]):
            return False
        return A[i] > B[i] and A[i - 1] <= B[i - 1]

    def nn(*xs):
        return all(x is not None for x in xs)

    def short_term_breakouts(s, i):
        c = s.c
        return max(c[i - 4:i + 1]) > 1.05 * max(c[i - 124:i - 4]) and s.v[i] > g(s, "vsma5", i) and c[i] > c[i - 1]

    def potential_breakouts(s, i):
        h = s.h
        return (s.c[i] * 1.05 > max(h[i - 199:i + 1]) and max(h[i - 29:i + 1]) <= max(h[i - 37:i - 29])
                and nn(g(s, "vsma50", i)) and s.v[i] > g(s, "vsma50", i))

    def bullish_momentum(s, i):
        X = s.X
        if not nn(X["vsma20"][i], X["sma50"][i], X["rsi14"][i]):
            return False
        return (s.v[i] > X["vsma20"][i] and X["sma20"][i] > X["sma50"][i] and X["rsi14"][i] > 50
                and s.c[i] > X["sma50"][i] and s.c[i] > s.h[i - 1])

    def strong_stocks(s, i):
        c = s.c
        return all(c[i - k] > c[i - k - 1] for k in range(5))

    def bullish_engulfing(s, i):
        o, c, h, l = s.o, s.c, s.h, s.l
        return c[i - 1] < o[i - 1] and c[i] > o[i] and o[i] < c[i - 1] and c[i] > o[i - 1] and h[i] > h[i - 1] and l[i] < l[i - 1]

    def bullish_engulf_pullback(s, i):
        o, c = s.o, s.c
        e20 = g(s, "ema20", i)
        return (nn(e20) and o[i] < c[i] and o[i - 1] > c[i - 1] and o[i] < c[i - 1] and c[i] > o[i - 1]
                and max(c[i - 5:i]) < e20 and g(s, "vsma5", i) < s.v[i])

    def btst_engulfing(s, i):
        o, c = s.o, s.c
        return o[i] < o[i - 1] and c[i] > c[i - 1] and o[i] < c[i - 1] and c[i] > o[i - 1] and o[i - 1] > c[i - 1] and o[i] < c[i]

    def morning_star(s, i):
        o, c, v = s.o, s.c, s.v
        return (o[i] < c[i] and o[i - 1] < o[i] and c[i - 1] < o[i] and o[i - 1] < c[i - 2] and c[i - 1] < c[i - 2]
                and o[i - 2] > c[i - 2] and c[i - 2] < c[i - 3] and o[i - 3] > c[i - 3] and o[i - 1] < c[i - 1] and v[i] > v[i - 1])

    def bullish_harami(s, i):
        o, c = s.o, s.c
        return (c[i] > o[i] and o[i - 1] > c[i - 1] and o[i - 1] > c[i] and o[i] > c[i - 1] and c[i] - o[i] >= 0.005 * c[i]
                and o[i - 5] - c[i - 1] >= 0.05 * o[i - 5] and g(s, "vsma10", i) <= s.v[i])

    def bullish_pin_bar(s, i):
        o, h, l, c = s.o[i], s.h[i], s.l[i], s.c[i]
        s200 = g(s, "sma200", i)
        return (nn(s200) and (h - l) > 6 * (o - c) and (o - l) / (0.001 + h - l) > 0.6 and (c - l) / (0.001 + h - l) > 0.6
                and l < s.l[i - 1] and c > s200)

    def tss_momentum(s, i):
        X, c, v = s.X, s.c, s.v
        if not nn(X["sma200"][i], X["rsi14"][i], X["rsi14"][i - 1]):
            return False
        return (c[i] > X["ema3"][i] and c[i] - c[i - 10] < 0 and c[i] - c[i - 10] > c[i - 1] - s.l[i - 11]
                and v[i] > X["vsma10"][i] and X["rsi14"][i] * v[i] > X["rsi14"][i - 1] * v[i - 1]
                and c[i] > s.h[i - 1] and c[i] > X["sma200"][i])

    def ma_bullish_strong(s, i):
        X, c = s.X, s.c
        need = ("ema5", "sma20", "wma10", "dip14", "dim14", "adx14", "macd", "macds", "sma50", "rsi14", "sma40")
        if not nn(*(X[k][i] for k in need)):
            return False
        return (X["ema5"][i] > X["sma20"][i] and X["wma10"][i] > X["sma20"][i] and X["dip14"][i] > 20 and X["adx14"][i] > 20
                and X["macd"][i] > 0 and c[i] > c[i - 1] and c[i] > X["sma50"][i] and X["dip14"][i] > X["dim14"][i]
                and X["rsi14"][i] > 50 and X["macd"][i] > X["macds"][i] and c[i] > c[i - 2] and X["sma20"][i] > X["sma40"][i])

    def four_ma_cross(s, i):
        return (cross_up(s, i, "c", "smah20") and cross_up(s, i, "c", "smal20") and cross_up(s, i, "c", "smah50")
                and cross_up(s, i, "c", "smal50") and nn(g(s, "rsi7", i), g(s, "rsi7", i - 1))
                and g(s, "rsi7", i) > 50 and g(s, "rsi7", i - 1) <= 50)

    def technical_indicators(s, i):
        X = s.X
        if not nn(X["rsi14"][i], X["cci34"][i], X["adx24"][i], X["dip14"][i]):
            return False
        return (cross_up(s, i, "ema12", "ema24") and X["rsi14"][i] > 48 and X["cci34"][i] > 72 and X["adx24"][i] > 15
                and X["dip14"][i] >= X["dim14"][i] and s.v[i] * 2 >= s.v[i - 1])

    def supertrend_breakout(s, i):
        X, c = s.X, s.c
        if not nn(X["st73"][i], X["st73"][i - 1], X["st103"][i], X["st112"][i], X["rsi14"][i], X["rsi14"][i - 1]):
            return False
        return (X["st73"][i] < c[i] and X["st73"][i - 1] >= c[i - 1] and X["st103"][i] < c[i] and X["st112"][i] < c[i]
                and X["rsi14"][i] > 50 and X["rsi14"][i - 1] <= 50)

    def ichimoku_cloud_cross(s, i):
        A, B, c = s.X["spa"], s.X["spb"], s.c
        if not nn(A[i], A[i - 1]):
            return False
        return c[i] > max(A[i], B[i]) and c[i - 1] <= max(A[i - 1], B[i - 1]) and A[i] > B[i]

    def ema_5_13_26(s, i):
        j = i - 2
        return cross_up(s, j, "c", "ema5") and cross_up(s, j, "c", "ema13") and cross_up(s, j, "c", "ema26")

    def ema200_cross(s, i):
        return cross_up(s, i, "c", "ema200")

    def sma200_cross_vol(s, i):
        X = s.X
        return (cross_up(s, i, "c", "sma200") and nn(X["vsma10"][i], X["macds"][i]) and s.v[i] > 2 * X["vsma10"][i]
                and X["macd"][i] > X["macds"][i] and s.o[i] == s.l[i])

    def nr7_uptrend(s, i):
        X, h, l = s.X, s.h, s.l
        r1 = h[i - 1] - l[i - 1]
        return (all(r1 < h[i - k] - l[i - k] for k in range(2, 8)) and nn(X["sma200"][i])
                and X["sma10"][i] > X["sma50"][i] > X["sma200"][i])

    def _wide_range_up(s, i, slow):
        X, o, h, l, c = s.X, s.o, s.h, s.l, s.c
        r = h[i] - l[i]
        a, b, d = slow
        if not nn(X[d][i]):
            return False
        return (all(r > h[i - k] - l[i - k] for k in range(1, 8)) and c[i] > o[i] and c[i] > c[i - 1]
                and c[i] > X["w_open"][i] and c[i] > X["m_open"][i] and X[a][i] > X[b][i] > X[d][i])

    def wide_range_20_40_60(s, i):
        return _wide_range_up(s, i, ("sma20", "sma40", "sma60"))

    def wide_range_20_50_200(s, i):
        return _wide_range_up(s, i, ("sma20", "sma50", "sma200"))

    def macd_3tf(s, i):
        X = s.X
        if not nn(X["macds"][i], X["w_macds"][i], X["m_macds"][i]):
            return False
        return X["macd"][i] > X["macds"][i] and X["w_macd"][i] > X["w_macds"][i] and X["m_macd"][i] > X["m_macds"][i]

    def monthly_rsi_50(s, i):
        now, prev = s.X["m_rsi"][i], s.X["m_rsi_prev"][i]
        if now is None or prev is None or None in prev:
            return False
        return now > 50 and prev[0] < 50 and prev[1] < 50 and prev[2] < 50

    def rsi_divergence(s, i):
        X, h = s.X, s.h
        r = X["rsi14"]
        if not nn(r[i - 2], X["macds"][i]):
            return False
        return (r[i] > r[i - 1] > r[i - 2] and h[i] < h[i - 1] < h[i - 2] and X["macds"][i] > 0 and X["macd"][i] > X["macds"][i])

    def rsi_oversold_exit(s, i):
        r = s.X["rsi14"]
        return nn(r[i], r[i - 1]) and r[i] > 30 and r[i - 1] <= 30

    def golden_reclaim(s, i):
        X, c, h = s.X, s.c, s.h
        s200, s50 = X["sma200"], X["sma50"]
        if not nn(s200[i - 9], X["vsma50"][i]) or s.v[i] <= X["vsma50"][i]:
            return False
        if max(h[i - 29:i + 1]) > max(h[i - 229:i - 29]):
            return False
        return any(c[i - k] > s200[i - k] and c[i - k - 1] <= s200[i - k - 1] and s50[i - k] < s200[i - k] for k in range(9))

    def ohol_long(s, i):
        return s.o[i] == s.l[i] and s.c[i] >= s.h[i - 1]

    return {
        "short_term_breakouts": short_term_breakouts, "potential_breakouts": potential_breakouts,
        "bullish_momentum": bullish_momentum, "strong_stocks": strong_stocks, "bullish_engulfing": bullish_engulfing,
        "bullish_engulf_pullback": bullish_engulf_pullback, "btst_engulfing": btst_engulfing, "morning_star": morning_star,
        "bullish_harami": bullish_harami, "bullish_pin_bar": bullish_pin_bar, "tss_momentum": tss_momentum,
        "ma_bullish_strong": ma_bullish_strong, "four_ma_cross": four_ma_cross, "technical_indicators": technical_indicators,
        "supertrend_breakout": supertrend_breakout, "ichimoku_cloud_cross": ichimoku_cloud_cross, "ema_5_13_26": ema_5_13_26,
        "ema200_cross": ema200_cross, "sma200_cross_vol": sma200_cross_vol, "nr7_uptrend": nr7_uptrend,
        "wide_range_20_40_60": wide_range_20_40_60, "wide_range_20_50_200": wide_range_20_50_200, "macd_3tf": macd_3tf,
        "monthly_rsi_50": monthly_rsi_50, "rsi_divergence": rsi_divergence, "rsi_oversold_exit": rsi_oversold_exit,
        "golden_reclaim": golden_reclaim, "ohol_long": ohol_long,
    }


SLUG = {
    "short_term_breakouts": "short-term-breakouts", "potential_breakouts": "potential-breakouts",
    "bullish_momentum": "bullish-momentum-stocks", "strong_stocks": "strong-stocks",
    "bullish_engulfing": "bullish-engulfing-pattern-1", "bullish_engulf_pullback": "bullish-engulf-3",
    "btst_engulfing": "testing-btst-bullish-engulfing", "morning_star": "morning-star-bullish-pattern",
    "bullish_harami": "bullish-harami-11", "bullish_pin_bar": "bullish-pin-bar", "tss_momentum": "tss-momentum-long",
    "ma_bullish_strong": "moving-average-bullish-strong-buy", "four_ma_cross": "4-moving-average-crossover",
    "technical_indicators": "abc-4", "supertrend_breakout": "copy-supertrend-positive-breakout-1652",
    "ichimoku_cloud_cross": "ichimoku-uptrend-cloud-crossover", "ema_5_13_26": "ema-crossover-5-13-26-scan",
    "ema200_cross": "stocks-above-200-ema", "sma200_cross_vol": "copy-200-sma-crossover-135",
    "nr7_uptrend": "copy-nr7-fut-6", "wide_range_20_40_60": "tn-nr7-9-30-buy-scan",
    "wide_range_20_50_200": "copy-nks-best-buy-stocks-for-intraday-2", "macd_3tf": "macd-and-ema-12-26-crossover",
    "monthly_rsi_50": "monthly-rsi-above-50", "rsi_divergence": "abhishek-bullish-rsi-divergence",
    "rsi_oversold_exit": "rsi-overbought-or-oversold-scan", "golden_reclaim": "futures-crossover", "ohol_long": "ohol-prb",
}
LB = 240     # bars of same-segment history a screener may look back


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
    stop0 = stop
    target = fill + float(ex[1:]) * (fill - stop) if ex.startswith("R") else None
    cap = a.max_hold if target is not None else a.trail_max_hold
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
        if ex == "trailP" and s.piv[i] is not None:
            stop = max(stop, s.piv[i])
    return n - 1, s.c[n - 1], "data_end"


def cost_frac(entry, exit_px, a):
    notional = 100000.0
    q = notional / entry
    buy, sell = entry * (1 + a.stock_slippage) * q, exit_px * (1 - a.stock_slippage) * q
    exch = 0.0000297 * (buy + sell); sebi = 0.000001 * (buy + sell)
    cost = 40 + exch + sebi + 0.001 * (buy + sell) + 0.00015 * buy + 0.18 * (40 + exch + sebi + 15.34) + 15.34
    return (sell - buy - cost) / notional


def first_hits(hits):
    out, last = [], -10**9
    for i in hits:
        if i - last > 10:
            out.append(i)
        last = i
    return out


def simulate(s, sig, stop_kind, ex, a):
    sig = set(sig)
    trades = []
    i, n = 1, len(s.c)
    while i < n:
        j = i - 1
        if j in sig and s.day[i] >= a.start_date and s.seg[i] == s.seg[j]:
            at = s.X["atr14"][j]
            stop = s.l[j] - (at if stop_kind == "atr" and at else 0.0)
            fill = s.o[i]
            if fill > stop:
                ei, px, why = run_trade(s, i, fill, stop, ex, a)
                t = T(s.sym, s.day[j], s.day[i], fill, stop, s.day[ei], px, why, ei - i + 1)
                t.net_ret = cost_frac(fill, px, a)
                trades.append(t)
                i = ei + 1
                continue
        i += 1
    return trades


def control(s, trades, state, ex, a, rng, idx_cache):
    key = id(state)
    if key not in idx_cache:
        idx_cache[key] = [i for i in range(1, len(s.c) - 1) if state[i - 1] and s.seg[i] == s.seg[i - 1]
                          and s.day[i] >= a.start_date]
    idx = idx_cache[key]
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


def book(trades, a):
    evs = []
    for k, t in enumerate(trades):
        evs.append((t.entry_day, 1, k))
        evs.append((t.exit_day, 2 if t.exit_day == t.entry_day else 0, k))
    evs.sort(key=lambda e: (e[0], e[1], e[2]))
    eq = peak = a.capital
    mdd = mdd_rs = 0.0
    open_notional, open_ = 0.0, {}
    for d, kind, k in evs:
        t = trades[k]
        if kind == 1:
            if any(trades[j].sym == t.sym for j in open_):
                continue
            want = a.risk * eq / ((t.entry - t.stop0) / t.entry)
            free = eq - open_notional
            if free < 0.1 * want:
                continue
            notional = min(want, free, a.max_position * eq)
            open_[k] = notional
            open_notional += notional
        elif k in open_:
            notional = open_.pop(k)
            open_notional -= notional
            eq += notional * t.net_ret
            peak = max(peak, eq)
            mdd = max(mdd, (peak - eq) / peak)
            mdd_rs = max(mdd_rs, peak - eq)
    yrs = (dt.date.fromisoformat(a.end_date) - dt.date.fromisoformat(a.start_date)).days / 365.25
    cagr = ((eq / a.capital) ** (1 / yrs) - 1) * 100 if eq > 0 else -100.0
    return {"final": eq, "cagr": cagr, "mdd": mdd * 100, "mdd_rs": mdd_rs}


def mean_r(ts):
    """Mean net return per trade in bps of notional (equal rupee size). Mean R is not used:
    signal-day-low stops can be 0.01% wide, and one such trade scores +2,000R."""
    return statistics.mean(t.net_ret for t in ts) * 1e4 if ts else float("nan")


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
    print(f"{len(stocks)} stocks loaded; skipped {len(skipped)}")

    SC = screeners()
    names = a.screeners or list(SC)
    hits = {}
    for name in names:
        fn = SC[name]
        tot = 0
        for s in stocks:
            hs = [i for i in range(LB, len(s.c) - 1) if s.seg[i - LB] == s.seg[i] and fn(s, i)]
            hits[(name, s.sym)] = first_hits(hs)
            tot += sum(1 for i in hits[(name, s.sym)] if s.day[i] >= a.start_date)
        hits[name] = tot
        print(f"scan {name:24}: {tot:6} first hits")

    trends, stops, exits = ["none", "ath3", "near10"], ["low", "atr"], ["R3", "R4", "trailP"]
    rows, keep = [], {}
    idx_cache = {}
    for name in names:
        for tr in trends:
            for sk in stops:
                for ex in exits:
                    allt, ctrl = [], []
                    for s in stocks:
                        sig = [i for i in hits[(name, s.sym)] if s.trend[tr][i]]
                        tt = simulate(s, sig, sk, ex, a)
                        allt += tt
                        for k in range(a.seeds if tt else 0):
                            ctrl += control(s, tt, s.trend[tr], ex, a, random.Random(f"{s.sym}|{k}|{name}|{tr}|{sk}|{ex}"),
                                            idx_cache)
                    if tr == "near10":
                        keep[(name, sk, ex)] = allt
                    h1 = [t for t in allt if t.entry_day < a.split_date]
                    h2 = [t for t in allt if t.entry_day >= a.split_date]
                    c1 = [t for t in ctrl if t.entry_day < a.split_date]
                    c2 = [t for t in ctrl if t.entry_day >= a.split_date]
                    rr = [t for t in allt if t.entry_day >= a.recent_date]
                    R = [t.net_ret * 1e4 for t in allt]
                    sd = statistics.stdev(R) if len(R) > 1 else 0.0
                    row = {"name": name, "tr": tr, "sk": sk, "ex": ex, "n": len(allt),
                           "win": (sum(x > 0 for x in R) / len(R) * 100) if R else float("nan"),
                           "r": mean_r(allt), "t": (statistics.mean(R) / (sd / math.sqrt(len(R)))) if sd else float("nan"),
                           "ctrl": mean_r(ctrl), "n1": len(h1), "r1": mean_r(h1), "c1": mean_r(c1),
                           "n2": len(h2), "r2": mean_r(h2), "c2": mean_r(c2), "rn": len(rr), "rr": mean_r(rr),
                           "stop": statistics.median((t.entry - t.stop0) / t.entry * 100 for t in allt) if allt else float("nan"),
                           "bars": statistics.median(t.bars for t in allt) if allt else float("nan")}
                    row["book"] = book(sorted(allt, key=lambda t: t.entry_day), a) if allt else None
                    rows.append(row)
        best = max((r for r in rows if r["name"] == name and r["n"] >= 30), key=lambda r: r["r"] - r["ctrl"], default=None)
        if best:
            print(f"{name:24} best vs ctrl: {best['tr']}/{best['sk']}/{best['ex']} n {best['n']} bps {fmt(best['r'], 0)} "
                  f"ctrl {fmt(best['ctrl'], 0)} | H1 {fmt(best['r1'], 0)} vs {fmt(best['c1'], 0)} | H2 {fmt(best['r2'], 0)} vs {fmt(best['c2'], 0)}")

    tag = a.tag
    cols = ["screener", "chartink_slug", "trend", "stop", "exit", "trades", "win_pct", "net_bps", "t_stat", "ctrl_net_bps",
            "edge_bps", "h1_n", "h1_bps", "h1_ctrl_bps", "h2_n", "h2_bps", "h2_ctrl_bps", "recent_n", "recent_bps", "median_stop_pct",
            "median_bars", "book_final", "book_cagr", "book_mdd_pct", "book_mdd_rs"]
    with (a.results_dir / f"{tag}_grid.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            b = r["book"] or {"final": a.capital, "cagr": 0.0, "mdd": 0.0, "mdd_rs": 0.0}
            w.writerow([r["name"], SLUG[r["name"]], r["tr"], r["sk"], r["ex"], r["n"], fmt(r["win"], 1), fmt(r["r"], 1),
                        fmt(r["t"]), fmt(r["ctrl"], 1), fmt(r["r"] - r["ctrl"], 1), r["n1"], fmt(r["r1"], 1), fmt(r["c1"], 1),
                        r["n2"], fmt(r["r2"], 1), fmt(r["c2"], 1), r["rn"], fmt(r["rr"], 1), fmt(r["stop"]), r["bars"],
                        f"{b['final']:.0f}", f"{b['cagr']:.2f}", f"{b['mdd']:.1f}", f"{b['mdd_rs']:.0f}"])

    with (a.results_dir / f"{tag}_trades.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["screener", "trend", "stop_kind", "exit", "symbol", "signal_day", "entry_day", "entry", "stop", "stop_pct",
                    "exit_day", "exit_px", "exit_reason", "bars", "net_ret_pct", "net_R", "status"])
        for (name, sk, ex), tt in keep.items():
            if ex != "R3":
                continue
            for t in sorted(tt, key=lambda t: t.entry_day):
                w.writerow([name, "near10", sk, ex, t.sym, t.sig_day, t.entry_day, f"{t.entry:.4f}", f"{t.stop0:.4f}",
                            f"{(t.entry - t.stop0) / t.entry * 100:.2f}", t.exit_day, f"{t.exit_px:.4f}", t.reason,
                            t.bars, f"{t.net_ret * 100:.3f}", f"{net_r(t):.3f}", "TRADED"])

    # summary
    L = ["# Chartink bullish daily screeners + monthly uptrend filter — F&O stocks, 2012–2026", ""]
    L.append(f"- {len(stocks)} of today's F&O stocks (yfinance daily, `equity/data_max/`), survivorship bias applies. "
             f"Skipped {len(skipped)}: " + ", ".join(f"{s} ({r})" for s, r in skipped) + ".")
    L.append(f"- {len(names)} screeners transcribed from chartink.com (slugs in the grid CSV). First hit per 10-session "
             "episode; entry next open; stop = signal-day low (`low`) or that low − 1 ATR(14) (`atr`); exits R3 / R4 "
             f"({a.max_hold}-session time exit) or trailP (3-bar swing-low trail, {a.trail_max_hold}-session cap).")
    L.append(f"- Net bps per trade (equal rupee size) after cash-delivery costs + {a.stock_slippage * 1e4:g} bps slippage per side. Control = random open "
             "entries, same stock, same monthly-trend state, same stop %, same exit. Edge = bps − control bps. Mean R is not reported: signal-day-low stops can be 0.01% wide and one trade then scores +2,000R.")
    L.append(f"- H1 = entries {a.start_date} to {a.split_date}, H2 = from {a.split_date}. Recent = from {a.recent_date}. "
             f"Book: {a.risk * 100:g}% risk per trade, max {a.max_position * 100:g}% of equity per position, Rs {a.capital:,.0f}, no leverage; DD in Rs on that book.")
    L.append("")
    L.append("## Scan hits (first hit per episode, all trends, since start)")
    L.append("")
    L.append("| Screener | Chartink slug | Hits |")
    L.append("|---|---|---:|")
    for name in names:
        L.append(f"| {name} | `{SLUG[name]}` | {hits[name]:,} |")

    def table(title, sel):
        L.extend(["", f"## {title}", "",
                  "| Screener | Trend | Stop | Exit | Trades | Win % | Net bps | t | Control bps | Edge bps | H1 bps / ctrl | H2 bps / ctrl | Recent n / bps | Stop % | Days | Book CAGR / DD % / DD Rs |",
                  "|---|---|---|---|---:|---:|---:|---:|---:|---:|---|---|---|---:|---:|---|"])
        for r in sel:
            b = r["book"]
            bk = f"{b['cagr']:.1f}% / {b['mdd']:.0f}% / {b['mdd_rs'] / 1e5:.2f}L" if b else "-"
            L.append(f"| {r['name']} | {r['tr']} | {r['sk']} | {r['ex']} | {r['n']:,} | {fmt(r['win'], 1)} | {fmt(r['r'], 0)} | "
                     f"{fmt(r['t'])} | {fmt(r['ctrl'], 0)} | {r['r'] - r['ctrl']:+.0f} | {fmt(r['r1'], 0)} / {fmt(r['c1'], 0)} | "
                     f"{fmt(r['r2'], 0)} / {fmt(r['c2'], 0)} | {r['rn']} / {fmt(r['rr'], 0)} | {fmt(r['stop'])} | {r['bars']} | {bk} |")

    std = [r for r in rows if r["tr"] == "near10" and r["sk"] == "atr" and r["ex"] == "R3"]
    table("Every screener at one fixed setting: near10 / atr stop / R3", sorted(std, key=lambda r: -(r["r"] - r["ctrl"])))
    std = [r for r in rows if r["tr"] == "none" and r["sk"] == "atr" and r["ex"] == "R3"]
    table("Same, without the trend filter: none / atr / R3", sorted(std, key=lambda r: -(r["r"] - r["ctrl"])))
    both = [r for r in rows if r["n1"] >= 30 and r["n2"] >= 30 and r["r1"] - r["c1"] > 0 and r["r2"] - r["c2"] > 0]
    table("Cells that beat the control in both halves (n >= 30 per half)", sorted(both, key=lambda r: -(r["r"] - r["ctrl"])))
    # how often does the trend filter help?
    L.extend(["", "## Does the monthly trend filter help?", ""])
    for tr in ("ath3", "near10"):
        better_r = better_edge = tot = 0
        for r in rows:
            if r["tr"] != tr or r["n"] < 30:
                continue
            base = next(x for x in rows if x["name"] == r["name"] and x["tr"] == "none" and x["sk"] == r["sk"] and x["ex"] == r["ex"])
            tot += 1
            better_r += r["r"] > base["r"]
            better_edge += (r["r"] - r["ctrl"]) > (base["r"] - base["ctrl"])
        L.append(f"- `{tr}` vs no filter, over {tot} screener × stop × exit cells: higher net bps in {better_r}, "
                 f"higher edge over its own control in {better_edge}.")
    pos = sum(1 for r in rows if r["n"] >= 30 and r["r"] > r["ctrl"])
    L.append(f"- Cells (n >= 30) beating their control: {pos} of {sum(1 for r in rows if r['n'] >= 30)}.")
    (a.results_dir / f"{tag}_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote", a.results_dir / f"{tag}_summary.md")


if __name__ == "__main__":
    main()
