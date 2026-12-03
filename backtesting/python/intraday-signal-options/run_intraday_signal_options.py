#!/usr/bin/env python3
"""
Intraday signal -> sell or buy ONE ATM option, every trading day, NIFTY and SENSEX.

Signals (all from the 5-minute spot file; a bar stamped T closes at T+5):
  three-candle     09:15, 09:20, 09:25 all the same colour, each body >= --body-min of its range,
                   each close beyond the previous close (Three White Soldiers / Three Black Crows).
                   Known at 09:30, so --entry-time must be >= 09:30.
  first-candle     the 09:15 candle, body >= --body-min of its range (skips dojis / hammers).
                   Known at 09:20.
  move-from-open   close of the 5m bar ending at --entry-time vs the 09:15 open of the same day;
                   |move| >= --move-threshold percent. Direction = sign of the move.
Days without a signal are not traded.

Trade (direction UP = green candle(s) / market above its open):
  --follow with      sell -> sell the ATM PE      buy -> buy the ATM CE
  --follow against   sell -> sell the ATM CE      buy -> buy the ATM PE
  (For move-from-open, 'against' is the midday REVERSAL idea; 'with' is continuation.)
  Contract: nearest weekly expiry on or after the trade date (0 DTE on expiry day).
  ATM from the spot open at the entry bar. Entry at the option's entry-minute open
  (fallback: latest earlier same-day close).
  --stop    adverse move as a fraction of premium: sell 0.5 = buy back at 1.5x; buy 0.2 = sell at 0.8x.
  --target  favourable move as a fraction of premium (0 = none): sell 0.4 = buy back at 0.6x; buy 0.4 = sell at 1.4x.
  Both are resting orders: a bar opening beyond fills at its open, a bar trading through fills at the level.
  When one minute touches both, the STOP is assumed first. Otherwise exit at --exit-time's open.
  Costs: --brokerage per order (2 orders), --slippage points per fill (2 fills).

Every day is simulated for BOTH sides, so the summary also reports the opposite side on the same
days and the 'trade this side every day' controls. Peak profit (best favourable excursion before
the exit bar) is recorded per trade for target studies.

Output (results dir, base name from the parameters or --tag):
  <tag>_trades.csv   one row per signal day x index (chosen side + opposite side P/L)
  <tag>_summary.md
"""
from __future__ import annotations

import argparse
import bisect
import csv
import datetime
import math
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

CFG = {
    "NIFTY": dict(spot="nifty/NIFTY50_INDEX_5m_last_7y.csv", opt="NiftyOptions_2020_2026/Options", step=50),
    "SENSEX": dict(spot="nifty/SENSEX_INDEX_5m_last_7y.csv", opt="SensexOptions_2024_2026/Options", step=100),
}
DEFAULT_ENTRY = {"three-candle": "09:30", "first-candle": "09:20", "move-from-open": "12:00"}
Bars = Dict[str, Tuple[float, float, float, float]]   # "HH:MM" -> (o, h, l, c)


