#!/usr/bin/env python3
"""
Pre-expiry intraday ATM straddle: sell the NEAREST weekly contract's ATM
straddle N sessions before its expiry (default N = 1, the day before expiry),
close everything the same session. NIFTY 2020-2026 or SENSEX 2024-2026.

With --dte 0 this is exactly the expiry-day straddle of
run_expiry_day_straddle_strangle_2020_2026.py (--balance-fallback); the script
prints that check. Passing several --dte values runs them all in one go.

Grid: entry time x per-leg stop factor (resting stop at factor x leg entry;
99 = no stop). Exit at --exit-time on the same session.

Strike selection: ATM = spot open of the 5-minute bar starting at the entry
minute; centre shifted up to +/-5 strikes until CE/PE are within 20%; best pair
if none. Options fill at the 1-minute bar open of the entry minute.

Fills (no lookahead): a bar opening beyond the stop fills at its open, a bar
trading through it fills at the stop price; exit at the exit minute's open, or
the latest earlier bar of the same session. Brokerage per order (4 orders) and
slippage per fill are applied in reporting, so the slippage sweep re-uses paths.

Walk-forward: for each year Y, the (entry, stop) cell with the best mean net
bps on years before Y is traded in Y. Compared with the fixed 09:20 / 1.5x cell.

Sizing: base-run quantity (NIFTY ~300 by lot era, SENSEX 100) for the headline
tables and bps; --one-lot-qty (default NIFTY 65, SENSEX 20) for a rupee view
of the live 1-lot plan.

Output: backtesting/results/expiry-day-short-premium/
  pre_expiry_straddle_dte<N>_<index>_summary.md / _daywise.csv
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
                  tag="nifty_2020_2026", base_total=894850.01, one_lot=65),
    "SENSEX": dict(step=100, prefix="SENSEX", spot="nifty/SENSEX_INDEX_5m_last_7y.csv",
                   options="SensexOptions_2024_2026/Options", start="2024-10-01",
                   tag="sensex_2024_2026", base_total=234135.00, one_lot=20),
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


def ts(day: str, hhmm: str) -> str:
    return f"{day}T{hhmm}:00{IST}"


def expiry_suffix(d: str) -> str:
    return datetime.datetime.strptime(d, "%Y-%m-%d").strftime("%d_%b_%y").upper()


def lot_config(index: str, expiry: str) -> Tuple[int, int]:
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


def sim_leg(contract, entry: float, entry_ts: str, exit_ts: str, sl: float) -> Tuple[float, str]:
    """Points P/L (before slippage) for one short leg, same session, resting stop."""
    bars, keys = contract
    i0, i1 = bisect.bisect_left(keys, entry_ts), bisect.bisect_right(keys, exit_ts)
    stop = entry * sl
    for k in keys[i0:i1]:
        b = bars[k]
        if b.o >= stop:
            return entry - b.o, "sl_open"
        if b.h >= stop:
            return entry - stop, "sl"
    if exit_ts in bars:
        return entry - bars[exit_ts].o, "time"
    return entry - bars[keys[i1 - 1]].o, "time_last_bar"   # i1 > i0: entry bar exists


# ----------------------------------------------------------------------------- main
def parse_args():
    root = Path(__file__).resolve().parents[3]
    p = argparse.ArgumentParser(description="Intraday ATM straddle N sessions before the nearest weekly expiry (default: the day before expiry).")
    p.add_argument("--index", choices=sorted(INDEX_CFG), default="NIFTY")
    p.add_argument("--dte", type=int, nargs="+", default=[1], help="sessions before expiry; 0 = expiry day")
    p.add_argument("--spot-file", type=Path, default=None)
    p.add_argument("--options-dir", type=Path, default=None)
    p.add_argument("--vix-file", type=Path, default=root / "backtesting/data/india_vix_daily.csv")
    p.add_argument("--results-dir", type=Path, default=root / "backtesting/results/expiry-day-short-premium")
    p.add_argument("--entry-times", nargs="+", default=["09:20", "10:30", "12:00"])
    p.add_argument("--sl-factors", type=float, nargs="+", default=[1.3, 1.5, 1.8, 2.0, NO_STOP])
    p.add_argument("--base-entry", default="09:20", help="reference cell entry")
    p.add_argument("--base-sl", type=float, default=1.5, help="reference cell stop")
    p.add_argument("--exit-time", default="15:20")
    p.add_argument("--balance-max-diff", type=float, default=0.20)
    p.add_argument("--strike-search-steps", type=int, default=5)
    p.add_argument("--brokerage-per-order", type=float, default=25.0)
    p.add_argument("--slippage-per-order", type=float, default=0.50)
    p.add_argument("--slippage-sweep", type=float, nargs="+", default=[0.0, 0.5, 1.0, 2.0])
    p.add_argument("--one-lot-qty", type=int, default=None, help="quantity for the 1-lot rupee view (default NIFTY 65, SENSEX 20)")
    p.add_argument("--capital", type=float, default=1106950.0, help="reference base for base-run sizing CAGR")
    p.add_argument("--one-lot-capital", type=float, default=250000.0, help="reference base for the 1-lot view")
    p.add_argument("--start-date", default=None)
    p.add_argument("--end-date", default="2026-12-31")
    a = p.parse_args()
    cfg = INDEX_CFG[a.index]
    a.spot_file = a.spot_file or root / cfg["spot"]
    a.options_dir = a.options_dir or root / cfg["options"]
    a.start_date = a.start_date or cfg["start"]
    a.one_lot_qty = a.one_lot_qty or cfg["one_lot"]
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

    marks = set(a.entry_times)
    spot: Dict[str, Dict[str, float]] = defaultdict(dict)
    with a.spot_file.open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            d, hm = r["timestamp"][:10], r["timestamp"][11:16]
            spot[d].setdefault("_", 0)
            if hm in marks:
                spot[d][hm] = float(r["open"])
    sessions = sorted(spot)
    last_spot = sessions[-1]
    expiries = sorted(p.name for p in a.options_dir.iterdir() if p.is_dir())
    exp_set = set(expiries)
    brk = 4 * a.brokerage_per_order

    for dte in a.dte:
        _cache.clear()
        rows = []
        n_exp = 0
        for e in expiries:
            if not (a.start_date <= e <= min(a.end_date, last_spot)) or e not in spot:
                continue
            n_exp += 1
            ie = bisect.bisect_left(sessions, e)
            if ie - dte < 0:
                continue
            d = sessions[ie - dte]
            base = dict(date=d, expiry=e, dte=dte, weekday=datetime.date.fromisoformat(d).strftime("%a"), prior_vix=prior_vix(d))
            # the trade day must sit after the previous expiry (else the contract may not exist yet / a nearer one is live)
            if dte > 0 and any(x in exp_set for x in sessions[ie - dte:ie]):
                rows.append(dict(base, entry_time=None, sl=None, status="SKIPPED", reason="another_expiry_in_between_or_on_day"))
                continue
            lot, lots = lot_config(a.index, e)
            qty = lot * lots
            for et in a.entry_times:
                s = spot[d].get(et)
                if s is None:
                    rows.append(dict(base, entry_time=et, sl=None, status="SKIPPED", reason="missing_spot"))
                    continue
                atm = int(round(s / cfg["step"]) * cfg["step"])
                e_ts, x_ts = ts(d, et), ts(d, a.exit_time)
                pair = select_pair(cfg, a.options_dir, e, e_ts, atm, a.strike_search_steps, a.balance_max_diff)
                if pair is None:
                    rows.append(dict(base, entry_time=et, sl=None, status="SKIPPED", reason="no_priceable_pair"))
                    continue
                for sl in a.sl_factors:
                    cp, cr = sim_leg(pair["ce"], pair["ce_open"], e_ts, x_ts, sl)
                    pp, pr = sim_leg(pair["pe"], pair["pe_open"], e_ts, x_ts, sl)
                    g = cp + pp
                    net = (g - 4 * a.slippage_per_order) * qty - brk
                    net1 = (g - 4 * a.slippage_per_order) * a.one_lot_qty - brk
                    rows.append(dict(base, entry_time=et, sl=sl, status="TRADED", reason=f"{cr}/{pr}", strike=pair["strike"],
                                     premium=round(pair["ce_open"] + pair["pe_open"], 2), qty=qty, spot=s,
                                     gross_pts=round(g, 4), net=round(net, 2), net_1lot=round(net1, 2),
                                     bps=round(net / qty / s * 1e4, 3)))
        print(f"{a.index} dte {dte}: {n_exp} expiries, "
              f"{len({r['date'] for r in rows if r['status'] == 'TRADED'})} trade days")
        if dte == 0:
            chk = sum(r["net"] for r in rows if r["status"] == "TRADED" and r["entry_time"] == "09:20" and r["sl"] == 1.5)
            print(f"  validation: dte 0, 09:20, 1.5x = Rs {chk:,.2f}; expiry-day script = Rs {cfg['base_total']:,.2f}")
        tag = f"pre_expiry_straddle_dte{dte}_{cfg['tag']}"
        cols = ["date", "weekday", "expiry", "dte", "entry_time", "sl", "status", "reason", "prior_vix", "strike", "premium",
                "qty", "spot", "gross_pts", "net", "net_1lot", "bps"]
        with (a.results_dir / f"{tag}_daywise.csv").open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            for r in rows:
                w.writerow(r)
        write_summary(a, cfg, dte, rows, n_exp, a.results_dir / f"{tag}_summary.md")
        print(f"  summary: {a.results_dir / f'{tag}_summary.md'}")


# ----------------------------------------------------------------------------- reporting
def sl_name(sl):
    return "none" if sl >= NO_STOP else f"{sl:.1f}x"


def cell(rows, et, sl):
    return sorted((r for r in rows if r["status"] == "TRADED" and r["entry_time"] == et and r["sl"] == sl), key=lambda r: r["date"])


def stat(rs, key="net"):
    nets = [r[key] for r in rs]
    if not nets:
        return dict(n=0, net=0.0, dd=0.0, win=0.0, pdd=0.0, bps=0.0, t=0.0, worst=0.0, neg_years=0, years=0)
    b = [r["bps"] for r in rs]
    m = sum(b) / len(b)
    sd = math.sqrt(sum((x - m) ** 2 for x in b) / (len(b) - 1)) if len(b) > 1 else 0.0
    dd = max_dd(nets)
    yr = defaultdict(float)
    for r in rs:
        yr[r["date"][:4]] += r[key]
    return dict(n=len(nets), net=sum(nets), dd=dd, win=100 * sum(x > 0 for x in nets) / len(nets),
                pdd=sum(nets) / dd if dd else float("inf"), bps=m, t=m / (sd / math.sqrt(len(b))) if sd else 0.0,
                worst=min(nets), neg_years=sum(v < 0 for v in yr.values()), years=len(yr))


def cagr(net, cap, years):
    end = cap + net
    return -100.0 if end <= 0 else ((end / cap) ** (1 / years) - 1) * 100


def walk_forward(rows, ets, sls):
    by = defaultdict(dict)
    for r in rows:
        if r["status"] == "TRADED":
            by[r["date"]][(r["entry_time"], r["sl"])] = r
    dates = sorted(by)
    years = sorted({d[:4] for d in dates})
    picked, choice = [], {}
    for y in years[1:]:
        train = [d for d in dates if d < f"{y}-01-01"]
        best, bm = None, -1e9
        for et in ets:
            for sl in sls:
                v = [by[d][(et, sl)]["bps"] for d in train if (et, sl) in by[d]]
                if len(v) >= 20 and sum(v) / len(v) > bm:
                    best, bm = (et, sl), sum(v) / len(v)
        choice[y] = best
        if best:
            picked += [by[d][best] for d in dates if d[:4] == y and best in by[d]]
    return picked, choice, years[0]


def write_summary(a, cfg, dte, rows, n_exp, path):
    tr = [r for r in rows if r["status"] == "TRADED"]
    days = sorted({r["date"] for r in tr})
    years = (datetime.date.fromisoformat(days[-1]) - datetime.date.fromisoformat(days[0])).days / 365.25 if days else 1
    skips = defaultdict(int)
    for r in rows:
        if r["status"] == "SKIPPED" and (r["entry_time"] in (None, a.base_entry)):
            skips[r["reason"]] += 1
    wd = defaultdict(int)
    for d in days:
        wd[datetime.date.fromisoformat(d).strftime("%a")] += 1
    label = "expiry day" if dte == 0 else f"{dte} session{'s' if dte > 1 else ''} before expiry"
    L = [f"# Pre-expiry intraday ATM straddle — {label} ({a.index})", "",
         f"Generated by `backtesting/python/expiry-day-short-premium/run_pre_expiry_straddle_2020_2026.py --index {a.index} --dte {dte}`.", "",
         "## Setup", "",
         f"- {n_exp} expiries; {len(days)} trade days ({days[0]} to {days[-1]}). Weekdays: "
         + ", ".join(f"{k} {v}" for k, v in sorted(wd.items(), key=lambda kv: -kv[1])) + ".",
         f"- Sell the nearest weekly ATM straddle ({label}), exit {a.exit_time} the same session. "
         f"±{a.strike_search_steps}-strike search for CE/PE within {a.balance_max_diff:.0%}, best pair if none.",
         f"- Per-leg resting stop at factor × entry (1.5x = stop when a leg is 50% against). "
         f"Costs Rs {a.brokerage_per_order:.0f}/order × 4, {a.slippage_per_order} pt per fill.",
         f"- Base-run sizing (NIFTY ~300 by lot era, SENSEX 100); CAGR on Rs {a.capital:,.0f}. "
         f"1-lot view: {a.one_lot_qty} qty on Rs {a.one_lot_capital:,.0f}.",
         "- Skipped (at the reference entry): " + (", ".join(f"{k} {v}" for k, v in skips.items()) or "none") + ".", ""]

    # grid
    L += ["## Grid: entry time × stop (base-run sizing)", "",
          "| Entry | Stop | Trades | Net P/L | CAGR | Max DD | Net/DD | Win % | Mean bps | t | Losing years | Worst day |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for et in a.entry_times:
        for sl in a.sl_factors:
            s = stat(cell(rows, et, sl))
            ref = " **(ref)**" if et == a.base_entry and sl == a.base_sl else ""
            L.append(f"| {et}{ref} | {sl_name(sl)} | {s['n']} | Rs {s['net']:,.0f} | {cagr(s['net'], a.capital, years):.2f}% | "
                     f"Rs {s['dd']:,.0f} | {s['pdd']:.1f} | {s['win']:.1f}% | {s['bps']:+.2f} | {s['t']:.1f} | "
                     f"{s['neg_years']}/{s['years']} | Rs {s['worst']:,.0f} |")
    L.append("")

    # walk-forward
    wf, choice, y0 = walk_forward(rows, a.entry_times, a.sl_factors)
    ref = [r for r in cell(rows, a.base_entry, a.base_sl) if r["date"][:4] > y0]
    sw, sr = stat(wf), stat(ref)
    L += [f"## Walk-forward ({int(y0) + 1} on)", "",
          "Each year trades the cell with the best mean bps on all earlier years (min 20 trades). "
          "This is the honest number; the best grid cell above is in-sample.", "",
          "| Book | Trades | Net P/L | Max DD | Mean bps | t | Losing years |", "|---|---:|---:|---:|---:|---:|---:|",
          f"| walk-forward pick | {sw['n']} | Rs {sw['net']:,.0f} | Rs {sw['dd']:,.0f} | {sw['bps']:+.2f} | {sw['t']:.1f} | {sw['neg_years']}/{sw['years']} |",
          f"| fixed {a.base_entry} / {sl_name(a.base_sl)} | {sr['n']} | Rs {sr['net']:,.0f} | Rs {sr['dd']:,.0f} | {sr['bps']:+.2f} | {sr['t']:.1f} | {sr['neg_years']}/{sr['years']} |",
          "", "Picks: " + ", ".join(f"{y} → {c[0]} / {sl_name(c[1])}" if c else f"{y} → none" for y, c in sorted(choice.items())), ""]

    # by year for reference + a few cells
    show = [(a.base_entry, a.base_sl)] + [(et, sl) for et in a.entry_times for sl in a.sl_factors
                                           if (et, sl) != (a.base_entry, a.base_sl) and sl in (1.3, 1.8) and et in ("09:20", "12:00")]
    L += ["## By year (net P/L, base-run sizing)", "", "| Year | " + " | ".join(f"{et} / {sl_name(sl)}" for et, sl in show) + " |",
          "|---|" + "---:|" * len(show)]
    for y in sorted({d[:4] for d in days}):
        L.append(f"| {y} | " + " | ".join(f"Rs {stat([r for r in cell(rows, et, sl) if r['date'][:4] == y])['net']:,.0f}" for et, sl in show) + " |")
    L.append("")

    # slippage
    L += ["## Slippage sweep (net P/L, base-run sizing)", "", "| Cell | " + " | ".join(f"{s} pt" for s in a.slippage_sweep) + " |",
          "|---|" + "---:|" * len(a.slippage_sweep)]
    for et, sl in show:
        rs = cell(rows, et, sl)
        L.append(f"| {et} / {sl_name(sl)} | " + " | ".join(
            f"{sum((r['gross_pts'] - 4 * s) * r['qty'] - 4 * a.brokerage_per_order for r in rs):,.0f}" for s in a.slippage_sweep) + " |")
    L.append("")

    # VIX
    vb = lambda v: next(i for i, (lo, hi) in enumerate(VIX_BANDS) if lo <= v < hi)
    rs = cell(rows, a.base_entry, a.base_sl)
    L += [f"## VIX band (prior close), {a.base_entry} / {sl_name(a.base_sl)}", "", "| VIX | n | Mean bps | t | Net P/L |", "|---|---:|---:|---:|---:|"]
    for b, name in enumerate(VIX_NAMES):
        s = stat([r for r in rs if r["prior_vix"] is not None and vb(r["prior_vix"]) == b])
        L.append(f"| {name} | {s['n']} | {s['bps']:+.2f} | {s['t']:.1f} | Rs {s['net']:,.0f} |")
    L.append("")

    # 1-lot view
    L += [f"## 1-lot view ({a.one_lot_qty} qty, Rs {a.one_lot_capital:,.0f} base)", "",
          "| Cell | Net P/L | CAGR | Max DD | Worst day |", "|---|---:|---:|---:|---:|"]
    for et, sl in show:
        s = stat(cell(rows, et, sl), "net_1lot")
        L.append(f"| {et} / {sl_name(sl)} | Rs {s['net']:,.0f} | {cagr(s['net'], a.one_lot_capital, years):.2f}% | Rs {s['dd']:,.0f} | Rs {s['worst']:,.0f} |")
    L += ["", "## Notes", "",
          "- bps = net ÷ qty ÷ spot × 10,000, comparable across lot-size eras and index levels.",
          "- Fills are at recorded 1-minute opens; flat Rs 25/order, not the full statutory model.",
          "- The grid has 15 cells; picking the best one flatters it. Use the walk-forward row.", ""]
    path.write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    main()
