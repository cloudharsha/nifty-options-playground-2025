#!/usr/bin/env python3
"""
Heads & Tails on NON-EXPIRY days only — NIFTY weekly, 2020-2026.

Same mechanics as run_heads_tails_nifty.py:
  09:30  sell ONE ATM leg (CE or PE) of the nearest NIFTY weekly.
         Stop = entry x (1 + SL), target = entry x (1 - T) (or no target).
  If the stop fills BEFORE 12:00 -> sell the OPPOSITE leg at 12:00, same rules.
  Exit anything open at 15:20.

What is new:
  * Every session is tagged nifty_expiry / sensex_expiry (SENSEX weekly from
    Oct 2024) / plain. The headline runs use plain days only, because the live
    plan already trades expiry days with a straddle.
  * The first leg is picked three ways: coin flip (5 seeds, as the original),
    'trend' (sell PE if spot 09:30 open >= 09:15 open, else CE: sell the side
    the morning is moving away from) and 'counter' (the opposite).
  * Grid: stop 20/30/40/50 %, target 50 % or none, noon re-entry on/off.
  * Two cost models per run:
      flat  — Rs 25/order + 0.5 pt per fill at ~300 qty (the original's model;
              used to reproduce the original Rs 6,75,007.56 for seed 42).
      full  — 1 lot (NIFTY lot by expiry era), Rs 20/order + exchange + SEBI +
              option STT by era + stamp + GST, 0.5 pt per fill.
  * Walk-forward: each year picks the (SL, target, re-entry, side) cell with the
    best mean full-cost bps over prior years (deterministic sides only).

Fill rules are the original's (audited clean): a bar opening through the stop
or target fills at its open; otherwise a bar trading through it fills at the
level (resting order). Stop is checked before target inside a bar.
"""
from __future__ import annotations

import argparse
import bisect
import csv
import datetime
import random
from collections import defaultdict
from pathlib import Path
from statistics import mean, pstdev
from typing import Dict, List, Optional, Tuple

IST = "+05:30"
SEEDS = [42, 137, 2025, 777, 1984]
SL_GRID = [0.20, 0.30, 0.40, 0.50]
TGT_GRID = [0.50, None]
SIDES = ["trend", "counter"] + [f"seed{s}" for s in SEEDS]
OPT_STT = [(datetime.date(2023, 3, 31), 0.000500), (datetime.date(2024, 9, 30), 0.000625),
           (datetime.date(2026, 3, 31), 0.001000), (datetime.date(9999, 12, 31), 0.001500)]


def parse_args():
    root = Path(__file__).resolve().parents[3]
    p = argparse.ArgumentParser(description="Heads & Tails single-leg ATM short with noon re-entry, NIFTY, non-expiry days.")
    p.add_argument("--spot-file", type=Path, default=root / "nifty/NIFTY50_INDEX_5m_last_7y.csv")
    p.add_argument("--options-dir", type=Path, default=root / "NiftyOptions_2020_2026/Options")
    p.add_argument("--sensex-options-dir", type=Path, default=root / "SensexOptions_2024_2026/Options",
                   help="only used for the SENSEX expiry calendar")
    p.add_argument("--results-dir", type=Path, default=root / "backtesting/results/heads-tails")
    p.add_argument("--entry-time", default="09:30")
    p.add_argument("--noon-time", default="12:00")
    p.add_argument("--exit-time", default="15:20")
    p.add_argument("--slippage-per-order", type=float, default=0.5)
    p.add_argument("--flat-brokerage-per-order", type=float, default=25.0)
    p.add_argument("--brokerage-per-order", type=float, default=20.0)
    p.add_argument("--opt-exchange-rate", type=float, default=0.0003503)
    p.add_argument("--sebi-rate", type=float, default=0.000001)
    p.add_argument("--opt-stamp-rate", type=float, default=0.00003)
    p.add_argument("--gst-rate", type=float, default=0.18)
    p.add_argument("--capital-flat", type=float, default=500000.0, help="base for the ~300 qty runs (original)")
    p.add_argument("--capital-1lot", type=float, default=250000.0, help="base for the 1-lot runs")
    p.add_argument("--start-date", default="2020-01-01")
    p.add_argument("--end-date", default="2026-12-31")
    return p.parse_args()


