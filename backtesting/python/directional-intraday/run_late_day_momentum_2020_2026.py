#!/usr/bin/env python3
"""
Late-day momentum: at 14:30, if the index has moved >= THRESHOLD % since the
09:15 open, trade in that direction until 15:25. Non-expiry days only.
NIFTY 2020-2026 or SENSEX 2024-2026 (--index).

Motivated by backtesting/docs/results/market-character.md: on non-expiry days
the 09:15 -> 14:30 move has predicted 14:30 -> close, mainly when VIX >= 16.

Signal (known at entry, no lookahead)
  move = spot open of the 14:30 5-minute bar / spot open of the 09:15 bar - 1.
  Both are prices printed by 14:30. Optional VIX gate on the PRIOR session's close.

Instruments, all 1 lot, entry at the 14:30 minute, exit at the 15:25 minute:
  future     spot points as a futures proxy (intraday basis change over 55
             minutes is negligible); futures cost model (STT on sell turnover).
  synthetic  long ATM CE + short ATM PE (up) or the reverse (down), nearest weekly,
             priced from the 1-minute option files; option cost model, 4 orders.
  long_atm   buy the ATM CE (up) or PE (down); 2 orders.
  long_itm   buy the option --itm-steps strikes in the money; 2 orders.
Each instrument is also run with the direction FLIPPED ("fade") as a control:
if follow and fade both lose, the signal has nothing to trade.

Fills: an option fill uses the bar at the minute, or the latest earlier bar of
the same session within --max-stale-minutes (never a later bar). Slippage per
fill in points. Costs: Rs 20/order, exchange, SEBI, STT by era, stamp, GST.
  Option STT (sell premium): 0.05% to Mar 2023, 0.0625% to Sep 2024, 0.1% to
  Mar 2026, 0.15% after. Futures STT (sell turnover): 0.01% to Mar 2023, 0.0125%
  to Sep 2024, 0.02% to Mar 2026, 0.05% after.

Non-expiry = neither a NIFTY nor a SENSEX weekly expiry (the live plan already
trades those days). Contract = nearest weekly expiry after the trade date.

Walk-forward: for each year Y, the (threshold, VIX gate) with the highest total
net bps on earlier years (min 20 trades) is traded in Y, per instrument.

Output: backtesting/results/directional-intraday/
  late_day_momentum_<index>_summary.md / _daywise.csv
"""
from __future__ import annotations

import argparse
import bisect
import csv
import datetime
import math
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

IST = "+05:30"
INDEX_CFG = {
    "NIFTY": dict(step=50, prefix="NIFTY", spot="nifty/NIFTY50_INDEX_5m_last_7y.csv",
                  options="NiftyOptions_2020_2026/Options", start="2020-01-01", tag="nifty_2020_2026"),
    "SENSEX": dict(step=100, prefix="SENSEX", spot="nifty/SENSEX_INDEX_5m_last_7y.csv",
                   options="SensexOptions_2024_2026/Options", start="2024-10-01", tag="sensex_2024_2026"),
}
OPT_STT = [(datetime.date(2023, 3, 31), 0.000500), (datetime.date(2024, 9, 30), 0.000625),
           (datetime.date(2026, 3, 31), 0.001000), (datetime.date(9999, 12, 31), 0.001500)]
FUT_STT = [(datetime.date(2023, 3, 31), 0.000100), (datetime.date(2024, 9, 30), 0.000125),
           (datetime.date(2026, 3, 31), 0.000200), (datetime.date(9999, 12, 31), 0.000500)]
INSTRUMENTS = ["future", "synthetic", "long_atm", "long_itm"]


def era_rate(table, d: str) -> float:
    dd = datetime.date.fromisoformat(d)
    return next(r for cut, r in table if dd <= cut)


def nifty_lot(expiry: str) -> int:
    d = datetime.date.fromisoformat(expiry)
    if d <= datetime.date(2021, 10, 6):
        return 75
    if d <= datetime.date(2024, 4, 25):
        return 50
    if d <= datetime.date(2024, 11, 21):
        return 25
    if d <= datetime.date(2025, 12, 30):
        return 75
    return 65


def expiry_suffix(d: str) -> str:
    return datetime.datetime.strptime(d, "%Y-%m-%d").strftime("%d_%b_%y").upper()


_cache: Dict[Path, Optional[Tuple[Dict[str, float], List[str]]]] = {}


