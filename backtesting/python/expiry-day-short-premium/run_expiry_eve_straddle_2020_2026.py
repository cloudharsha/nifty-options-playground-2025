#!/usr/bin/env python3
"""
Expiry-eve ATM straddle: sell the expiring contract's ATM straddle at 15:20 on
the session BEFORE expiry, hold overnight, exit 15:20 on expiry day.
NIFTY 2020-2026 or SENSEX 2024-2026 (--index).

Question: does the last night before expiry add profit to the expiry-day
straddle, or only gap risk?

Variants (all use the same strike selection and per-leg resting stops)
  eve        enter D 15:20 (D = session before expiry E), exit E 15:20
  overnight  enter D 15:20, exit E 09:20   (isolates the night itself)
  base       enter E 09:20, exit E 15:20   (the existing expiry-day straddle)
  control    every OTHER night: enter D 15:20 on the nearest expiry that does
             not expire next session, exit next session 15:20. Grouped by
             sessions-to-expiry at exit, it shows whether the expiry night is
             special or just one point on the theta curve.

Strike selection (as run_expiry_day_straddle_strangle_2020_2026.py with
--balance-fallback): ATM = spot open of the 5-minute bar starting at the entry
minute; centre shifted up to +/-5 strikes until CE/PE are within 20%; best pair
if none. Options fill at the 1-minute bar open at the entry minute.

Fills (no lookahead)
  * Stop = sl_factor x leg entry, resting. A bar OPENING beyond it (e.g. the
    09:15 bar after an overnight gap) fills at that open; a bar trading through
    it fills at the stop price.
  * Exit at the open of the exit minute; if that bar is missing, the latest
    earlier bar of the SAME session (never a later one).
  * A trade is skipped if either leg has no bar on the exit session.
  * Slippage per fill and Rs/order brokerage (4 orders) are applied in
    reporting, so the slippage sweep re-uses the same simulated paths.
  * VIX = India VIX close of the session before the ENTRY session (D's own
    close is not known at 15:20).

Validation: 'base' at sl 1.50 with 0.5 pt slippage must reproduce the
expiry-day script's total (NIFTY Rs 8,94,850.01); the script prints both.

Output: backtesting/results/expiry-day-short-premium/
  expiry_eve_straddle_<index>_summary.md
  expiry_eve_straddle_<index>_daywise.csv
"""
from __future__ import annotations

import argparse
import bisect
import csv
import datetime
import math
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

IST = "+05:30"
INDEX_CFG = {
    "NIFTY": dict(step=50, prefix="NIFTY", spot="nifty/NIFTY50_INDEX_5m_last_7y.csv",
                  options="NiftyOptions_2020_2026/Options", start="2020-01-01",
                  tag="nifty_2020_2026", base_total=894850.01),
    "SENSEX": dict(step=100, prefix="SENSEX", spot="nifty/SENSEX_INDEX_5m_last_7y.csv",
                   options="SensexOptions_2024_2026/Options", start="2024-10-01",
                   tag="sensex_2024_2026", base_total=234135.00),
}
VIX_BANDS = [(0, 12), (12, 14), (14, 16), (16, 18), (18, 20), (20, 24), (24, 999)]
VIX_NAMES = ["<12", "12-14", "14-16", "16-18", "18-20", "20-24", "24+"]
NO_STOP = 99.0


@dataclass
class Bar:
    o: float
    h: float
    l: float
    c: float


# ----------------------------------------------------------------------------- helpers
def ts(day: str, hhmm: str) -> str:
    return f"{day}T{hhmm}:00{IST}"


def expiry_suffix(d: str) -> str:
    return datetime.datetime.strptime(d, "%Y-%m-%d").strftime("%d_%b_%y").upper()


def lot_config(index: str, expiry: str) -> Tuple[int, int]:
    """(lot size, lots) keyed to the contract expiry; lots match the base run (~300 qty)."""
    if index == "SENSEX":
        return 10, 10
    d = datetime.date.fromisoformat(expiry)
    if d <= datetime.date(2021, 10, 6):
        return 75, 4
    if d <= datetime.date(2024, 4, 25):
        return 50, 6
    if d <= datetime.date(2024, 11, 21):
        return 25, 12
    if d <= datetime.date(2025, 12, 30):
        return 75, 4
    return 65, 5


