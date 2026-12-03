#!/usr/bin/env python3
"""
Expiry-day ATM straddle — the LIVE PLAN sized at one lot, NIFTY + SENSEX on one capital base.

Rules (same as run_expiry_day_entry_target_sweep.py, leg mode, no target):
  * Every weekly expiry day, sell the ATM CE + PE of the expiring contract at --entry-times.
    Centre shifted up to +/-5 strikes for a CE/PE pair within 20%, best pair if none.
  * Independent per-leg resting stop at 1.5x the entry premium (a 50% loss on the leg).
  * Whatever is open is bought back at the 15:20 bar's open.
  * NIFTY 65 qty (Tue expiry), SENSEX 20 qty (Thu expiry); on a day both expire, NIFTY only.
  * Costs: Rs 25/order, 0.5 pt slippage per fill (4 orders/day).

What this script adds over the sweep:
  1. Combined NIFTY + SENSEX book on one capital base: CAGR, max drawdown, losing streaks.
  2. Leg outcome per day: no leg stopped / one leg / both legs, and the P/L of each group.
  3. WHEN stops hit: minutes after entry for every stopped leg and for each day's first stop.
  4. Basket profit target (book both legs when total profit >= X% of premium sold):
       any-time   — includes the loss already taken on a stopped leg
       pre-stop   — only active while neither leg has been stopped; after a stop, hold to 15:20
     Checked on minute closes, filled at the next minute's open.

Validation: 09:20 entry must reproduce the q65/q20 sweep files
(NIFTY Rs 166,625.28, SENSEX Rs 40,747.00); the script prints both.

Output: backtesting/results/expiry-day-short-premium/
  expiry_straddle_live_plan_summary.md
  expiry_straddle_live_plan_daywise.csv    (one row per index x day x entry time, no target)
  expiry_straddle_live_plan_targets.csv    (09:20 basket-target variants, one row per index x day x target)
"""
from __future__ import annotations

import argparse
import csv
import datetime
import statistics
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

IST = "+05:30"
INDEX_CFG = {
    "NIFTY": dict(step=50, prefix="NIFTY", spot="nifty/NIFTY50_INDEX_5m_last_7y.csv",
                  options="NiftyOptions_2020_2026/Options", start="2020-01-01", qty=65,
                  check=166625.28),
    "SENSEX": dict(step=100, prefix="SENSEX", spot="nifty/SENSEX_INDEX_5m_last_7y.csv",
                   options="SensexOptions_2024_2026/Options", start="2024-10-01", qty=20,
                   check=40747.00),
}
BUCKETS = [(0, 30), (30, 60), (60, 90), (90, 120), (120, 180), (180, 240), (240, 999)]


@dataclass
class Bar:
    o: float
    h: float
    l: float
    c: float


def ts(day: str, hhmm: str) -> str:
    return f"{day}T{hhmm}:00{IST}"


def minutes(t: str) -> int:
    return int(t[11:13]) * 60 + int(t[14:16])


def expiry_suffix(d: str) -> str:
    return datetime.datetime.strptime(d, "%Y-%m-%d").strftime("%d_%b_%y").upper()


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


def sim_leg(bars: Dict[str, Bar], entry: float, entry_ts: str, exit_ts: str, sl: float) -> Tuple[float, str, Optional[str]]:
    """Points P/L (before slippage), exit reason, stop timestamp (None if not stopped)."""
    stop = entry * sl
    for t in sorted(k for k in bars if entry_ts <= k <= exit_ts):
        b = bars[t]
        if b.o >= stop:
            return entry - b.o, "gap_sl", t
        if b.h >= stop:
            return entry - stop, "sl", t
    if exit_ts in bars:
        return entry - bars[exit_ts].o, "day_close", None
    earlier = [k for k in bars if k <= exit_ts]
    if earlier:
        return entry - bars[max(earlier)].o, "last_bar", None
    return 0.0, "missing_exit", None