def parse_args():
    root = Path(__file__).resolve().parents[3]
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--signal", choices=sorted(DEFAULT_ENTRY), required=True)
    p.add_argument("--action", choices=["sell", "buy"], default="sell")
    p.add_argument("--follow", choices=["with", "against"], default="with")
    p.add_argument("--entry-time", default=None, help="HH:MM on the 5-minute grid; default depends on --signal")
    p.add_argument("--exit-time", default="15:20")
    p.add_argument("--body-min", type=float, default=0.5, help="candle body / range, candle signals")
    p.add_argument("--close-in-top", type=float, default=None,
                   help="three-candle strict variant: wick beyond the close <= this fraction of range")
    p.add_argument("--move-threshold", type=float, default=0.2, help="percent, move-from-open")
    p.add_argument("--stop", type=float, default=0.5, help="adverse fraction of premium (see header)")
    p.add_argument("--target", type=float, default=0.0, help="favourable fraction of premium, 0 = none")
    p.add_argument("--index", choices=["NIFTY", "SENSEX", "BOTH"], default="BOTH")
    p.add_argument("--nifty-qty", type=int, default=65)
    p.add_argument("--sensex-qty", type=int, default=20)
    p.add_argument("--brokerage", type=float, default=25.0, help="Rs per order")
    p.add_argument("--slippage", type=float, default=0.5, help="points per fill")
    p.add_argument("--capital", type=float, default=250000.0)
    p.add_argument("--start-date", default="2020-01-01")
    p.add_argument("--end-date", default="2026-12-31")
    p.add_argument("--root", type=Path, default=root, help="repo root holding the data folders")
    p.add_argument("--results-dir", type=Path, default=root / "backtesting/results/intraday-signal-options")
    p.add_argument("--tag", default=None)
    a = p.parse_args()
    a.entry_time = a.entry_time or DEFAULT_ENTRY[a.signal]
    need = {"three-candle": "09:30", "first-candle": "09:20", "move-from-open": "09:20"}[a.signal]
    if a.entry_time < need:
        p.error(f"--entry-time {a.entry_time} is before the {a.signal} signal is known ({need})")
    if a.tag is None:
        sig = {"three-candle": f"three_candle_b{int(a.body_min * 100)}" + ("_strict" if a.close_in_top is not None else ""),
               "first-candle": f"first_candle_b{int(a.body_min * 100)}",
               "move-from-open": f"move_from_open_th{a.move_threshold:g}"}[a.signal]
        tgt = f"_tgt{int(round(a.target * 100))}" if a.target else ""
        a.tag = f"{sig}_{a.entry_time.replace(':', '')}_{a.follow}_{a.action}_sl{int(round(a.stop * 100))}{tgt}"
    return a


def hm_minus(hm: str, m: int) -> str:
    t = int(hm[:2]) * 60 + int(hm[3:]) - m
    return f"{t // 60:02d}:{t % 60:02d}"


def mins(hm: str) -> int:
    return int(hm[:2]) * 60 + int(hm[3:])


_cache: Dict[Path, Optional[Dict[str, Bars]]] = {}