def max_dd(nets: List[float]) -> float:
    eq = pk = dd = 0.0
    for v in nets:
        eq += v
        pk = max(pk, eq)
        dd = max(dd, pk - eq)
    return dd


_cache: Dict[Path, Optional[Tuple[Dict[str, Bar], List[str]]]] = {}


def load_contract(path: Path):
    """Returns (bars by timestamp, sorted timestamps) or None."""
    if path in _cache:
        return _cache[path]
    if not path.exists():
        _cache[path] = None
        return None
    rows = {}
    with path.open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows[r["timestamp"]] = Bar(float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"]))
    _cache[path] = (rows, sorted(rows)) if rows else None
    return _cache[path]


def select_pair(cfg, options_dir: Path, expiry: str, entry_ts: str, base_atm: int, steps: int, max_diff: float):
    """Centre shift 0, +1, -1, ... strikes; first pair within max_diff, else best (fallback)."""
    suffix, best = expiry_suffix(expiry), None
    for k in [0] + [s for i in range(1, steps + 1) for s in (i, -i)]:
        centre = base_atm + k * cfg["step"]
        ce = load_contract(options_dir / expiry / f"{cfg['prefix']}_{centre}_CE_{suffix}.csv")
        pe = load_contract(options_dir / expiry / f"{cfg['prefix']}_{centre}_PE_{suffix}.csv")
        if not ce or not pe or entry_ts not in ce[0] or entry_ts not in pe[0]:
            continue
        co, po = ce[0][entry_ts].o, pe[0][entry_ts].o
        if co <= 0 or po <= 0:
            continue
        cand = dict(strike=centre, ce=ce, pe=pe, ce_open=co, pe_open=po, ratio=min(co, po) / max(co, po))
        if cand["ratio"] >= 1 - max_diff:
            return cand
        if best is None or cand["ratio"] > best["ratio"]:
            best = cand
    return best


def sim_leg(contract, entry: float, entry_ts: str, exit_ts: str, sl: float) -> Tuple[Optional[float], str]:
    """Points P/L (before slippage) for one short leg with a resting stop; None if no exit-session bar."""
    bars, keys = contract
    exit_day = exit_ts[:10]
    i0, i1 = bisect.bisect_left(keys, entry_ts), bisect.bisect_right(keys, exit_ts)
    if not any(k[:10] == exit_day for k in keys[i0:i1]):
        return None, "no_exit_session_bar"
    stop = entry * sl
    for k in keys[i0:i1]:
        b = bars[k]
        if b.o >= stop:
            return entry - b.o, "gap_sl" if k[11:16] == "09:15" and k[:10] != entry_ts[:10] else "sl_open"
        if b.h >= stop:
            return entry - stop, "sl"
    if exit_ts in bars:
        return entry - bars[exit_ts].o, "time"
    last = keys[i1 - 1]                      # latest earlier bar, same session (checked above)
    return entry - bars[last].o, "time_last_bar"


# ----------------------------------------------------------------------------- main
def parse_args():
    root = Path(__file__).resolve().parents[3]
    p = argparse.ArgumentParser(description="Expiry-eve ATM straddle: sell at 15:20 the session before expiry, exit 15:20 on expiry day; vs 09:20 expiry-day entry and an every-other-night control.")
    p.add_argument("--index", choices=sorted(INDEX_CFG), default="NIFTY")
    p.add_argument("--spot-file", type=Path, default=None, help="5-minute spot CSV; default depends on --index")
    p.add_argument("--options-dir", type=Path, default=None, help="default depends on --index")
    p.add_argument("--vix-file", type=Path, default=root / "backtesting/data/india_vix_daily.csv")
    p.add_argument("--results-dir", type=Path, default=root / "backtesting/results/expiry-day-short-premium")
    p.add_argument("--sl-factors", type=float, nargs="+", default=[1.5, 1.8, 2.0, 2.5, NO_STOP],
                   help=f"per-leg stop as a multiple of entry; {NO_STOP:g} = no stop")
    p.add_argument("--eve-entry", default="15:20")
    p.add_argument("--base-entry", default="09:20")
    p.add_argument("--exit-time", default="15:20")
    p.add_argument("--balance-max-diff", type=float, default=0.20)
    p.add_argument("--strike-search-steps", type=int, default=5)
    p.add_argument("--brokerage-per-order", type=float, default=25.0)
    p.add_argument("--slippage-per-order", type=float, default=0.50, help="headline slippage, points per fill")
    p.add_argument("--slippage-sweep", type=float, nargs="+", default=[0.0, 0.5, 1.0, 2.0])
    p.add_argument("--capital", type=float, default=1106950.0, help="reporting base (base run's modelled peak margin)")
    p.add_argument("--qty", type=int, default=0, help="fixed quantity per leg; 0 = base run sizing (NIFTY ~300, SENSEX 100)")
    p.add_argument("--no-control", action="store_true", help="skip the every-other-night control (faster)")
    p.add_argument("--tag-suffix", default="")
    p.add_argument("--start-date", default=None)
    p.add_argument("--end-date", default="2026-12-31")
    a = p.parse_args()
    cfg = INDEX_CFG[a.index]
    a.spot_file = a.spot_file or root / cfg["spot"]
    a.options_dir = a.options_dir or root / cfg["options"]
    a.start_date = a.start_date or cfg["start"]
    return a, cfg


def main() -> None:
    a, cfg = parse_args()
    a.results_dir.mkdir(parents=True, exist_ok=True)

    with a.vix_file.open(newline="") as fh:
        vix = [(r["date"], float(r["close"])) for r in csv.DictReader(fh)]
    vd = [d for d, _ in vix]

    def prior_vix(d):
        i = bisect.bisect_left(vd, d) - 1
        return vix[i][1] if i >= 0 and d <= vd[-1] else None

    # spot: open at entry minutes, session open (09:15) and last close
    marks = {a.eve_entry, a.base_entry}
    spot_open: Dict[str, Dict[str, float]] = defaultdict(dict)
    sess_open: Dict[str, float] = {}
    sess_close: Dict[str, float] = {}
    with a.spot_file.open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            d, hm = r["timestamp"][:10], r["timestamp"][11:16]
            if hm in marks:
                spot_open[d][hm] = float(r["open"])
            if hm == "09:15":
                sess_open[d] = float(r["open"])
            sess_close[d] = float(r["close"])
    sessions = sorted(sess_close)
    expiries = sorted(p.name for p in a.options_dir.iterdir() if p.is_dir())
    exp_set = set(expiries)
    last_spot = sessions[-1]

    def prev_session(d):
        i = bisect.bisect_left(sessions, d) - 1
        return sessions[i] if i >= 0 else None

    def next_session(d):
        i = bisect.bisect_right(sessions, d)
        return sessions[i] if i < len(sessions) else None

    rows = []

    def trade(kind, entry_day, exit_day, expiry, entry_hm, exit_hm, extra):
        s = spot_open.get(entry_day, {}).get(entry_hm)
        base = dict(kind=kind, date=exit_day, entry_day=entry_day, expiry=expiry, prior_vix=prior_vix(entry_day), **extra)
        if s is None:
            rows.append(dict(base, sl=None, status="SKIPPED", reason="missing_spot"))
            return
        atm = int(round(s / cfg["step"]) * cfg["step"])
        e_ts, x_ts = ts(entry_day, entry_hm), ts(exit_day, exit_hm)
        pair = select_pair(cfg, a.options_dir, expiry, e_ts, atm, a.strike_search_steps, a.balance_max_diff)
        if pair is None:
            rows.append(dict(base, sl=None, status="SKIPPED", reason="no_priceable_pair"))
            return
        lot, lots = lot_config(a.index, expiry)
        qty = a.qty or lot * lots
        for sl in a.sl_factors:
            cp, cr = sim_leg(pair["ce"], pair["ce_open"], e_ts, x_ts, sl)
            pp, pr = sim_leg(pair["pe"], pair["pe_open"], e_ts, x_ts, sl)
            if cp is None or pp is None:
                rows.append(dict(base, sl=sl, status="SKIPPED", reason="no_exit_session_bars"))
                continue
            rows.append(dict(base, sl=sl, status="TRADED", reason=f"{cr}/{pr}", strike=pair["strike"],
                             ce_entry=pair["ce_open"], pe_entry=pair["pe_open"], premium=round(pair["ce_open"] + pair["pe_open"], 2),
                             qty=qty, spot=s, gross_pts=round(cp + pp, 4)))

    # ---- expiry-eve, overnight-only, base ----
    days = [e for e in expiries if a.start_date <= e <= min(a.end_date, last_spot) and e in sess_close]
    print(f"{a.index}: {len(days)} expiry days with spot ({days[0]} .. {days[-1]})")
    for e in days:
        d = prev_session(e)
        gap = (sess_open[e] / sess_close[d] - 1) * 100 if d and e in sess_open else None
        extra = dict(gap_pct=round(gap, 3) if gap is not None else None, sessions_to_expiry=0)
        if d is None or d in exp_set:
            # the previous session was itself an expiry: pre-2025 the next contract does not exist yet
            for kind in ("eve", "overnight"):
                rows.append(dict(kind=kind, date=e, entry_day=d, expiry=e, prior_vix=prior_vix(d) if d else None, sl=None,
                                 status="SKIPPED", reason="prev_session_is_expiry", **extra))
        else:
            trade("eve", d, e, e, a.eve_entry, a.exit_time, extra)
            trade("overnight", d, e, e, a.eve_entry, a.base_entry, extra)
        trade("base", e, e, e, a.base_entry, a.exit_time, extra)
    print("  eve / overnight / base done")

    # ---- control: every other night ----
    if not a.no_control:
        n = 0
        for d in sessions:
            if not (a.start_date <= d <= a.end_date) or d in exp_set:
                continue
            nx = next_session(d)
            if nx is None or nx in exp_set:
                continue                                   # nx expiry => that is the eve trade itself
            j = bisect.bisect_right(expiries, nx)
            if j >= len(expiries):
                continue
            expiry = expiries[j]
            ste = bisect.bisect_left(sessions, expiry) - bisect.bisect_left(sessions, nx)
            if expiry > last_spot:
                ste = None
            gap = (sess_open[nx] / sess_close[d] - 1) * 100 if nx in sess_open else None
            trade("control", d, nx, expiry, a.eve_entry, a.exit_time,
                  dict(gap_pct=round(gap, 3) if gap is not None else None, sessions_to_expiry=ste))
            n += 1
            if n % 200 == 0:
                print(f"  control nights: {n}")
                _cache.clear()
        print(f"  control done ({n} nights)")

    brk = 4 * a.brokerage_per_order
    for r in rows:
        if r["status"] == "TRADED":
            r["net"] = round((r["gross_pts"] - 4 * a.slippage_per_order) * r["qty"] - brk, 2)
            r["bps"] = round(r["net"] / r["qty"] / r["spot"] * 1e4, 3)

    base_total = sum(r["net"] for r in rows if r["kind"] == "base" and r["sl"] == 1.5 and r["status"] == "TRADED")
    print(f"validation: base 09:20 sl 1.5 = Rs {base_total:,.2f}; expiry-day script = Rs {cfg['base_total']:,.2f}")

    tag = f"expiry_eve_straddle_{cfg['tag']}{a.tag_suffix}"
    cols = ["kind", "date", "entry_day", "expiry", "sessions_to_expiry", "sl", "status", "reason", "prior_vix", "gap_pct",
            "strike", "ce_entry", "pe_entry", "premium", "qty", "spot", "gross_pts", "net", "bps"]
    with (a.results_dir / f"{tag}_daywise.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    write_summary(a, cfg, rows, days, base_total, a.results_dir / f"{tag}_summary.md")
    print(f"Summary: {a.results_dir / f'{tag}_summary.md'}")


# ----------------------------------------------------------------------------- reporting
def sl_name(sl):
    return "none" if sl >= NO_STOP else f"{sl:.2f}x"


def traded(rows, kind, sl, dates=None):
    out = [r for r in rows if r["kind"] == kind and r["sl"] == sl and r["status"] == "TRADED"]
    if dates is not None:
        out = [r for r in out if r["date"] in dates]
    return sorted(out, key=lambda r: r["date"])


def net_at(r, slip, brk):
    return (r["gross_pts"] - 4 * slip) * r["qty"] - brk


def stat(rs, slip=None, brk=0.0):
    nets = [r["net"] if slip is None else net_at(r, slip, brk) for r in rs]
    if not nets:
        return dict(n=0, net=0.0, dd=0.0, win=0.0, pdd=0.0, bps=0.0, t=0.0, worst=0.0)
    bps = [r["bps"] for r in rs]
    m = sum(bps) / len(bps)
    sd = math.sqrt(sum((x - m) ** 2 for x in bps) / (len(bps) - 1)) if len(bps) > 1 else 0.0
    dd = max_dd(nets)
    return dict(n=len(nets), net=sum(nets), dd=dd, win=100 * sum(x > 0 for x in nets) / len(nets),
                pdd=sum(nets) / dd if dd else float("inf"), bps=m, t=m / (sd / math.sqrt(len(bps))) if sd else 0.0,
                worst=min(nets))


def cagr(net, cap, years):
    end = cap + net
    if end <= 0:
        return -100.0
    return ((end / cap) ** (1 / years) - 1) * 100


def write_summary(a, cfg, rows, days, base_total, path):
    brk = 4 * a.brokerage_per_order
    years = max((datetime.date.fromisoformat(days[-1]) - datetime.date.fromisoformat(days[0])).days / 365.25, 0.1)
    skipped = defaultdict(int)
    for r in rows:
        if r["status"] == "SKIPPED" and r["kind"] in ("eve", "base") and (r["sl"] in (None, a.sl_factors[0])):
            skipped[(r["kind"], r["reason"])] += 1
    q = "base-run sizing (NIFTY ~300 by lot era, SENSEX 100)" if not a.qty else f"fixed {a.qty} per leg"
    L = [f"# Expiry-eve ATM straddle ({a.index})", "",
         f"Generated by `backtesting/python/expiry-day-short-premium/run_expiry_eve_straddle_2020_2026.py --index {a.index}`.", "",
         "## Setup", "",
         f"- {len(days)} expiry days, {days[0]} to {days[-1]}.",
         f"- **eve**: sell the expiring ATM straddle at {a.eve_entry} on the session before expiry, exit {a.exit_time} on expiry day.",
         f"- **overnight**: same entry, exit {a.base_entry} on expiry day — the night on its own.",
         f"- **base**: enter {a.base_entry} on expiry day, exit {a.exit_time} — the existing expiry-day straddle.",
         f"- **control**: every other night — {a.eve_entry} entry on the nearest expiry that does not expire next session, exit {a.exit_time} next session.",
         f"- ATM from the spot 5-minute open at the entry minute, ±{a.strike_search_steps}-strike search for CE/PE within {a.balance_max_diff:.0%}, best pair if none.",
         "- Per-leg resting stop at the stated multiple of entry. A gap past the stop fills at the 09:15 open, not at the stop.",
         f"- Costs: Rs {a.brokerage_per_order:.0f}/order (4 orders), {a.slippage_per_order} pt slippage per fill (headline). Quantity: {q}.",
         f"- CAGR on a Rs {a.capital:,.0f} reference base over {years:.2f} years. VIX = close of the session before entry.",
         f"- Validation: base at 1.50x = Rs {base_total:,.2f} vs expiry-day script Rs {cfg['base_total']:,.2f}.", "",
         "Skipped days (eve / base): " + (", ".join(f"{k} {r}: {v}" for (k, r), v in sorted(skipped.items())) or "none") + ".", ""]

    # 1. headline grid
    L += ["## Results by variant and stop", "",
          "| Variant | Stop | Trades | Net P/L | CAGR | Max DD | Net/DD | Win % | Mean bps | t | Worst day |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for kind in ("eve", "overnight", "base"):
        for sl in a.sl_factors:
            s = stat(traded(rows, kind, sl))
            L.append(f"| {kind} | {sl_name(sl)} | {s['n']} | Rs {s['net']:,.0f} | {cagr(s['net'], a.capital, years):.2f}% | "
                     f"Rs {s['dd']:,.0f} | {s['pdd']:.1f} | {s['win']:.1f}% | {s['bps']:+.2f} | {s['t']:.1f} | Rs {s['worst']:,.0f} |")
    L.append("")

    # 2. matched days
    eve_dates = {r["date"] for r in rows if r["kind"] == "eve" and r["status"] == "TRADED"}
    base_dates = {r["date"] for r in rows if r["kind"] == "base" and r["status"] == "TRADED"}
    m = eve_dates & base_dates
    L += [f"## Matched days ({len(m)} expiry days traded by both)", "",
          "| Stop | eve net | eve DD | base net | base DD | eve − base | eve better on |", "|---|---:|---:|---:|---:|---:|---:|"]
    for sl in a.sl_factors:
        ev, bs = traded(rows, "eve", sl, m), traded(rows, "base", sl, m)
        se, sb = stat(ev), stat(bs)
        bd = {r["date"]: r["net"] for r in bs}
        better = sum(r["net"] > bd[r["date"]] for r in ev) / len(ev) * 100 if ev else 0
        L.append(f"| {sl_name(sl)} | Rs {se['net']:,.0f} | Rs {se['dd']:,.0f} | Rs {sb['net']:,.0f} | Rs {sb['dd']:,.0f} | "
                 f"Rs {se['net'] - sb['net']:,.0f} | {better:.0f}% |")
    L.append("")

    # 3. slippage sweep
    L += ["## Slippage sweep (net P/L, Rs)", "", "| Variant | Stop | " + " | ".join(f"{s} pt" for s in a.slippage_sweep) + " |",
          "|---|---|" + "---:|" * len(a.slippage_sweep)]
    for kind in ("eve", "base", "overnight"):
        for sl in a.sl_factors:
            rs = traded(rows, kind, sl)
            L.append(f"| {kind} | {sl_name(sl)} | " + " | ".join(f"{stat(rs, s, brk)['net']:,.0f}" for s in a.slippage_sweep) + " |")
    L.append("")

    # 4. by year
    for sl in a.sl_factors[:3]:
        L += [f"## By year, stop {sl_name(sl)}", "", "| Year | eve n | eve net | base n | base net | overnight net |", "|---|---:|---:|---:|---:|---:|"]
        for y in sorted({r["date"][:4] for r in rows}):
            ys = {k: [r for r in traded(rows, k, sl) if r["date"][:4] == y] for k in ("eve", "base", "overnight")}
            if not any(ys.values()):
                continue
            L.append(f"| {y} | {len(ys['eve'])} | Rs {stat(ys['eve'])['net']:,.0f} | {len(ys['base'])} | Rs {stat(ys['base'])['net']:,.0f} | "
                     f"Rs {stat(ys['overnight'])['net']:,.0f} |")
        L.append("")

    # 5. gap buckets
    sl0 = a.sl_factors[0]
    L += [f"## Expiry-morning gap (stop {sl_name(sl0)})", "",
          "Gap = expiry-day 09:15 open vs previous session close, absolute %.", "",
          "| Gap | n | eve mean bps | eve net | overnight mean bps | base mean bps | eve gap-stop legs |", "|---|---:|---:|---:|---:|---:|---:|"]
    buckets = [(0, 0.25), (0.25, 0.5), (0.5, 1.0), (1.0, 2.0), (2.0, 99)]
    for lo, hi in buckets:
        pick = lambda k: [r for r in traded(rows, k, sl0) if r["gap_pct"] is not None and lo <= abs(r["gap_pct"]) < hi]
        ev, on, bs = pick("eve"), pick("overnight"), pick("base")
        gs = sum(r["reason"].count("gap_sl") for r in ev)
        L.append(f"| {lo}–{hi if hi < 99 else '+'}% | {len(ev)} | {stat(ev)['bps']:+.2f} | Rs {stat(ev)['net']:,.0f} | "
                 f"{stat(on)['bps']:+.2f} | {stat(bs)['bps']:+.2f} | {gs} |")
    L.append("")

    # 6. VIX bands
    L += [f"## VIX band of the session before entry (stop {sl_name(sl0)}), mean net bps per share", "",
          "| VIX | eve n | eve bps | eve t | base n | base bps | base t |", "|---|---:|---:|---:|---:|---:|---:|"]
    vband = lambda v: next(i for i, (lo, hi) in enumerate(VIX_BANDS) if lo <= v < hi)
    for b, name in enumerate(VIX_NAMES):
        ev = [r for r in traded(rows, "eve", sl0) if r["prior_vix"] is not None and vband(r["prior_vix"]) == b]
        bs = [r for r in traded(rows, "base", sl0) if r["prior_vix"] is not None and vband(r["prior_vix"]) == b]
        se, sb = stat(ev), stat(bs)
        L.append(f"| {name} | {se['n']} | {se['bps']:+.2f} | {se['t']:.1f} | {sb['n']} | {sb['bps']:+.2f} | {sb['t']:.1f} |")
    L.append("")

    # 7. control theta curve
    ctrl = [r for r in rows if r["kind"] == "control" and r["status"] == "TRADED"]
    if ctrl:
        L += ["## Control: is the expiry night special?", "",
              f"Same {a.eve_entry} → next-session {a.exit_time} trade on every other night, grouped by sessions to expiry at exit "
              "(0 = the eve trade itself). Mean net bps of spot per share at headline costs.", "",
              "| Stop | Sessions to expiry at exit | n | Mean bps | t | Win % | Net P/L |", "|---|---|---:|---:|---:|---:|---:|"]
        for sl in a.sl_factors:
            s = stat(traded(rows, "eve", sl))
            L.append(f"| {sl_name(sl)} | **0 (eve)** | {s['n']} | {s['bps']:+.2f} | {s['t']:.1f} | {s['win']:.1f}% | Rs {s['net']:,.0f} |")
            for k in sorted({r["sessions_to_expiry"] for r in ctrl if r["sessions_to_expiry"] is not None}):
                rs = [r for r in traded(rows, "control", sl) if r["sessions_to_expiry"] == k]
                if len(rs) < 10:
                    continue
                s = stat(rs)
                L.append(f"| {sl_name(sl)} | {k} | {s['n']} | {s['bps']:+.2f} | {s['t']:.1f} | {s['win']:.1f}% | Rs {s['net']:,.0f} |")
            s = stat(traded(rows, "control", sl))
            L.append(f"| {sl_name(sl)} | all control nights | {s['n']} | {s['bps']:+.2f} | {s['t']:.1f} | {s['win']:.1f}% | Rs {s['net']:,.0f} |")
        L.append("")

    # 8. worst days
    L += [f"## Ten worst eve trades (stop {sl_name(sl0)})", "",
          "| Expiry | Entry day | Prior VIX | Gap % | Premium | Exit reasons | Net | Same day base net |", "|---|---|---:|---:|---:|---|---:|---:|"]
    bmap = {r["date"]: r["net"] for r in traded(rows, "base", sl0)}
    for r in sorted(traded(rows, "eve", sl0), key=lambda r: r["net"])[:10]:
        bn = bmap.get(r["date"])
        L.append(f"| {r['date']} | {r['entry_day']} | {r['prior_vix'] or 0:.2f} | {r['gap_pct'] if r['gap_pct'] is not None else '–'} | "
                 f"{r['premium']:.1f} | {r['reason']} | Rs {r['net']:,.0f} | {'–' if bn is None else f'Rs {bn:,.0f}'} |")
    L += ["", "## Notes", "",
          "- An overnight short straddle is a carried (NRML) position: it needs full SPAN + exposure margin overnight, "
          "more than the intraday base trade on brokers that give intraday leverage.",
          "- Gap stops fill at the 09:15 open, the first reachable price. Real opening auctions on illiquid strikes can be worse.",
          "- Fills are at the recorded 1-minute open; the slippage sweep shows how much of the edge survives worse fills.", ""]
    path.write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    main()