def sim_basket(ce, pe, ce0, pe0, entry_ts, exit_ts, sl, tgt, pre_stop_only) -> Tuple[float, str]:
    """Per-leg resting stops plus a basket target on minute closes, filled at the next open.
    pre_stop_only=True switches the target off once any leg has been stopped."""
    legs = {"ce": dict(b=ce, e=ce0, open=True, pnl=0.0, last=ce0), "pe": dict(b=pe, e=pe0, open=True, pnl=0.0, last=pe0)}
    goal = tgt * (ce0 + pe0)
    times = sorted({k for k in ce if entry_ts <= k <= exit_ts} | {k for k in pe if entry_ts <= k <= exit_ts})
    pending = False
    for t in times:
        if pending:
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
            break
        if tgt > 0:
            active = all(L["open"] for L in legs.values()) if pre_stop_only else any(L["open"] for L in legs.values())
            if active:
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


def parse_args():
    root = Path(__file__).resolve().parents[3]
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", type=Path, default=root, help="repo root holding the data folders")
    p.add_argument("--results-dir", type=Path, default=root / "backtesting/results/expiry-day-short-premium")
    p.add_argument("--entry-times", nargs="+", default=["09:20", "09:45", "10:00", "10:30", "12:00"])
    p.add_argument("--target-entry", default="09:20", help="entry time used for the basket-target study")
    p.add_argument("--targets", type=int, nargs="+", default=[20, 25, 30, 35, 40, 45, 50, 60])
    p.add_argument("--exit-time", default="15:20")
    p.add_argument("--sl-factor", type=float, default=1.50)
    p.add_argument("--balance-max-diff", type=float, default=0.20)
    p.add_argument("--strike-search-steps", type=int, default=5)
    p.add_argument("--brokerage-per-order", type=float, default=25.0)
    p.add_argument("--slippage-per-order", type=float, default=0.50)
    p.add_argument("--nifty-qty", type=int, default=65)
    p.add_argument("--sensex-qty", type=int, default=20)
    p.add_argument("--capital", type=float, default=250000.0, help="one shared capital base for both indices")
    p.add_argument("--end-date", default="2026-12-31")
    a = p.parse_args()
    INDEX_CFG["NIFTY"]["qty"], INDEX_CFG["SENSEX"]["qty"] = a.nifty_qty, a.sensex_qty
    return a


# ----------------------------------------------------------------------------- stats
def book_stats(day_pnl: Dict[str, float], capital: float) -> dict:
    days = sorted(day_pnl)
    eq = pk = capital
    dd = 0.0
    streak = mx = 0
    run = worst_run = 0.0
    for d in days:
        p = day_pnl[d]
        eq += p
        pk = max(pk, eq)
        dd = max(dd, pk - eq)
        if p < 0:
            streak += 1
            run += p
            mx = max(mx, streak)
            worst_run = min(worst_run, run)
        else:
            streak, run = 0, 0.0
    total = sum(day_pnl.values())
    yrs = max((datetime.date.fromisoformat(days[-1]) - datetime.date.fromisoformat(days[0])).days / 365.25, 0.1)
    cagr = ((capital + total) / capital) ** (1 / yrs) - 1 if capital + total > 0 else -1.0
    wins = sum(1 for v in day_pnl.values() if v > 0)
    best = max(day_pnl, key=day_pnl.get)
    worst = min(day_pnl, key=day_pnl.get)
    return dict(n=len(days), net=total, simple=total / yrs / capital, cagr=cagr, dd=dd, streak=mx,
                worst_run=worst_run, win=wins / len(days), best=(day_pnl[best], best), worst=(day_pnl[worst], worst),
                first=days[0], last=days[-1])


def rs(x: float) -> str:
    return f"−Rs {abs(x):,.0f}" if x < 0 else f"Rs {x:,.0f}"


def bucket_label(a: int, b: int) -> str:
    return f"{a}+ min" if b >= 999 else f"{a}–{b} min"


def in_bucket(x: int, a: int, b: int) -> bool:
    return (a < x <= b) or (a == 0 and x == 0)