# ---------------------------------------------------------------- helpers
def ts(day: str, hm: str) -> str:
    return f"{day}T{hm}:00{IST}"


def round_to_50(x: float) -> int:
    rem = x % 50
    base = int(x - rem)
    return base if rem < 25 else base + 50


def lot_config(expiry: str) -> Tuple[int, int]:
    d = datetime.date.fromisoformat(expiry)
    if d <= datetime.date(2021, 10, 6): return 75, 4
    if d <= datetime.date(2024, 4, 25): return 50, 6
    if d <= datetime.date(2024, 11, 21): return 25, 12
    if d <= datetime.date(2025, 12, 30): return 75, 4
    return 65, 5


def stt_rate(day: str) -> float:
    d = datetime.date.fromisoformat(day)
    return next(r for cut, r in OPT_STT if d <= cut)


def order_cost(a, price: float, qty: int, sell: bool, day: str) -> float:
    turn = max(price, 0.0) * qty
    exch = a.opt_exchange_rate * turn
    sebi = a.sebi_rate * turn
    stt = stt_rate(day) * turn if sell else 0.0
    stamp = 0.0 if sell else a.opt_stamp_rate * turn
    return a.brokerage_per_order + exch + sebi + stt + stamp + a.gst_rate * (a.brokerage_per_order + exch + sebi)


_cache: Dict[Path, Optional[dict]] = {}


def load_contract(path: Path) -> Optional[dict]:
    if path in _cache:
        return _cache[path]
    if not path.exists():
        _cache[path] = None
        return None
    bars = {}
    with path.open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            bars[r["timestamp"]] = (float(r["open"]), float(r["high"]), float(r["low"]))
    _cache[path] = {"bars": bars, "keys": sorted(bars)} if bars else None
    return _cache[path]


def resolve_sell_leg(c: dict, entry: float, t0: str, t1: str, sl: float, tgt: Optional[float]):
    """Original heads-tails resolution. Returns (exit_ts, exit_px, reason)."""
    slp = entry * (1 + sl)
    tp = entry * (1 - tgt) if tgt is not None else None
    keys = c["keys"]
    i = bisect.bisect_left(keys, t0)
    j = bisect.bisect_right(keys, t1)
    for k in keys[i:j]:
        o, h, l = c["bars"][k]
        if o >= slp:
            return k, o, "gap_sl"
        if tp is not None and o <= tp:
            return k, o, "gap_target"
        if h >= slp:
            return k, slp, "sl"
        if tp is not None and l <= tp:
            return k, tp, "target"
    if t1 in c["bars"]:
        return t1, c["bars"][t1][0], "day_close"
    if j > 0 and keys[j - 1][:10] == t1[:10]:
        return keys[j - 1], c["bars"][keys[j - 1]][0], "last_candle"
    return t1, entry, "missing_exit"