def load_opens(path: Path):
    """1-minute opens by timestamp, plus sorted keys."""
    if path in _cache:
        return _cache[path]
    if not path.exists():
        _cache[path] = None
        return None
    rows = {}
    with path.open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows[r["timestamp"]] = float(r["open"])
    _cache[path] = (rows, sorted(rows)) if rows else None
    return _cache[path]


def price_at(contract, t: str, stale_min: int) -> Optional[float]:
    """Open at minute t, else the latest earlier same-session bar within stale_min minutes."""
    if contract is None:
        return None
    bars, keys = contract
    if t in bars:
        return bars[t]
    i = bisect.bisect_right(keys, t) - 1
    if i < 0 or keys[i][:10] != t[:10]:
        return None
    lag = (datetime.datetime.fromisoformat(t) - datetime.datetime.fromisoformat(keys[i])).total_seconds() / 60
    return bars[keys[i]] if lag <= stale_min else None


def parse_args():
    root = Path(__file__).resolve().parents[3]
    p = argparse.ArgumentParser(description="Late-day momentum on non-expiry days: follow the 09:15->14:30 move from 14:30 to 15:25.")
    p.add_argument("--index", choices=sorted(INDEX_CFG), default="NIFTY")
    p.add_argument("--spot-file", type=Path, default=None)
    p.add_argument("--options-dir", type=Path, default=None)
    p.add_argument("--nifty-options-dir", type=Path, default=root / "NiftyOptions_2020_2026/Options", help="for the expiry calendar")
    p.add_argument("--sensex-options-dir", type=Path, default=root / "SensexOptions_2024_2026/Options", help="for the expiry calendar")
    p.add_argument("--vix-file", type=Path, default=root / "backtesting/data/india_vix_daily.csv")
    p.add_argument("--results-dir", type=Path, default=root / "backtesting/results/directional-intraday")
    p.add_argument("--signal-time", default="14:30")
    p.add_argument("--exit-time", default="15:25")
    p.add_argument("--thresholds", type=float, nargs="+", default=[0.3, 0.6, 1.0], help="min |move| in %%")
    p.add_argument("--vix-gates", type=float, nargs="+", default=[0, 14, 16, 20], help="trade only if prior VIX >= gate; 0 = always")
    p.add_argument("--itm-steps", type=int, default=2)
    p.add_argument("--max-stale-minutes", type=int, default=5)
    p.add_argument("--qty", type=int, default=0, help="0 = 1 lot (NIFTY lot by expiry era, SENSEX 20)")
    p.add_argument("--slippage-per-order", type=float, default=0.5, help="points per fill")
    p.add_argument("--brokerage-per-order", type=float, default=20.0)
    p.add_argument("--opt-exchange-rate", type=float, default=0.0003503)
    p.add_argument("--fut-exchange-rate", type=float, default=0.0000173)
    p.add_argument("--sebi-rate", type=float, default=0.000001)
    p.add_argument("--opt-stamp-rate", type=float, default=0.00003)
    p.add_argument("--fut-stamp-rate", type=float, default=0.00002)
    p.add_argument("--gst-rate", type=float, default=0.18)
    p.add_argument("--capital", type=float, default=250000.0, help="reference base for CAGR (1 lot)")
    p.add_argument("--start-date", default=None)
    p.add_argument("--end-date", default="2026-12-31")
    a = p.parse_args()
    cfg = INDEX_CFG[a.index]
    a.spot_file = a.spot_file or root / cfg["spot"]
    a.options_dir = a.options_dir or root / cfg["options"]
    a.start_date = a.start_date or cfg["start"]
    return a, cfg


def order_cost(a, price: float, qty: int, sell: bool, day: str, fut: bool) -> float:
    turn = max(price, 0.0) * qty
    exch = (a.fut_exchange_rate if fut else a.opt_exchange_rate) * turn
    sebi = a.sebi_rate * turn
    stt = era_rate(FUT_STT if fut else OPT_STT, day) * turn if sell else 0.0
    stamp = 0.0 if sell else (a.fut_stamp_rate if fut else a.opt_stamp_rate) * turn
    return a.brokerage_per_order + exch + sebi + stt + stamp + a.gst_rate * (a.brokerage_per_order + exch + sebi)


