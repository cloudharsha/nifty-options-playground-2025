#!/usr/bin/env python3
"""
Expiry-day ATM straddle — entry-time and profit-target sweep, plus a VIX-based
target rule. NIFTY 2020-2026 or SENSEX 2024-2026 (--index).

Base strategy (identical to run_expiry_day_straddle_strangle_2020_2026.py with
--balance-fallback, offset 0):
  * expiry days only; sell the ATM CE + PE of the expiring contract
  * centre shifted up to +/-5 strikes until CE/PE are within 20%; best pair if none
  * independent stop per leg at 150% of its entry price
  * anything open is closed at 15:20

What this script varies
  ENTRY TIME   09:20 (base) ... 14:30. ATM = spot open of the 5-minute bar that
               starts at the entry time; options fill at the 1-minute bar open.
  TARGET       profit target as a % of the premium sold (0 = none).
    leg        a resting BUY-LIMIT per leg at (1 - target) x that leg's entry.
               Still needs no monitoring: stop and target are both resting orders.
    combined   exit both open legs when the position's total profit reaches
               target x (CE + PE premium). Checked on each minute's CLOSE and
               filled at the NEXT minute's open (needs a broker/platform basket
               target or a watcher).
  VIX RULE     target chosen per India VIX band from the PRIOR session's close,
               fitted walk-forward: rules for year Y use expiry days before Y only.

Fill conventions (no lookahead)
  * Stop: a bar opening beyond the stop fills at that open; a bar trading
    through it fills at the stop price (resting order).
  * Leg target: a bar opening below the limit fills at that open; a bar trading
    through it fills at the limit price.
  * When one minute touches both stop and target, the STOP is assumed first.
  * Slippage is charged on every fill, brokerage per order (4 orders per day).

Validation: entry 09:20 with no target must reproduce the base script's total;
the script prints both numbers.

Output: backtesting/results/expiry-day-short-premium/
  expiry_day_entry_target_sweep_<index>_summary.md
  expiry_day_entry_target_sweep_<index>_daywise.csv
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
VIX_BANDS = [(0, 14), (14, 20), (20, 999)]
VIX_NAMES = ["<14", "14-20", "20+"]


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


_cache: Dict[Path, Optional[Dict[str, Bar]]] = {}


def load_contract(path: Path) -> Optional[Dict[str, Bar]]:
    if path in _cache:
        return _cache[path]
    if not path.exists():
        _cache[path] = None
        return None
    rows = {}
    with path.open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows[r["timestamp"]] = Bar(float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"]))
    _cache[path] = rows or None
    return _cache[path]


def select_pair(cfg, options_dir: Path, day: str, entry_ts: str, base_atm: int, steps: int, max_diff: float):
    """Centre shift 0, +1, -1, ... strikes; first pair within max_diff, else best (fallback)."""
    suffix, best = expiry_suffix(day), None
    for k in [0] + [s for i in range(1, steps + 1) for s in (i, -i)]:
        centre = base_atm + k * cfg["step"]
        ce = load_contract(options_dir / day / f"{cfg['prefix']}_{centre}_CE_{suffix}.csv")
        pe = load_contract(options_dir / day / f"{cfg['prefix']}_{centre}_PE_{suffix}.csv")
        if not ce or not pe or entry_ts not in ce or entry_ts not in pe:
            continue
        co, po = ce[entry_ts].o, pe[entry_ts].o
        if co <= 0 or po <= 0:
            continue
        cand = dict(strike=centre, ce=ce, pe=pe, ce_open=co, pe_open=po, ratio=min(co, po) / max(co, po))
        if cand["ratio"] >= 1 - max_diff:
            return cand
        if best is None or cand["ratio"] > best["ratio"]:
            best = cand
    return best


# ----------------------------------------------------------------------------- simulation
def sim_leg_mode(bars: Dict[str, Bar], entry: float, entry_ts: str, exit_ts: str,
                 sl: float, tgt: float, slip: float) -> Tuple[float, str]:
    """Points P/L (before slippage) and exit reason for one leg with resting stop + optional target."""
    stop = entry * sl
    limit = entry * (1 - tgt) if tgt > 0 else None
    for t in sorted(k for k in bars if entry_ts <= k <= exit_ts):
        b = bars[t]
        if b.o >= stop:
            return entry - b.o, "gap_sl"
        if b.h >= stop:
            return entry - stop, "sl"
        if limit is not None:
            if b.o <= limit:
                return entry - b.o, "gap_tgt"
            if b.l <= limit:
                return entry - limit, "tgt"
    if exit_ts in bars:
        return entry - bars[exit_ts].o, "day_close"
    earlier = [k for k in bars if k <= exit_ts]
    if earlier:
        return entry - bars[max(earlier)].o, "last_bar"
    return 0.0, "missing_exit"


def sim_combined(ce: Dict[str, Bar], pe: Dict[str, Bar], ce0: float, pe0: float, entry_ts: str,
                 exit_ts: str, sl: float, tgt: float) -> Tuple[float, str]:
    """Total points (before slippage) with per-leg resting stops and a basket target on closes."""
    legs = {"ce": dict(b=ce, e=ce0, open=True, pnl=0.0, last=ce0), "pe": dict(b=pe, e=pe0, open=True, pnl=0.0, last=pe0)}
    goal = tgt * (ce0 + pe0)
    times = sorted({k for k in ce if entry_ts <= k <= exit_ts} | {k for k in pe if entry_ts <= k <= exit_ts})
    pending = False
    for t in times:
        if pending:  # target seen on the previous close -> exit at this minute's open
            for L in legs.values():
                if L["open"]:
                    px = L["b"][t].o if t in L["b"] else L["last"]
                    L["pnl"], L["open"] = L["e"] - px, False
            return legs["ce"]["pnl"] + legs["pe"]["pnl"], "basket_tgt"
        for L in legs.values():
            if not L["open"] or t not in L["b"]:
                continue
            b, stop = L["b"][t], L["e"] * sl
            if b.o >= stop:
                L["pnl"], L["open"] = L["e"] - b.o, False
            elif b.h >= stop:
                L["pnl"], L["open"] = L["e"] - stop, False
            else:
                L["last"] = b.c
        if t == exit_ts:
            break                                   # remaining legs close at the exit bar's open below
        if tgt > 0 and any(L["open"] for L in legs.values()):
            mtm = sum(L["pnl"] if not L["open"] else L["e"] - L["last"] for L in legs.values())
            if mtm >= goal:
                pending = True
    for L in legs.values():
        if L["open"]:
            if exit_ts in L["b"]:
                px = L["b"][exit_ts].o
            else:
                earlier = [k for k in L["b"] if k <= exit_ts]
                px = L["b"][max(earlier)].o if earlier else L["e"]
            L["pnl"], L["open"] = L["e"] - px, False
    return legs["ce"]["pnl"] + legs["pe"]["pnl"], "day_close"


# ----------------------------------------------------------------------------- main
def parse_args():
    root = Path(__file__).resolve().parents[3]
    p = argparse.ArgumentParser(description="Expiry-day straddle: entry-time x profit-target sweep and a VIX-based target rule.")
    p.add_argument("--index", choices=sorted(INDEX_CFG), default="NIFTY")
    p.add_argument("--spot-file", type=Path, default=None, help="default depends on --index")
    p.add_argument("--options-dir", type=Path, default=None, help="default depends on --index")
    p.add_argument("--vix-file", type=Path, default=root / "backtesting/data/india_vix_daily.csv")
    p.add_argument("--results-dir", type=Path, default=root / "backtesting/results/expiry-day-short-premium")
    p.add_argument("--entry-times", nargs="+", default=["09:20", "10:30", "12:00", "13:00", "13:30", "14:00", "14:30"])
    p.add_argument("--targets", type=int, nargs="+", default=[0, 20, 30, 40, 50, 60, 70, 80],
                   help="profit targets in %% of premium sold; 0 = no target")
    p.add_argument("--modes", nargs="+", choices=["leg", "combined"], default=["leg", "combined"])
    p.add_argument("--exit-time", default="15:20")
    p.add_argument("--sl-factor", type=float, default=1.50)
    p.add_argument("--balance-max-diff", type=float, default=0.20)
    p.add_argument("--strike-search-steps", type=int, default=5)
    p.add_argument("--brokerage-per-order", type=float, default=25.0)
    p.add_argument("--slippage-per-order", type=float, default=0.50)
    p.add_argument("--capital", type=float, default=1106950.0, help="reporting base (modelled peak margin of the base run)")
    p.add_argument("--qty", type=int, default=0,
                   help="fixed quantity per leg on every day (e.g. 65 NIFTY, 20 SENSEX); 0 = the base run's sizing")
    p.add_argument("--tag-suffix", default="", help="appended to output file names, e.g. _q65")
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

    vix = []
    with a.vix_file.open(newline="") as fh:
        vix = [(r["date"], float(r["close"])) for r in csv.DictReader(fh)]
    vd = [d for d, _ in vix]

    def prior_vix(d):
        i = bisect.bisect_left(vd, d) - 1
        return vix[i][1] if i >= 0 and d <= vd[-1] else None

    # spot open at each entry time
    marks = {f"T{t}:00": t for t in a.entry_times}
    spot: Dict[str, Dict[str, float]] = defaultdict(dict)
    with a.spot_file.open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            m = r["timestamp"][10:19]
            if m in marks:
                spot[r["timestamp"][:10]][marks[m]] = float(r["open"])
    expiries = sorted(p.name for p in a.options_dir.iterdir() if p.is_dir())
    days = [d for d in expiries if d in spot and a.start_date <= d <= a.end_date]
    print(f"{a.index}: {len(days)} expiry days with spot data ({days[0]} .. {days[-1]})")

    brokerage = 4 * a.brokerage_per_order
    rows = []          # long-format day results
    for et in a.entry_times:
        for day in days:
            s = spot[day].get(et)
            v = prior_vix(day)
            base = dict(date=day, entry_time=et, prior_vix=v)
            if s is None:
                for mode in a.modes:
                    for tg in a.targets:
                        rows.append(dict(base, mode=mode, target=tg, status="SKIPPED", reason="missing_spot", net=0.0))
                continue
            atm = int(round(s / cfg["step"]) * cfg["step"])
            e_ts, x_ts = ts(day, et), ts(day, a.exit_time)
            pair = select_pair(cfg, a.options_dir, day, e_ts, atm, a.strike_search_steps, a.balance_max_diff)
            if pair is None:
                for mode in a.modes:
                    for tg in a.targets:
                        rows.append(dict(base, mode=mode, target=tg, status="SKIPPED", reason="no_priceable_pair", net=0.0))
                continue
            lot, lots = lot_config(a.index, day)
            qty = a.qty or lot * lots
            premium = pair["ce_open"] + pair["pe_open"]
            for mode in a.modes:
                for tg in a.targets:
                    f = tg / 100.0
                    if mode == "leg":
                        cp, cr = sim_leg_mode(pair["ce"], pair["ce_open"], e_ts, x_ts, a.sl_factor, f, a.slippage_per_order)
                        pp, pr = sim_leg_mode(pair["pe"], pair["pe_open"], e_ts, x_ts, a.sl_factor, f, a.slippage_per_order)
                        pts, reason = cp + pp, f"{cr}/{pr}"
                    else:
                        pts, reason = sim_combined(pair["ce"], pair["pe"], pair["ce_open"], pair["pe_open"], e_ts, x_ts, a.sl_factor, f)
                    pts -= 4 * a.slippage_per_order          # 2 legs x (entry + exit)
                    net = pts * qty - brokerage
                    rows.append(dict(base, mode=mode, target=tg, status="TRADED", reason=reason, strike=pair["strike"],
                                     premium=round(premium, 2), qty=qty, spot=s, net=round(net, 2),
                                     bps=net / qty / s * 1e4))
        print(f"  entry {et} done")

    # ---- validation against the base script ----
    base_total = sum(r["net"] for r in rows if r["entry_time"] == "09:20" and r["mode"] == "leg" and r["target"] == 0 and r["status"] == "TRADED")
    print(f"validation: 09:20, no target = Rs {base_total:,.2f}; base script = Rs {cfg['base_total']:,.2f}")

    tag = f"expiry_day_entry_target_sweep_{cfg['tag']}{a.tag_suffix}"
    with (a.results_dir / f"{tag}_daywise.csv").open("w", newline="", encoding="utf-8") as fh:
        cols = ["date", "entry_time", "mode", "target", "status", "reason", "prior_vix", "strike", "premium", "qty", "spot", "net"]
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)

    write_summary(a, cfg, rows, days, base_total, a.results_dir / f"{tag}_summary.md")
    print(f"Summary: {a.results_dir / f'{tag}_summary.md'}")


# ----------------------------------------------------------------------------- reporting
def series(rows, et, mode, tg):
    return [r for r in rows if r["entry_time"] == et and r["mode"] == mode and r["target"] == tg and r["status"] == "TRADED"]


def stat(rs):
    nets = [r["net"] for r in sorted(rs, key=lambda r: r["date"])]
    if not nets:
        return dict(n=0, net=0, dd=0, win=0, pdd=0)
    dd = max_dd(nets)
    return dict(n=len(nets), net=sum(nets), dd=dd, win=100 * sum(x > 0 for x in nets) / len(nets),
                pdd=(sum(nets) / dd) if dd else float("inf"))


def band(v):
    return next(i for i, (lo, hi) in enumerate(VIX_BANDS) if lo <= v < hi)


def vix_rule_walkforward(rows, et, mode, targets, first_test_year):
    """Per VIX band, pick the target with the best mean bps on PRIOR years; trade it this year."""
    by = defaultdict(dict)   # date -> target -> row
    for r in rows:
        if r["entry_time"] == et and r["mode"] == mode and r["status"] == "TRADED" and r["prior_vix"] is not None:
            by[r["date"]][r["target"]] = r
    dates = sorted(by)
    picked, choices = [], defaultdict(dict)
    for y in sorted({d[:4] for d in dates}):
        if int(y) < first_test_year:
            continue
        train = [d for d in dates if d < f"{y}-01-01"]
        for b in range(len(VIX_BANDS)):
            tr = [d for d in train if band(by[d][targets[0]]["prior_vix"]) == b]
            if len(tr) < 10:
                choices[y][b] = 0                 # no evidence -> no target
                continue
            means = {t: sum(by[d][t]["bps"] for d in tr) / len(tr) for t in targets}
            choices[y][b] = max(means, key=means.get)
        for d in dates:
            if d[:4] == y:
                t = choices[y][band(by[d][targets[0]]["prior_vix"])]
                picked.append(by[d][t])
    return picked, choices


def fixed_walkforward(rows, et, mode, targets, first_test_year):
    """Same as above but one target for all bands (fair comparison for the VIX rule)."""
    by = defaultdict(dict)
    for r in rows:
        if r["entry_time"] == et and r["mode"] == mode and r["status"] == "TRADED" and r["prior_vix"] is not None:
            by[r["date"]][r["target"]] = r
    dates = sorted(by)
    picked = []
    for y in sorted({d[:4] for d in dates}):
        if int(y) < first_test_year:
            continue
        train = [d for d in dates if d < f"{y}-01-01"]
        if len(train) < 10:
            t = 0
        else:
            means = {t: sum(by[d][t]["bps"] for d in train) / len(train) for t in targets}
            t = max(means, key=means.get)
        picked += [by[d][t] for d in dates if d[:4] == y]
    return picked


def write_summary(a, cfg, rows, days, base_total, path):
    L = [f"# Expiry-day straddle — entry time x profit target x VIX ({a.index})", "",
         f"Generated by `backtesting/python/expiry-day-short-premium/run_expiry_day_entry_target_sweep.py --index {a.index}`.", "",
         "## Setup", "",
         f"- {len(days)} expiry days, {days[0]} to {days[-1]}. Sell the ATM straddle of the expiring contract at the entry time; "
         f"centre shifted up to ±{a.strike_search_steps} strikes for a CE/PE pair within {a.balance_max_diff:.0%}, best pair if none.",
         f"- Stop {a.sl_factor:.2f}x per leg (resting), exit {a.exit_time}. Costs: Rs {a.brokerage_per_order:.0f}/order, "
         f"{a.slippage_per_order} pt slippage per fill. Quantity as the base run (NIFTY ~300, SENSEX 100).",
         "- **leg** target: resting buy-limit per leg at (1 − target) × entry — still no monitoring.",
         "- **combined** target: exit both legs when total profit ≥ target × premium sold, checked on minute closes, "
         "filled at the next minute's open — needs a basket target or a watcher.",
         "- When a minute touches both a stop and a target the stop is assumed first.",
         f"- Validation: 09:20, no target = Rs {base_total:,.2f} vs base script Rs {cfg['base_total']:,.2f}.", ""]

    for mode in a.modes:
        L += [f"## Net P/L by entry time × target ({mode} target), Rs lakh", "",
              "| Entry | " + " | ".join("none" if t == 0 else f"{t}%" for t in a.targets) + " |",
              "|---|" + "---:|" * len(a.targets)]
        for et in a.entry_times:
            L.append(f"| {et} | " + " | ".join(f"{stat(series(rows, et, mode, t))['net'] / 1e5:.2f}" for t in a.targets) + " |")
        L += ["", f"Max drawdown, Rs lakh ({mode})", "",
              "| Entry | " + " | ".join("none" if t == 0 else f"{t}%" for t in a.targets) + " |",
              "|---|" + "---:|" * len(a.targets)]
        for et in a.entry_times:
            L.append(f"| {et} | " + " | ".join(f"{stat(series(rows, et, mode, t))['dd'] / 1e5:.2f}" for t in a.targets) + " |")
        L.append("")

    # entry-time detail, no target
    L += ["## Entry time, no target", "", "| Entry | Trades | Net | Max DD | P/DD | Win % | Avg premium (pts) |", "|---|---:|---:|---:|---:|---:|---:|"]
    for et in a.entry_times:
        rs = series(rows, et, "leg", 0)
        s = stat(rs)
        prem = sum(r["premium"] for r in rs) / len(rs) if rs else 0
        L.append(f"| {et} | {s['n']} | Rs {s['net']:,.0f} | Rs {s['dd']:,.0f} | {s['pdd']:.1f} | {s['win']:.1f}% | {prem:.1f} |")

    # VIX x target (mean bps)
    first_year = int(days[0][:4]) + 1
    L += ["", "## Target by VIX band (prior close), mean net bps of spot per share", "",
          "In-sample view: which target worked in which band. bps = net ÷ qty ÷ spot × 10,000.", ""]
    for mode in a.modes:
        for et in a.entry_times:
            L += [f"**{mode}, entry {et}**", "", "| VIX | n | " + " | ".join("none" if t == 0 else f"{t}%" for t in a.targets) + " |",
                  "|---|---:|" + "---:|" * len(a.targets)]
            for b, name in enumerate(VIX_NAMES):
                cells, n = [], 0
                for t in a.targets:
                    rs = [r for r in series(rows, et, mode, t) if r["prior_vix"] is not None and band(r["prior_vix"]) == b]
                    n = len(rs)
                    cells.append(f"{sum(r['bps'] for r in rs) / n:+.1f}" if n else "–")
                L.append(f"| {name} | {n} | " + " | ".join(cells) + " |")
            L.append("")

    # walk-forward comparison
    L += [f"## Walk-forward ({first_year} on): VIX-based target vs one fixed target vs no target", "",
          "Each year's choice uses only earlier expiry days. 'Fixed' picks the single best target on prior years; "
          "'VIX-based' picks one target per VIX band (<14 / 14-20 / 20+) on prior years.", "",
          "| Mode | Entry | No target | Fixed (walk-fwd) | VIX-based (walk-fwd) | DD none | DD fixed | DD VIX |",
          "|---|---|---:|---:|---:|---:|---:|---:|"]
    wf_detail = []
    for mode in a.modes:
        for et in a.entry_times:
            none = [r for r in series(rows, et, mode, 0) if r["date"][:4] >= str(first_year) and r["prior_vix"] is not None]
            fx = fixed_walkforward(rows, et, mode, a.targets, first_year)
            vx, ch = vix_rule_walkforward(rows, et, mode, a.targets, first_year)
            s0, s1, s2 = stat(none), stat(fx), stat(vx)
            L.append(f"| {mode} | {et} | Rs {s0['net']:,.0f} | Rs {s1['net']:,.0f} | Rs {s2['net']:,.0f} | "
                     f"Rs {s0['dd']:,.0f} | Rs {s1['dd']:,.0f} | Rs {s2['dd']:,.0f} |")
            wf_detail.append((mode, et, ch))
    L += ["", "### VIX-based target chosen each year (walk-forward)", "",
          "| Mode | Entry | Year | " + " | ".join(VIX_NAMES) + " |", "|---|---|---|" + "---:|" * len(VIX_NAMES)]
    for mode, et, ch in wf_detail:
        if et not in ("09:20", "13:00", "14:00"):
            continue
        for y in sorted(ch):
            L.append(f"| {mode} | {et} | {y} | " + " | ".join(("none" if ch[y][b] == 0 else f"{ch[y][b]}%") for b in range(len(VIX_NAMES))) + " |")
    L += ["", "## Notes", "",
          "- Grid results are in-sample: picking the best cell of a 7 × 8 grid flatters it. Trust the walk-forward table.",
          "- Later entries collect less premium (theta has already decayed), so the same % target is fewer rupees.",
          "- The combined target is not a resting order. Without a basket-target feature it needs someone watching.", ""]
    path.write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    main()