# ---------------------------------------------------------------- load
def load_days(a):
    spot = defaultdict(dict)
    with a.spot_file.open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            hm = r["timestamp"][11:16]
            if hm in ("09:15", a.entry_time):
                spot[r["timestamp"][:10]].setdefault(hm, float(r["open"]))
    trading_days = sorted(spot)
    expiries = sorted(p.name for p in a.options_dir.iterdir() if p.is_dir())
    nifty_exp = set(expiries)
    sensex_exp = {p.name for p in a.sensex_options_dir.iterdir() if p.is_dir() and p.name >= "2024-10-01"} \
        if a.sensex_options_dir.exists() else set()

    days, skipped = [], defaultdict(int)
    for d in trading_days:
        if not (a.start_date <= d <= a.end_date):
            continue
        if datetime.date.fromisoformat(d).weekday() >= 5:
            continue
        s = spot[d]
        if a.entry_time not in s:
            skipped["missing_spot"] += 1
            continue
        k = bisect.bisect_left(expiries, d)
        if k >= len(expiries):
            skipped["no_expiry"] += 1
            continue
        exp = expiries[k]
        lot, nlots = lot_config(exp)
        atm = round_to_50(s[a.entry_time])
        suf = datetime.date.fromisoformat(exp).strftime("%d_%b_%y").upper()
        ce = load_contract(a.options_dir / exp / f"NIFTY_{atm}_CE_{suf}.csv")
        pe = load_contract(a.options_dir / exp / f"NIFTY_{atm}_PE_{suf}.csv")
        if ce is None or pe is None:
            skipped["missing_contract"] += 1
            continue
        te, tn, tx = ts(d, a.entry_time), ts(d, a.noon_time), ts(d, a.exit_time)
        if te not in ce["bars"] or te not in pe["bars"]:
            skipped["missing_entry_candle"] += 1
            continue
        tag = "nifty_expiry" if d in nifty_exp else ("sensex_expiry" if d in sensex_exp else "plain")
        # sessions to expiry, counted on the spot calendar (0 = expiry day)
        dte = bisect.bisect_left(trading_days, exp) - bisect.bisect_left(trading_days, d)
        days.append(dict(
            date=d, year=d[:4], weekday=datetime.date.fromisoformat(d).strftime("%a"), tag=tag, expiry=exp,
            dte=dte, atm=atm, spot=s[a.entry_time], up=(s[a.entry_time] >= s.get("09:15", s[a.entry_time])),
            lot=lot, qty_flat=lot * nlots, te=te, tn=tn, tx=tx,
            c={"CE": ce, "PE": pe},
            e={"CE": ce["bars"][te][0], "PE": pe["bars"][te][0]},
            n={"CE": ce["bars"].get(tn, (0.0,))[0], "PE": pe["bars"].get(tn, (0.0,))[0]},
        ))
    return days, skipped


# ---------------------------------------------------------------- simulate
def leg_costs(a, dd, entry, exit_px, reason):
    pts = entry - exit_px
    slip = 2 * a.slippage_per_order
    flat = (pts - slip) * dd["qty_flat"] - 2 * a.flat_brokerage_per_order
    q = dd["lot"]
    full = (pts - slip) * q - order_cost(a, entry - a.slippage_per_order, q, True, dd["date"]) \
        - order_cost(a, exit_px + a.slippage_per_order, q, False, dd["date"])
    return pts, flat, full


def sim_day(a, dd, first: str, sl: float, tgt: Optional[float], reentry: bool) -> dict:
    out = dict(first=first, m_reason="", m_pts=0.0, m_flat=0.0, m_full=0.0,
               second=False, s_reason="", s_pts=0.0, s_flat=0.0, s_full=0.0)
    ex_ts, ex_px, reason = resolve_sell_leg(dd["c"][first], dd["e"][first], dd["te"], dd["tx"], sl, tgt)
    out["m_reason"] = reason
    out["m_pts"], out["m_flat"], out["m_full"] = leg_costs(a, dd, dd["e"][first], ex_px, reason)
    opp = "PE" if first == "CE" else "CE"
    if reentry and "sl" in reason and ex_ts < dd["tn"] and dd["n"][opp] > 0:
        s_ts, s_px, s_reason = resolve_sell_leg(dd["c"][opp], dd["n"][opp], dd["tn"], dd["tx"], sl, tgt)
        out["second"] = True
        out["s_reason"] = s_reason
        out["s_pts"], out["s_flat"], out["s_full"] = leg_costs(a, dd, dd["n"][opp], s_px, s_reason)
    out["flat"] = out["m_flat"] + out["s_flat"]
    out["full"] = out["m_full"] + out["s_full"]
    out["bps"] = out["full"] / dd["lot"] / dd["spot"] * 1e4
    return out