# ----------------------------------------------------------------------------- main
def main() -> None:
    a = parse_args()
    a.results_dir.mkdir(parents=True, exist_ok=True)
    marks = set(a.entry_times) | {a.target_entry}
    rows: List[dict] = []
    trows: List[dict] = []
    for index, cfg in INDEX_CFG.items():
        od = a.root / cfg["options"]
        spot: Dict[str, Dict[str, float]] = defaultdict(dict)
        with (a.root / cfg["spot"]).open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                hm = r["timestamp"][11:16]
                if hm in marks and r["timestamp"][16:19] == ":00":
                    spot[r["timestamp"][:10]][hm] = float(r["open"])
        days = [d for d in sorted(p.name for p in od.iterdir() if p.is_dir())
                if d in spot and cfg["start"] <= d <= a.end_date]
        print(f"{index}: {len(days)} expiry days ({days[0]} .. {days[-1]})")
        qty = cfg["qty"]
        cost = 4 * a.brokerage_per_order
        for et in sorted(marks):
            for day in days:
                s = spot[day].get(et)
                base = dict(index=index, date=day, entry_time=et)
                if s is None:
                    rows.append(dict(base, status="SKIPPED", reason="missing_spot"))
                    continue
                e_ts, x_ts = ts(day, et), ts(day, a.exit_time)
                atm = int(round(s / cfg["step"]) * cfg["step"])
                pair = select_pair(cfg, od, day, e_ts, atm, a.strike_search_steps, a.balance_max_diff)
                if pair is None:
                    rows.append(dict(base, status="SKIPPED", reason="no_priceable_pair"))
                    continue
                cp, cr, ct = sim_leg(pair["ce"], pair["ce_open"], e_ts, x_ts, a.sl_factor)
                pp, pr, pt = sim_leg(pair["pe"], pair["pe_open"], e_ts, x_ts, a.sl_factor)
                net = (cp + pp - 4 * a.slippage_per_order) * qty - cost
                em = minutes(e_ts)
                if et in a.entry_times:
                    rows.append(dict(base, status="TRADED", reason=f"{cr}/{pr}", strike=pair["strike"],
                                     ce_entry=pair["ce_open"], pe_entry=pair["pe_open"],
                                     balance_ratio=round(pair["ratio"], 3), qty=qty,
                                     ce_stop_min=(minutes(ct) - em) if ct else "", pe_stop_min=(minutes(pt) - em) if pt else "",
                                     legs_stopped=(ct is not None) + (pt is not None), net=round(net, 2)))
                if et == a.target_entry:
                    for tg in [0] + a.targets:
                        for mode in ("any_time", "pre_stop"):
                            if tg == 0 and mode == "pre_stop":
                                continue
                            pts, why = sim_basket(pair["ce"], pair["pe"], pair["ce_open"], pair["pe_open"],
                                                  e_ts, x_ts, a.sl_factor, tg / 100.0, mode == "pre_stop")
                            trows.append(dict(index=index, date=day, target=tg, mode=mode if tg else "none",
                                              exit=why, net=round((pts - 4 * a.slippage_per_order) * qty - cost, 2)))
    # ---- validation ----
    for index, cfg in INDEX_CFG.items():
        tot = sum(r["net"] for r in rows if r["index"] == index and r["entry_time"] == "09:20" and r["status"] == "TRADED")
        if "09:20" in a.entry_times and cfg["qty"] in (65, 20):
            print(f"validation {index} 09:20: Rs {tot:,.2f} vs sweep Rs {cfg['check']:,.2f}")

    cols = ["index", "date", "entry_time", "status", "reason", "strike", "ce_entry", "pe_entry", "balance_ratio",
            "qty", "ce_stop_min", "pe_stop_min", "legs_stopped", "net"]
    with (a.results_dir / "expiry_straddle_live_plan_daywise.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    with (a.results_dir / "expiry_straddle_live_plan_targets.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["index", "date", "target", "mode", "exit", "net"])
        w.writeheader()
        for r in trows:
            w.writerow(r)
    write_summary(a, rows, trows)