def load_contract(path: Path) -> Optional[Dict[str, Bars]]:
    """date -> {HH:MM: (o,h,l,c)}; None if missing or header-only."""
    if path in _cache:
        return _cache[path]
    out = None
    if path.exists():
        d: Dict[str, Bars] = defaultdict(dict)
        with path.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                t = r["timestamp"]
                d[t[:10]][t[11:16]] = (float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"]))
        out = dict(d) or None
    _cache[path] = out
    return out


def candle_dir(c, body_min: float) -> Optional[str]:
    o, h, l, cl = c
    rng = h - l
    if rng <= 0 or cl == o or abs(cl - o) / rng < body_min:
        return None
    return "UP" if cl > o else "DOWN"


def three_candle_dir(cs, body_min: float, top: Optional[float]) -> Optional[str]:
    for sign, name in ((1, "UP"), (-1, "DOWN")):
        ok = True
        for i, (o, h, l, cl) in enumerate(cs):
            rng = h - l
            if rng <= 0 or sign * (cl - o) <= 0 or abs(cl - o) / rng < body_min:
                ok = False
                break
            if top is not None and ((h - cl) / rng if sign > 0 else (cl - l) / rng) > top:
                ok = False
                break
            if i and sign * (cl - cs[i - 1][3]) <= 0:
                ok = False
                break
        if ok:
            return name
    return None


def simulate(bars: Bars, d: int, stop_f: float, tgt_f: float, entry_hm: str, exit_hm: str) -> Optional[dict]:
    """d=+1 long, -1 short. Returns entry/exit prices, reason, times, and peak favourable excursion."""
    times = sorted(bars)
    pre = [t for t in times if t <= entry_hm]
    if not pre:
        return None
    e = bars[entry_hm][0] if entry_hm in bars else bars[pre[-1]][3]
    if e <= 0:
        return None
    stop = e * (1 - stop_f) if d > 0 else e * (1 + stop_f)
    tgt = None if not tgt_f else (e * (1 + tgt_f) if d > 0 else e * (1 - tgt_f))
    adverse = (lambda p: p <= stop) if d > 0 else (lambda p: p >= stop)
    favour = (lambda p: tgt is not None and p >= tgt) if d > 0 else (lambda p: tgt is not None and p <= tgt)
    peak, peak_t = 0.0, entry_hm
    for t in times:
        if t < entry_hm or t > exit_hm:
            continue
        o, h, l, c = bars[t]
        res = None
        if t == exit_hm:
            res = (o, "eod")
        elif adverse(o):
            res = (o, "sl")
        elif favour(o):
            res = (o, "tgt")
        elif adverse(l if d > 0 else h):
            res = (stop, "sl")
        elif favour(h if d > 0 else l):
            res = (tgt, "tgt")
        if res:
            return dict(entry=e, exit=res[0], why=res[1], exit_t=t, peak=peak, peak_t=peak_t)
        fav = (h - e) if d > 0 else (e - l)
        if fav > peak:
            peak, peak_t = fav, t
    last = [t for t in times if entry_hm <= t <= exit_hm]
    if not last:
        return None
    return dict(entry=e, exit=bars[last[-1]][3], why="last_bar", exit_t=last[-1], peak=peak, peak_t=peak_t)


def run(a) -> List[dict]:
    d = 1 if a.action == "buy" else -1
    rows = []
    for idx in (["NIFTY", "SENSEX"] if a.index == "BOTH" else [a.index]):
        cfg = CFG[idx]
        qty = a.nifty_qty if idx == "NIFTY" else a.sensex_qty
        od = a.root / cfg["opt"]
        folders = sorted(p.name for p in od.iterdir() if p.is_dir())
        spot: Dict[str, Bars] = defaultdict(dict)
        with (a.root / cfg["spot"]).open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                t = r["timestamp"]
                spot[t[:10]][t[11:16]] = (float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"]))
        days = [x for x in sorted(spot) if max(folders[0], a.start_date) <= x <= min(folders[-1], a.end_date)]
        sig_bar = hm_minus(a.entry_time, 5)
        n_days = 0
        for day in days:
            s = spot[day]
            need = {"three-candle": ["09:15", "09:20", "09:25"], "first-candle": ["09:15"],
                    "move-from-open": ["09:15", sig_bar]}[a.signal] + [a.entry_time]
            if not all(k in s for k in need):
                continue
            n_days += 1
            if a.signal == "three-candle":
                direction, info = three_candle_dir([s["09:15"], s["09:20"], s["09:25"]], a.body_min, a.close_in_top), ""
            elif a.signal == "first-candle":
                o, h, l, c = s["09:15"]
                direction = candle_dir(s["09:15"], a.body_min)
                info = f"{abs(c - o) / (h - l):.2f}" if h > l else ""
            else:
                move = (s[sig_bar][3] / s["09:15"][0] - 1) * 100
                direction = None if abs(move) < a.move_threshold else ("UP" if move > 0 else "DOWN")
                info = f"{move:.3f}"
            spot_e = s[a.entry_time][0]
            atm = int(round(spot_e / cfg["step"]) * cfg["step"])
            res, expiry = {}, None
            i = bisect.bisect_left(folders, day)
            for f in folders[i:i + 2]:
                suf = datetime.date.fromisoformat(f).strftime("%d_%b_%y").upper()
                got = {}
                for side in ("CE", "PE"):
                    b = load_contract(od / f / f"{idx}_{atm}_{side}_{suf}.csv")
                    if b and day in b:
                        r_ = simulate(b[day], d, a.stop, a.target, a.entry_time, a.exit_time)
                        if r_:
                            got[side] = r_
                if len(got) == 2:
                    res, expiry = got, f
                    break
            base = dict(index=idx, date=day, signal=direction or "", signal_info=info, qty=qty)
            if not res:
                rows.append(dict(base, status="SKIPPED", reason="no_option_data"))
                continue
            if direction is None:
                chosen = None
            elif a.follow == "with":
                chosen = ("CE" if direction == "UP" else "PE") if d > 0 else ("PE" if direction == "UP" else "CE")
            else:
                chosen = ("PE" if direction == "UP" else "CE") if d > 0 else ("CE" if direction == "UP" else "PE")
            row = dict(base, status="TRADED" if chosen else "NO_SIGNAL", reason="", expiry=expiry,
                       dte=(datetime.date.fromisoformat(expiry) - datetime.date.fromisoformat(day)).days,
                       strike=atm, spot=spot_e, side=chosen or "")
            for side, r_ in res.items():
                pts = d * (r_["exit"] - r_["entry"])
                row[f"{side}_pts"] = round(pts, 2)
                row[f"{side}_net"] = round((pts - 2 * a.slippage) * qty - 2 * a.brokerage, 2)
                row[f"{side}_entry"], row[f"{side}_exit"] = r_["entry"], round(r_["exit"], 2)
                row[f"{side}_why"], row[f"{side}_exit_t"] = r_["why"], r_["exit_t"]
                row[f"{side}_peak_pct"] = round(r_["peak"] / r_["entry"] * 100, 1)
                row[f"{side}_peak_t"] = r_["peak_t"]
            if chosen:
                opp = "PE" if chosen == "CE" else "CE"
                for k in ("entry", "exit", "why", "exit_t", "peak_pct", "peak_t", "pts", "net"):
                    row[k] = row[f"{chosen}_{k}"]
                row["opposite_net"] = row[f"{opp}_net"]
            rows.append(row)
        print(f"{idx}: {n_days} days with spot bars, {sum(1 for r in rows if r['index'] == idx and r['status'] == 'TRADED')} traded")
    return rows


# ----------------------------------------------------------------------------- reporting
def rs(x: float) -> str:
    return f"−Rs {abs(x):,.0f}" if x < 0 else f"Rs {x:,.0f}"


def book(trades: List[Tuple[str, float]], capital: float) -> dict:
    """trades: (date, net). Same-day trades on both indices are summed into one day."""
    dp: Dict[str, float] = defaultdict(float)
    for dte, n in trades:
        dp[dte] += n
    days = sorted(dp)
    eq = pk = capital
    dd = 0.0
    st = mx = 0
    run = wr = 0.0
    for x in days:
        p = dp[x]
        eq += p
        pk = max(pk, eq)
        dd = max(dd, pk - eq)
        if p < 0:
            st += 1
            run += p
            mx = max(mx, st)
            wr = min(wr, run)
        else:
            st, run = 0, 0.0
    tot = sum(dp.values())
    yrs = max((datetime.date.fromisoformat(days[-1]) - datetime.date.fromisoformat(days[0])).days / 365.25, 0.1)
    cagr = ((capital + tot) / capital) ** (1 / yrs) - 1 if capital + tot > 0 else -1.0
    best, worst = max(dp, key=dp.get), min(dp, key=dp.get)
    return dict(days=len(days), net=tot, cagr=cagr, dd=dd, streak=mx, wr=wr,
                best=(dp[best], best), worst=(dp[worst], worst))


def write_summary(a, rows: List[dict]) -> Path:
    L: List[str] = []
    P = L.append
    act = "Sell" if a.action == "sell" else "Buy"
    P(f"# Intraday signal options — {a.tag}\n")
    P("Generated by `backtesting/python/intraday-signal-options/run_intraday_signal_options.py`.\n")
    P("## Setup\n")
    sig = {"three-candle": f"first three 5m candles same colour, body >= {a.body_min:.0%}, rising/falling closes"
                           + (f", close within top {a.close_in_top:.0%} of range" if a.close_in_top is not None else ""),
           "first-candle": f"09:15 candle body >= {a.body_min:.0%} of its range",
           "move-from-open": f"close of the bar ending {a.entry_time} vs the 09:15 open, |move| >= {a.move_threshold:g}%"}[a.signal]
    P(f"- Signal: {sig}.")
    m = {("sell", "with"): "UP -> sell ATM PE, DOWN -> sell ATM CE", ("sell", "against"): "UP -> sell ATM CE, DOWN -> sell ATM PE",
         ("buy", "with"): "UP -> buy ATM CE, DOWN -> buy ATM PE", ("buy", "against"): "UP -> buy ATM PE, DOWN -> buy ATM CE"}
    P(f"- Trade ({a.follow} the signal): {m[(a.action, a.follow)]}; nearest weekly expiry.")
    sl = f"{1 + a.stop:g}x premium" if a.action == "sell" else f"{1 - a.stop:g}x premium"
    tg = "none" if not a.target else (f"{1 - a.target:g}x premium" if a.action == "sell" else f"{1 + a.target:g}x premium")
    P(f"- Entry {a.entry_time}, stop {a.stop:.0%} ({sl}), target {tg}, exit {a.exit_time}. Stop assumed first when a minute touches both.")
    P(f"- NIFTY {a.nifty_qty} qty, SENSEX {a.sensex_qty} qty. Rs {a.brokerage:g}/order, {a.slippage:g} pt slippage/fill. Capital Rs {a.capital:,.0f}.")
    P("- Stops fill at the stop price (optimistic); see the slippage table.\n")
    skipped = [r for r in rows if r["status"] == "SKIPPED"]
    if skipped:
        by = defaultdict(int)
        for r in skipped:
            by[r["index"]] += 1
        P("Days skipped for missing option data: " + ", ".join(f"{k} {v}" for k, v in by.items()) + "\n")

    scopes = [s for s in ("NIFTY", "SENSEX") if any(r["index"] == s for r in rows)]
    if len(scopes) == 2:
        scopes.append("Combined")
    P("## Headline\n")
    P("| Scope | Tradable days | Signal days | Win % | Stopped | Target hit | Net | CAGR | Max DD | Longest losing run | Worst run | Best day | Worst day |")
    P("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for sc in scopes:
        ok = [r for r in rows if r["status"] != "SKIPPED" and (sc == "Combined" or r["index"] == sc)]
        tr = [r for r in ok if r["status"] == "TRADED"]
        if not tr:
            P(f"| {sc} | {len(ok)} | 0 | | | | | | | | | | |")
            continue
        b = book([(r["date"], r["net"]) for r in tr], a.capital)
        n = len(tr)
        P(f"| {sc} | {len(ok)} | {n} ({n / len(ok):.1%}) | {sum(r['net'] > 0 for r in tr) / n:.1%} | "
          f"{sum(r['why'] == 'sl' for r in tr) / n:.0%} | {sum(r['why'] == 'tgt' for r in tr) / n:.0%} | {rs(b['net'])} | "
          f"{b['cagr']:.1%} | {rs(b['dd'])} | {b['streak']} | {rs(b['wr'])} | {rs(b['best'][0])} ({b['best'][1]}) | {rs(b['worst'][0])} ({b['worst'][1]}) |")
    P("")
    for sc in scopes:
        tr = [r for r in rows if r["status"] == "TRADED" and (sc == "Combined" or r["index"] == sc)]
        if not tr:
            continue
        P(f"### {sc}\n")
        yr: Dict[str, float] = defaultdict(float)
        for r in tr:
            yr[r["date"][:4]] += r["net"]
        P("| " + " | ".join(sorted(yr)) + " |")
        P("|" + "---:|" * len(yr))
        P("| " + " | ".join(rs(v) for _, v in sorted(yr.items())) + " |\n")
        up = [r for r in tr if r["signal"] == "UP"]
        dn = [r for r in tr if r["signal"] == "DOWN"]
        P(f"- UP days -> {up[0]['side'] if up else '-'}: {len(up)} trades, {rs(sum(r['net'] for r in up))}, "
          f"win {sum(r['net'] > 0 for r in up) / max(len(up), 1):.0%}. DOWN days -> {dn[0]['side'] if dn else '-'}: "
          f"{len(dn)} trades, {rs(sum(r['net'] for r in dn))}, win {sum(r['net'] > 0 for r in dn) / max(len(dn), 1):.0%}.")
        for lab, f in (("expiry day (0 DTE)", lambda x: x == 0), ("1-2 DTE", lambda x: 1 <= x <= 2), ("3+ DTE", lambda x: x >= 3)):
            s_ = [r for r in tr if f(r["dte"])]
            if s_:
                P(f"- {lab}: {len(s_)} trades, {rs(sum(r['net'] for r in s_))}, win {sum(r['net'] > 0 for r in s_) / len(s_):.0%}, "
                  f"stopped {sum(r['why'] == 'sl' for r in s_) / len(s_):.0%}.")
        # opposite side on the same days + every-day controls
        ob = book([(r["date"], r["opposite_net"]) for r in tr], a.capital)
        diff = [r["net"] - r["opposite_net"] for r in tr]
        t = statistics.mean(diff) / (statistics.stdev(diff) / math.sqrt(len(diff))) if len(diff) > 2 and statistics.stdev(diff) > 0 else 0.0
        P(f"- Opposite side on the same days: {rs(ob['net'])} (max DD {rs(ob['dd'])}). Chosen minus opposite: "
          f"{rs(statistics.mean(diff))}/trade, t = {t:.2f} (|t| < 2: not distinguishable from chance).")
        ok = [r for r in rows if r["status"] != "SKIPPED" and (sc == "Combined" or r["index"] == sc)]
        for side in ("CE", "PE"):
            cb = book([(r["date"], r[f"{side}_net"]) for r in ok], a.capital)
            P(f"- Control: {a.action} the ATM {side} at {a.entry_time} every day ({len(ok)} days): {rs(cb['net'])}, max DD {rs(cb['dd'])}.")
        # peak profit and timing
        pk = [r["peak_pct"] for r in tr]
        P(f"- Peak profit before exit, % of premium: median {statistics.median(pk):.0f}%; reached "
          + ", ".join(f">={x}%: {sum(v >= x for v in pk) / len(pk):.0%}" for x in ((20, 30, 40, 50, 60, 80) if a.action == "sell" else (25, 50, 75, 100, 150, 200))) + ".")
        e = mins(a.entry_time)
        edges = ((0, 30), (30, 60), (60, 120), (120, 240), (240, 400))
        pt = [mins(r["peak_t"]) - e for r in tr]
        P("- Peak time after entry: " + ", ".join(f"{x}-{y} min {sum(x <= v < y for v in pt) / len(pt):.0%}" for x, y in edges) + ".")
        stp = [mins(r["exit_t"]) - e for r in tr if r["why"] == "sl"]
        if stp:
            P("- Stop time after entry: " + ", ".join(f"{x}-{y} min {sum(x <= v < y for v in stp) / len(stp):.0%}" for x, y in edges) + ".")
        # slippage sweep (recomputed from points; fills at the stop price unchanged)
        cells = []
        for sl_ in (0.0, 0.25, 0.5, 1.0, 2.0):
            bb = book([(r["date"], (r["pts"] - 2 * sl_) * r["qty"] - 2 * a.brokerage) for r in tr], a.capital)
            cells.append(f"{sl_:g} pt {rs(bb['net'])} (DD {rs(bb['dd'])})")
        P("- Slippage per fill: " + "; ".join(cells) + ".\n")
    path = a.results_dir / f"{a.tag}_summary.md"
    path.write_text("\n".join(L), encoding="utf-8")
    return path


def main() -> None:
    a = parse_args()
    a.results_dir.mkdir(parents=True, exist_ok=True)
    rows = run(a)
    traded = [r for r in rows if r["status"] == "TRADED"]
    cols = ["index", "date", "status", "reason", "signal", "signal_info", "expiry", "dte", "spot", "strike", "side", "qty",
            "entry", "exit", "why", "exit_t", "peak_pct", "peak_t", "pts", "net", "opposite_net"]
    with (a.results_dir / f"{a.tag}_trades.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            if r["status"] != "NO_SIGNAL":
                w.writerow(r)
    path = write_summary(a, rows)
    print(f"{len(traded)} trades, net Rs {sum(r['net'] for r in traded):,.2f}")
    print(f"Summary: {path}")


if __name__ == "__main__":
    main()