def main():
    a, cfg = parse_args()
    a.results_dir.mkdir(parents=True, exist_ok=True)

    with a.vix_file.open(newline="") as fh:
        vix = [(r["date"], float(r["close"])) for r in csv.DictReader(fh)]
    vd = [d for d, _ in vix]

    def prior_vix(d):
        i = bisect.bisect_left(vd, d) - 1
        return vix[i][1] if i >= 0 else None

    spot = defaultdict(dict)
    with a.spot_file.open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            hm = r["timestamp"][11:16]
            if hm in ("09:15", a.signal_time, a.exit_time):
                spot[r["timestamp"][:10]][hm] = float(r["open"])
    expiries = sorted(p.name for p in a.options_dir.iterdir() if p.is_dir())
    exp_cal = {p.name for p in a.nifty_options_dir.iterdir() if p.is_dir()}
    exp_cal |= {p.name for p in a.sensex_options_dir.iterdir() if p.is_dir() and p.name >= "2024-10-01"}

    rows = []
    min_th = min(a.thresholds)
    for d in sorted(spot):
        if not (a.start_date <= d <= a.end_date) or d in exp_cal:
            continue
        s = spot[d]
        if not all(k in s for k in ("09:15", a.signal_time, a.exit_time)):
            continue
        move = (s[a.signal_time] / s["09:15"] - 1) * 100
        base = dict(date=d, year=d[:4], prior_vix=prior_vix(d), move_pct=round(move, 4))
        if abs(move) < min_th:
            continue
        up = move > 0
        j = bisect.bisect_right(expiries, d)
        if j >= len(expiries):
            continue
        exp = expiries[j]
        qty = a.qty or (nifty_lot(exp) if a.index == "NIFTY" else 20)
        sp_in, sp_out = s[a.signal_time], s[a.exit_time]
        t_in, t_out = f"{d}T{a.signal_time}:00{IST}", f"{d}T{a.exit_time}:00{IST}"
        atm = int(round(sp_in / cfg["step"]) * cfg["step"])
        suf = expiry_suffix(exp)
        opt = lambda k, typ: load_opens(a.options_dir / exp / f"{cfg['prefix']}_{k}_{typ}_{suf}.csv")
        slip = a.slippage_per_order

        for follow in (True, False):
            long_up = up if follow else not up
            sign = 1 if long_up else -1
            common = dict(base, expiry=exp, qty=qty, side="follow" if follow else "fade",
                          direction="long" if long_up else "short", spot_in=sp_in)

            # future proxy
            pts = sign * (sp_out - sp_in) - 2 * slip
            buy_px, sell_px = (sp_in, sp_out) if long_up else (sp_out, sp_in)
            cost = order_cost(a, buy_px, qty, False, d, True) + order_cost(a, sell_px, qty, True, d, True)
            rows.append(dict(common, instrument="future", status="TRADED", strike=None,
                             gross_pts=round(pts, 3), costs=round(cost, 2), net=round(pts * qty - cost, 2)))

            # options
            ce, pe = opt(atm, "CE"), opt(atm, "PE")
            ce_i, ce_o = price_at(ce, t_in, a.max_stale_minutes), price_at(ce, t_out, a.max_stale_minutes)
            pe_i, pe_o = price_at(pe, t_in, a.max_stale_minutes), price_at(pe, t_out, a.max_stale_minutes)
            # synthetic: long call + short put for long; reverse for short
            if None in (ce_i, ce_o, pe_i, pe_o):
                rows.append(dict(common, instrument="synthetic", status="SKIPPED", reason="no_atm_quote", net=0.0))
            else:
                if long_up:
                    pts = (ce_o - ce_i) + (pe_i - pe_o) - 4 * slip
                    cost = (order_cost(a, ce_i, qty, False, d, False) + order_cost(a, ce_o, qty, True, d, False)
                            + order_cost(a, pe_i, qty, True, d, False) + order_cost(a, pe_o, qty, False, d, False))
                else:
                    pts = (pe_o - pe_i) + (ce_i - ce_o) - 4 * slip
                    cost = (order_cost(a, pe_i, qty, False, d, False) + order_cost(a, pe_o, qty, True, d, False)
                            + order_cost(a, ce_i, qty, True, d, False) + order_cost(a, ce_o, qty, False, d, False))
                rows.append(dict(common, instrument="synthetic", status="TRADED", strike=atm,
                                 gross_pts=round(pts, 3), costs=round(cost, 2), net=round(pts * qty - cost, 2)))
            # long ATM / ITM
            for name, k in (("long_atm", atm), ("long_itm", atm - a.itm_steps * cfg["step"] * sign)):
                typ = "CE" if long_up else "PE"
                c = opt(k, typ)
                pi, po = price_at(c, t_in, a.max_stale_minutes), price_at(c, t_out, a.max_stale_minutes)
                if pi is None or po is None:
                    rows.append(dict(common, instrument=name, status="SKIPPED", reason="no_quote", net=0.0))
                    continue
                pts = po - pi - 2 * slip
                cost = order_cost(a, pi, qty, False, d, False) + order_cost(a, po, qty, True, d, False)
                rows.append(dict(common, instrument=name, status="TRADED", strike=k, premium=pi,
                                 gross_pts=round(pts, 3), costs=round(cost, 2), net=round(pts * qty - cost, 2)))
    for r in rows:
        if r["status"] == "TRADED":
            r["bps"] = round(r["net"] / r["qty"] / r["spot_in"] * 1e4, 3)
    print(f"{a.index}: {len({r['date'] for r in rows})} signal days (|move| >= {min_th}%)")

    tag = f"late_day_momentum_{cfg['tag']}"
    cols = ["date", "year", "prior_vix", "move_pct", "expiry", "side", "direction", "instrument", "status", "reason",
            "strike", "premium", "qty", "spot_in", "gross_pts", "costs", "net", "bps"]
    with (a.results_dir / f"{tag}_daywise.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    write_summary(a, cfg, rows, a.results_dir / f"{tag}_summary.md")
    print(f"Summary: {a.results_dir / f'{tag}_summary.md'}")


# ----------------------------------------------------------------------------- reporting
def pick(rows, inst, side, th, gate):
    return sorted((r for r in rows if r["status"] == "TRADED" and r["instrument"] == inst and r["side"] == side
                   and abs(r["move_pct"]) >= th and (gate == 0 or (r["prior_vix"] is not None and r["prior_vix"] >= gate))),
                  key=lambda r: r["date"])


def stat(rs):
    if not rs:
        return dict(n=0, net=0.0, dd=0.0, win=0.0, bps=0.0, t=0.0, neg=0, yrs=0, costs=0.0)
    nets = [r["net"] for r in rs]
    b = [r["bps"] for r in rs]
    m = sum(b) / len(b)
    sd = math.sqrt(sum((x - m) ** 2 for x in b) / (len(b) - 1)) if len(b) > 1 else 0
    eq = pk = dd = 0.0
    for v in nets:
        eq += v
        pk = max(pk, eq)
        dd = max(dd, pk - eq)
    yr = defaultdict(float)
    for r in rs:
        yr[r["year"]] += r["net"]
    return dict(n=len(rs), net=sum(nets), dd=dd, win=100 * sum(x > 0 for x in nets) / len(nets), bps=m,
                t=m / (sd / math.sqrt(len(b))) if sd else 0.0, neg=sum(v < 0 for v in yr.values()), yrs=len(yr),
                costs=sum(r["costs"] for r in rs))


def walk_forward(rows, inst, ths, gates):
    years = sorted({r["year"] for r in rows})
    out, picks = [], {}
    for y in years[1:]:
        best, bv = None, 0.0           # must have been net positive in training to trade at all
        for th in ths:
            for g in gates:
                tr = [r for r in pick(rows, inst, "follow", th, g) if r["year"] < y]
                if len(tr) >= 20 and sum(r["bps"] for r in tr) > bv:
                    best, bv = (th, g), sum(r["bps"] for r in tr)
        picks[y] = best
        if best:
            out += [r for r in pick(rows, inst, "follow", *best) if r["year"] == y]
    return out, picks, years[0]


def write_summary(a, cfg, rows, path):
    days = sorted({r["date"] for r in rows})
    years = (datetime.date.fromisoformat(days[-1]) - datetime.date.fromisoformat(days[0])).days / 365.25
    skips = defaultdict(int)
    for r in rows:
        if r["status"] == "SKIPPED" and r["side"] == "follow":
            skips[r["instrument"]] += 1
    L = [f"# Late-day momentum, non-expiry days ({a.index})", "",
         f"Generated by `backtesting/python/directional-intraday/run_late_day_momentum_2020_2026.py --index {a.index}`.", "",
         "## Setup", "",
         f"- Non-expiry days (no NIFTY or SENSEX weekly expiry), {days[0]} to {days[-1]}. Signal: spot move 09:15 open → "
         f"{a.signal_time} ≥ threshold; trade that direction ({'follow'}) or the opposite (fade, control) from {a.signal_time} to {a.exit_time}.",
         "- Instruments: futures proxy on spot; synthetic future from ATM CE/PE; long ATM option; long option "
         f"{a.itm_steps} strikes ITM. Nearest weekly expiry. 1 lot (NIFTY lot by era, SENSEX 20).",
         f"- Costs: Rs {a.brokerage_per_order:.0f}/order + exchange + SEBI + STT by era + stamp + GST; {a.slippage_per_order} pt slippage per fill.",
         f"- Net in rupees for 1 lot; bps = net ÷ qty ÷ spot × 10,000. CAGR on Rs {a.capital:,.0f}.",
         "- Option quotes missing at the minute (stale > "
         f"{a.max_stale_minutes} min): " + (", ".join(f"{k} {v}" for k, v in skips.items()) or "none") + " skipped.", ""]

    L += ["## Grid: follow the move (net, 1 lot)", "",
          "| Instrument | Min move | VIX ≥ | Trades | Net P/L | Max DD | Win % | Mean net bps | t | Losing years | Costs |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for inst in INSTRUMENTS:
        for th in a.thresholds:
            for g in a.vix_gates:
                s = stat(pick(rows, inst, "follow", th, g))
                L.append(f"| {inst} | {th}% | {g or '–'} | {s['n']} | Rs {s['net']:,.0f} | Rs {s['dd']:,.0f} | {s['win']:.0f}% | "
                         f"{s['bps']:+.2f} | {s['t']:.1f} | {s['neg']}/{s['yrs']} | Rs {s['costs']:,.0f} |")
    L.append("")

    L += ["## Follow vs fade (control), mean net bps", "",
          "If the signal carries information, follow beats fade by a wide margin. Both losing means costs exceed any edge.", "",
          "| Instrument | Min move | VIX ≥ | n | Follow | Fade | Follow − fade |", "|---|---:|---:|---:|---:|---:|---:|"]
    for inst in INSTRUMENTS:
        for th in a.thresholds:
            for g in (0, 16):
                f, x = stat(pick(rows, inst, "follow", th, g)), stat(pick(rows, inst, "fade", th, g))
                L.append(f"| {inst} | {th}% | {g or '–'} | {f['n']} | {f['bps']:+.2f} | {x['bps']:+.2f} | {f['bps'] - x['bps']:+.2f} |")
    L.append("")

    L += ["## Walk-forward (threshold × VIX gate chosen on earlier years only)", "",
          "A year is skipped when no cell had positive total net on the earlier years.", "",
          "| Instrument | Trades | Net P/L | CAGR | Max DD | Mean net bps | t | Losing years | Picks |", "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for inst in INSTRUMENTS:
        wf, picks, y0 = walk_forward(rows, inst, a.thresholds, a.vix_gates)
        s = stat(wf)
        cg = ((a.capital + s["net"]) / a.capital) ** (1 / years) * 100 - 100 if a.capital + s["net"] > 0 else -100.0
        ptxt = ", ".join(f"{y}: {'skip' if p is None else f'{p[0]}%/{p[1] or 0:g}'}" for y, p in sorted(picks.items()))
        L.append(f"| {inst} | {s['n']} | Rs {s['net']:,.0f} | {cg:.2f}% | Rs {s['dd']:,.0f} | {s['bps']:+.2f} | {s['t']:.1f} | "
                 f"{s['neg']}/{s['yrs']} | {ptxt} |")
    L.append("")

    for th, g in ((0.6, 16), (0.6, 0)):
        L += [f"## By year — follow, move ≥ {th}%, VIX ≥ {g or 'any'} (net Rs, 1 lot)", "",
              "| Year | " + " | ".join(INSTRUMENTS) + " | n |", "|---|" + "---:|" * (len(INSTRUMENTS) + 1)]
        for y in sorted({r["year"] for r in rows}):
            cells = [stat([r for r in pick(rows, i, "follow", th, g) if r["year"] == y]) for i in INSTRUMENTS]
            L.append(f"| {y} | " + " | ".join(f"Rs {c['net']:,.0f}" for c in cells) + f" | {cells[0]['n']} |")
        L.append("")
    L += ["## Notes", "",
          "- The futures row uses spot prices. A real future trades at a small premium, but its change over 55 minutes "
          "tracks spot closely; costs use futures turnover.",
          "- Long-option rows lose about 1 hour of time value; on non-expiry days that is small, but the bid/ask on a "
          "fast late move can be wider than the 0.5 pt modelled.",
          "- 2020-22 holds most VIX ≥ 16 days, so a VIX-gated result is largely an era result.", ""]
    path.write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    main()