def combined(rows: List[dict], et: str, scope: str) -> List[dict]:
    """Traded rows for one entry time; 'Combined' keeps NIFTY and drops SENSEX on NIFTY expiry days."""
    traded = [r for r in rows if r["entry_time"] == et and r["status"] == "TRADED"]
    if scope != "Combined":
        return [r for r in traded if r["index"] == scope]
    nifty_days = {r["date"] for r in traded if r["index"] == "NIFTY"}
    return [r for r in traded if r["index"] == "NIFTY" or r["date"] not in nifty_days]


def write_summary(a, rows: List[dict], trows: List[dict]) -> None:
    L: List[str] = []
    P = L.append
    P("# Expiry-day straddle — live plan (1 lot, NIFTY + SENSEX, shared capital)\n")
    P("Generated by `backtesting/python/expiry-day-short-premium/run_expiry_straddle_live_plan.py`.\n")
    P("## Setup\n")
    P(f"- Sell the ATM straddle of the expiring weekly contract; per-leg resting stop at {a.sl_factor:g}x premium; exit {a.exit_time}.")
    P(f"- NIFTY {INDEX_CFG['NIFTY']['qty']} qty, SENSEX {INDEX_CFG['SENSEX']['qty']} qty. On a day both expire, NIFTY only (Combined).")
    P(f"- Costs: Rs {a.brokerage_per_order:g}/order, {a.slippage_per_order:g} pt slippage per fill. No STT/exchange/GST.")
    P(f"- Capital base Rs {a.capital:,.0f} (one shared base). Stops fill at the stop price — optimistic; see the family doc.\n")
    skipped = [r for r in rows if r["status"] != "TRADED" and r["entry_time"] == a.entry_times[0]]
    P(f"Skipped days at {a.entry_times[0]} (data, not the balance filter — the fallback never skips): "
      + ", ".join(f"{r['index']} {r['date']} ({r['reason']})" for r in skipped) + "\n")

    P("## Entry time comparison\n")
    P("| Entry | Scope | Days | Win % | Net | Per year (simple) | CAGR | Max DD | Longest losing run | Worst run | Best day | Worst day |")
    P("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for et in a.entry_times:
        for scope in ("Combined", "NIFTY", "SENSEX"):
            rs_ = combined(rows, et, scope)
            if not rs_:
                continue
            dp: Dict[str, float] = defaultdict(float)
            for r in rs_:
                dp[r["date"]] += r["net"]
            s = book_stats(dp, a.capital)
            P(f"| {et} | {scope} | {s['n']} | {s['win']:.1%} | {rs(s['net'])} | {s['simple']:.1%} | {s['cagr']:.1%} | "
              f"{rs(s['dd'])} | {s['streak']} | {rs(s['worst_run'])} | {rs(s['best'][0])} ({s['best'][1]}) | {rs(s['worst'][0])} ({s['worst'][1]}) |")
    P("")
    for et in a.entry_times:
        rs_ = combined(rows, et, "Combined")
        yr: Dict[str, float] = defaultdict(float)
        for r in rs_:
            yr[r["date"][:4]] += r["net"]
        P(f"- {et} combined by year: " + ", ".join(f"{k} {rs(v)}" for k, v in sorted(yr.items())))
    P("")

    P("## Leg outcomes — how many legs were stopped each day\n")
    P("| Entry | Scope | No leg stopped | Net | Avg | One leg | Net | Avg | Win % | Both legs | Net | Avg |")
    P("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for et in a.entry_times:
        for scope in ("Combined", "NIFTY", "SENSEX"):
            rs_ = combined(rows, et, scope)
            g = {k: [r["net"] for r in rs_ if r["legs_stopped"] == k] for k in (0, 1, 2)}
            n = len(rs_)
            cells = []
            for k in (0, 1, 2):
                v = g[k]
                cells += [f"{len(v)} ({len(v) / n:.0%})", rs(sum(v)), rs(sum(v) / len(v)) if v else "–"]
                if k == 1:
                    cells.append(f"{sum(1 for x in v if x > 0) / len(v):.0%}" if v else "–")
            P(f"| {et} | {scope} | " + " | ".join(cells) + " |")
    P("\nOne-stop days carry the strategy (the surviving leg decays to ~0); both-stop days are where the drawdown comes from.\n")

    P("## When stops hit\n")
    P("Each day counted once, in the bucket of its FIRST stop (share of all traded days; 'none' = no stop).\n")
    hdr = [bucket_label(x, y) for x, y in BUCKETS] + ["none"]
    P("| Entry | Scope | " + " | ".join(hdr) + " | Median first stop |")
    P("|---|---|" + "---:|" * (len(hdr) + 1))
    for et in a.entry_times:
        for scope in ("Combined", "NIFTY", "SENSEX"):
            rs_ = combined(rows, et, scope)
            n = len(rs_)
            firsts = [min(x for x in (r["ce_stop_min"], r["pe_stop_min"]) if x != "") if r["legs_stopped"] else None for r in rs_]
            cells = [f"{sum(1 for f in firsts if f is not None and in_bucket(f, x, y)) / n:.1%}" for x, y in BUCKETS]
            cells.append(f"{sum(1 for f in firsts if f is None) / n:.1%}")
            fs = [f for f in firsts if f is not None]
            P(f"| {et} | {scope} | " + " | ".join(cells) + f" | {statistics.median(fs):.0f} min |")
    P("")
    et = a.entry_times[0]
    rs_ = combined(rows, et, "Combined")
    both = [r for r in rs_ if r["legs_stopped"] == 2]
    if both:
        f1 = [min(r["ce_stop_min"], r["pe_stop_min"]) for r in both]
        f2 = [max(r["ce_stop_min"], r["pe_stop_min"]) for r in both]
        P(f"Both-stop days at {et} (Combined, {len(both)} days): first stop median {statistics.median(f1):.0f} min, "
          f"latest first stop {max(f1)} min; second stop median {statistics.median(f2):.0f} min after entry.\n")

    P(f"## Basket profit target ({a.target_entry} entry, Combined)\n")
    P("`any_time`: book both legs once total profit (incl. a stopped leg's loss) >= X% of premium sold.  ")
    P("`pre_stop`: same, but only while neither leg has been stopped; after a stop, hold to the exit time.\n")
    nifty_days = {r["date"] for r in trows if r["index"] == "NIFTY"}
    tsel = [r for r in trows if r["index"] == "NIFTY" or r["date"] not in nifty_days]
    base = {(r["index"], r["date"]): r["net"] for r in tsel if r["target"] == 0}
    P("| Target | Mode | Net | CAGR | Max DD | Days target hit | Avg on hit days | Change vs holding on hit days |")
    P("|---:|---|---:|---:|---:|---:|---:|---:|")
    for mode in ("none", "any_time", "pre_stop"):
        for tg in ([0] if mode == "none" else a.targets):
            sel = [r for r in tsel if r["target"] == tg and r["mode"] == mode]
            if not sel:
                continue
            dp: Dict[str, float] = defaultdict(float)
            for r in sel:
                dp[r["date"]] += r["net"]
            s = book_stats(dp, a.capital)
            hit = [r for r in sel if r["exit"] == "basket_tgt"]
            diff = sum(r["net"] - base[(r["index"], r["date"])] for r in hit)
            avg = rs(sum(r["net"] for r in hit) / len(hit)) if hit else "–"
            P(f"| {tg}% | {mode} | {rs(s['net'])} | {s['cagr']:.1%} | {rs(s['dd'])} | {len(hit)} ({len(hit) / len(sel):.0%}) | {avg} | {rs(diff)} |")
    P("\nEvery target trails holding to the exit: a 1.5x stop caps a one-sided day at ~25% of premium, so 40–50% is"
      " reached mainly on no-stop days — the best days — and the target cuts them short.\n")
    path = a.results_dir / "expiry_straddle_live_plan_summary.md"
    path.write_text("\n".join(L), encoding="utf-8")
    print(f"Summary: {path}")


if __name__ == "__main__":
    main()