def run_cell(a, days, side: str, sl, tgt, reentry) -> List[dict]:
    """Coin flips are drawn over ALL loaded days in order (like the original), so a
    seed's choice on a given date does not depend on which days are filtered later."""
    rng = random.Random(int(side[4:])) if side.startswith("seed") else None
    res = []
    for dd in days:
        if rng is not None:
            first = rng.choice(["CE", "PE"])
        elif side == "trend":
            first = "PE" if dd["up"] else "CE"
        else:
            first = "CE" if dd["up"] else "PE"
        r = sim_day(a, dd, first, sl, tgt, reentry)
        r["dd"] = dd
        res.append(r)
    return res


def stats(rows: List[dict], key: str) -> dict:
    eq = peak = mdd = 0.0
    for r in rows:
        eq += r[key]
        peak = max(peak, eq)
        mdd = max(mdd, peak - eq)
    n = len(rows)
    vals = [r[key] for r in rows]
    bps = [r["bps"] for r in rows]
    sd = pstdev(bps) if n > 1 else 0.0
    return dict(n=n, net=eq, dd=mdd, win=(sum(v > 0 for v in vals) / n * 100) if n else 0.0,
                bps=mean(bps) if n else 0.0, t=(mean(bps) / sd * n ** 0.5) if sd else 0.0,
                second=sum(r["second"] for r in rows),
                second_full=sum(r["s_full"] for r in rows), second_flat=sum(r["s_flat"] for r in rows))


def cagr(net, cap, d0, d1) -> float:
    yrs = (datetime.date.fromisoformat(d1) - datetime.date.fromisoformat(d0)).days / 365.25
    b = 1 + net / cap
    return -100.0 if b <= 0 else (b ** (1 / yrs) - 1) * 100


def rs(x: float) -> str:
    s = f"{abs(x):,.0f}"
    return ("−Rs " if x < 0 else "Rs ") + s


def cell_name(sl, tgt, re):
    return f"SL {sl*100:.0f}% / {'T 50%' if tgt else 'no target'} / {'re-entry' if re else 'no re-entry'}"


# ---------------------------------------------------------------- main
def main():
    a = parse_args()
    a.results_dir.mkdir(parents=True, exist_ok=True)
    days, skipped = load_days(a)
    print(f"Loaded {len(days)} days; skipped {dict(skipped)}")
    years = sorted({d["year"] for d in days})
    d0, d1 = days[0]["date"], days[-1]["date"]

    cells = [(sl, tgt, re) for sl in SL_GRID for tgt in TGT_GRID for re in (True, False)]
    results = {}  # (sl,tgt,re,side) -> list over all days
    for c in cells:
        for side in SIDES:
            results[c + (side,)] = run_cell(a, days, side, *c)

    plain = lambda rows: [r for r in rows if r["dd"]["tag"] == "plain"]
    seeds = [s for s in SIDES if s.startswith("seed")]

    # --- validation against the original (all days, SL20/T50/re-entry, seed 42, flat)
    orig = results[(0.20, 0.50, True, "seed42")]
    val = sum(r["flat"] for r in orig)

    L = []
    w = L.append
    w("# Heads & Tails on non-expiry days — NIFTY weekly, 2020–2026")
    w("")
    w("Script: `backtesting/python/heads-tails/run_heads_tails_non_expiry_2020_2026.py`")
    w("")
    w("## Rules")
    w("")
    w(f"- {a.entry_time}: sell one ATM leg (CE or PE) of the nearest NIFTY weekly. Stop = entry × (1 + SL); target = entry × 0.5, or none.")
    w(f"- If the stop fills before {a.noon_time}, sell the opposite ATM leg (same strike, same expiry) at {a.noon_time} with the same stop/target. Stop at/after {a.noon_time} = done.")
    w(f"- Exit anything open at {a.exit_time}.")
    w("- First leg: coin flip (5 seeds, as the original), **trend** (sell PE if the 09:30 spot open ≥ 09:15 open, else CE — sell the side the morning moves away from) or **counter** (the opposite).")
    w("- **Plain day** = neither a NIFTY expiry nor (from Oct 2024) a SENSEX expiry. The live plan trades expiry days with a straddle; this tests the days it leaves free.")
    w(f"- Flat costs: Rs {a.flat_brokerage_per_order:.0f}/order + {a.slippage_per_order} pt/fill at ~300 qty (the original's sizing), base Rs {a.capital_flat:,.0f}.")
    w(f"- Full costs: 1 lot (NIFTY lot by expiry era: 75/50/25/75/65), Rs {a.brokerage_per_order:.0f}/order + exchange + SEBI + option STT by era (0.05/0.0625/0.1/0.15%) + stamp + GST, {a.slippage_per_order} pt/fill, base Rs {a.capital_1lot:,.0f}.")
    w(f"- Sessions loaded {len(days)} ({d0} → {d1}); skipped {dict(skipped)}.")
    w("")
    w("## Validation")
    w("")
    w(f"All days, SL 20% / T 50% / re-entry, seed 42, flat costs: **{rs(val)}** "
      f"(original `heads_tails_nifty_summary.md` run 1: Rs 6,75,008). "
      f"{'Matches.' if abs(val - 675007.56) < 1 else 'DOES NOT MATCH — check before reading on.'}")
    w("")

    # --- split of the ORIGINAL rule by day type
    w("## Where the original's money came from (all days, flat costs, ~300 qty)")
    w("")
    w("| Cell | Day type | Sessions | Mean of 5 seeds | Seed range | Avg max DD |")
    w("|---|---|---:|---:|---|---:|")
    for c in [(0.20, 0.50, True), (0.40, None, True)]:
        for tag in ["nifty_expiry", "sensex_expiry", "plain", "all"]:
            nets, dds = [], []
            for s in seeds:
                rows = results[c + (s,)]
                rows = rows if tag == "all" else [r for r in rows if r["dd"]["tag"] == tag]
                st = stats(rows, "flat")
                nets.append(st["net"]); dds.append(st["dd"])
            w(f"| {cell_name(*c)} | {tag} | {len(rows)} | {rs(mean(nets))} | {rs(min(nets))} … {rs(max(nets))} | {rs(mean(dds))} |")
    w("")

    # --- the grid on plain days
    w("## Plain days — full grid")
    w("")
    w("Random = mean of the 5 seeds (DD = mean of the seeds' drawdowns). Full = 1 lot, full costs. "
      "bps = net per share / spot × 10⁴, comparable across lot-size eras.")
    w("")
    w("| Cell | Side | Flat ~300 qty net | Flat DD | 1-lot full net | 1-lot DD | Mean bps | t | Win% | 2nd trades | 2nd-trade net (1 lot) |")
    w("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    grid_rows = []
    for c in cells:
        for side in ["random", "trend", "counter"]:
            if side == "random":
                sts_f = [stats(plain(results[c + (s,)]), "flat") for s in seeds]
                sts_1 = [stats(plain(results[c + (s,)]), "full") for s in seeds]
                agg = dict(fn=mean(x["net"] for x in sts_f), fd=mean(x["dd"] for x in sts_f),
                           n=mean(x["net"] for x in sts_1), d=mean(x["dd"] for x in sts_1),
                           bps=mean(x["bps"] for x in sts_1), t=mean(x["t"] for x in sts_1),
                           win=mean(x["win"] for x in sts_1), sec=mean(x["second"] for x in sts_1),
                           secn=mean(x["second_full"] for x in sts_1))
            else:
                sf = stats(plain(results[c + (side,)]), "flat")
                s1 = stats(plain(results[c + (side,)]), "full")
                agg = dict(fn=sf["net"], fd=sf["dd"], n=s1["net"], d=s1["dd"], bps=s1["bps"], t=s1["t"],
                           win=s1["win"], sec=s1["second"], secn=s1["second_full"])
            grid_rows.append((c, side, agg))
            w(f"| {cell_name(*c)} | {side} | {rs(agg['fn'])} | {rs(agg['fd'])} | {rs(agg['n'])} | {rs(agg['d'])} | "
              f"{agg['bps']:+.2f} | {agg['t']:.1f} | {agg['win']:.1f}% | {agg['sec']:.0f} | {rs(agg['secn'])} |")
    w("")

    # --- by year for the original cell and the best deterministic cell
    best = max((g for g in grid_rows if g[1] != "random"), key=lambda g: g[2]["n"])
    best_rand = max((g for g in grid_rows if g[1] == "random"), key=lambda g: g[2]["n"])
    w(f"Best deterministic cell (1-lot full net): **{cell_name(*best[0])} / {best[1]}** — {rs(best[2]['n'])}, DD {rs(best[2]['d'])}. "
      f"Best random cell: **{cell_name(*best_rand[0])}** — {rs(best_rand[2]['n'])} (5-seed mean). "
      f"Picked in-sample from {len(grid_rows)} rows; see the walk-forward below.")
    w("")

    def year_table(label, keyset):
        w(f"### By year — {label} (plain days, 1 lot, full costs)")
        w("")
        w("| Year | Sessions | " + " | ".join(k[1] for k in keyset) + " |")
        w("|---|---:|" + "---:|" * len(keyset))
        for y in years:
            cells_out = []
            n = 0
            for c, side in keyset:
                if side == "random":
                    v = mean(sum(r["full"] for r in plain(results[c + (s,)]) if r["dd"]["year"] == y) for s in seeds)
                else:
                    rr = [r for r in plain(results[c + (side,)]) if r["dd"]["year"] == y]
                    n = len(rr)
                    v = sum(r["full"] for r in rr)
                cells_out.append(rs(v))
            w(f"| {y} | {n} | " + " | ".join(cells_out) + " |")
        w("")

    for c in dict.fromkeys([(0.20, 0.50, True), (0.40, None, True), best[0]]):
        year_table(cell_name(*c), [(c, "random"), (c, "trend"), (c, "counter")])

    # --- DTE and weekday breakdown for original cell, random mean, and best
    def breakdown(label, c, side, keyf, order):
        w(f"### By {label} — {cell_name(*c)} / {side} (plain days, 1 lot, full costs)")
        w("")
        w("| Bucket | Sessions | Net | Mean bps |")
        w("|---|---:|---:|---:|")
        src = [results[c + (s,)] for s in seeds] if side == "random" else [results[c + (side,)]]
        for b in order:
            nets, bps, n = [], [], 0
            for rows in src:
                rr = [r for r in plain(rows) if keyf(r["dd"]) == b]
                n = len(rr)
                nets.append(sum(r["full"] for r in rr))
                bps.append(mean(r["bps"] for r in rr) if rr else 0.0)
            w(f"| {b} | {n} | {rs(mean(nets))} | {mean(bps):+.2f} |")
        w("")

    dte_key = lambda dd: "1" if dd["dte"] == 1 else ("2" if dd["dte"] == 2 else ("3" if dd["dte"] == 3 else "4+"))
    for c, side in [((0.20, 0.50, True), "random"), (best[0], best[1])]:
        breakdown("sessions to NIFTY expiry", c, side, dte_key, ["1", "2", "3", "4+"])
        breakdown("weekday", c, side, lambda dd: dd["weekday"], ["Mon", "Tue", "Wed", "Thu", "Fri"])

    # --- walk-forward over deterministic cells
    w("## Walk-forward (deterministic sides only)")
    w("")
    w("Each year uses the cell with the best mean 1-lot full-cost bps over all prior years (min 100 sessions, must be > 0; else sit out).")
    w("")
    w("| Year | Picked | Sessions | Net | Mean bps |")
    w("|---|---|---:|---:|---:|")
    det_keys = [c + (s,) for c in cells for s in ("trend", "counter")]
    wf_rows = []
    for y in years[1:]:
        best_k, best_b = None, 0.0
        for k in det_keys:
            prior = [r for r in plain(results[k]) if r["dd"]["year"] < y]
            if len(prior) >= 100:
                b = mean(r["bps"] for r in prior)
                if b > best_b:
                    best_k, best_b = k, b
        if best_k is None:
            w(f"| {y} | sit out | 0 | Rs 0 | — |")
            continue
        rr = [r for r in plain(results[best_k]) if r["dd"]["year"] == y]
        wf_rows += rr
        w(f"| {y} | {cell_name(*best_k[:3])} / {best_k[3]} | {len(rr)} | {rs(sum(r['full'] for r in rr))} | "
          f"{(mean(r['bps'] for r in rr) if rr else 0):+.2f} |")
    if wf_rows:
        st = stats(wf_rows, "full")
        w(f"| **Total** | | {st['n']} | **{rs(st['net'])}** | {st['bps']:+.2f} (t {st['t']:.1f}); max DD {rs(st['dd'])} |")
    w("")
    w(f"CAGR bases: flat runs Rs {a.capital_flat:,.0f}, 1-lot runs Rs {a.capital_1lot:,.0f}. "
      f"Original cell, random mean, 1 lot full: CAGR "
      f"{cagr(mean(stats(plain(results[(0.20, 0.50, True, s)]), 'full')['net'] for s in seeds), a.capital_1lot, d0, d1):.2f}%.")
    w("")
    w("## Caveats")
    w("")
    w("- One leg is naked short; the stop is a resting order assumed filled at the level (gap opens fill at the open).")
    w("- 12:00 re-entry needs a bar at exactly 12:00 on the opposite leg; otherwise there is no second trade.")
    w("- Fills at recorded prices; 0.5 pt per fill is the only slippage.")
    w("- The trend/counter split and the grid were chosen and read on the same data; only the walk-forward is out of sample.")

    base = "heads_tails_non_expiry_nifty_2020_2026"
    (a.results_dir / f"{base}_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    # daywise: two reference cells x all sides, plain days only
    with (a.results_dir / f"{base}_daywise.csv").open("w", newline="", encoding="utf-8") as fh:
        cols = ["cell", "side", "date", "weekday", "tag", "expiry", "dte", "atm", "spot", "lot", "qty_flat",
                "first", "m_reason", "m_pts", "second", "s_reason", "s_pts", "net_flat", "net_full_1lot", "bps"]
        wr = csv.writer(fh)
        wr.writerow(cols)
        for c in {(0.20, 0.50, True), (0.40, None, True), best[0]}:
            for side in SIDES:
                for r in plain(results[c + (side,)]):
                    dd = r["dd"]
                    wr.writerow([cell_name(*c), side, dd["date"], dd["weekday"], dd["tag"], dd["expiry"], dd["dte"],
                                 dd["atm"], dd["spot"], dd["lot"], dd["qty_flat"], r["first"], r["m_reason"],
                                 f"{r['m_pts']:.2f}", int(r["second"]), r["s_reason"], f"{r['s_pts']:.2f}",
                                 f"{r['flat']:.2f}", f"{r['full']:.2f}", f"{r['bps']:.3f}"])
    print(f"Validation (seed 42, all days, flat): {val:,.2f}")
    print(f"Wrote {a.results_dir / (base + '_summary.md')}")


if __name__ == "__main__":
    main()
