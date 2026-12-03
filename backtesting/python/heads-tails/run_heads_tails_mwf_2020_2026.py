#!/usr/bin/env python3
"""
Heads & Tails (coin flip) on Mondays, Wednesdays and Fridays only — NIFTY weekly, 2020-2026.

Mechanics are the original's (run_heads_tails_nifty.py, audited clean):
  09:30  coin flip -> sell ONE ATM leg (CE or PE) of the nearest NIFTY weekly.
         Stop = entry x (1 + SL); target = entry x (1 - T), or no target.
  If the stop fills BEFORE 12:00 -> sell the OPPOSITE leg (same strike) at 12:00, same rules.
  Exit anything still open at 15:20.
A bar opening through the stop/target fills at its open; otherwise a bar trading
through it fills at the level (resting order). Stop is checked before target.

Days: every Monday, Wednesday and Friday session (--weekdays). Each is tagged
nifty_expiry / sensex_expiry (SENSEX weekly from Oct 2024) / plain, and by sessions
to the NIFTY expiry. NIFTY expired on Thursday until Aug 2025 and on Tuesday from
Sep 2025, so the same weekday sits at a different DTE in the two eras.

Grid: SL 20/30/40/50 %, target 50 % or none, noon re-entry on/off, 20 coin-flip seeds
(the first 5 are the original's). Sizing: 1 NIFTY lot by expiry era (75/50/25/75/65),
Rs 20/order + exchange + SEBI + option STT by era + stamp + GST, plus
--slippage-per-order points on every fill. Capital base --capital (Rs 2.5L).
"""
from __future__ import annotations

import argparse
import bisect
import csv
import datetime
import random
from collections import defaultdict
from pathlib import Path
from statistics import mean, median, pstdev
from typing import Dict, List, Optional

IST = "+05:30"
SEEDS = [42, 137, 2025, 777, 1984] + list(range(1, 16))
SL_GRID = [0.20, 0.30, 0.40, 0.50]
TGT_GRID = [0.50, None]
OPT_STT = [(datetime.date(2023, 3, 31), 0.000500), (datetime.date(2024, 9, 30), 0.000625),
           (datetime.date(2026, 3, 31), 0.001000), (datetime.date(9999, 12, 31), 0.001500)]
WD = ["Mon", "Tue", "Wed", "Thu", "Fri"]


def parse_args():
    root = Path(__file__).resolve().parents[3]
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--spot-file", type=Path, default=root / "nifty/NIFTY50_INDEX_5m_last_7y.csv")
    p.add_argument("--options-dir", type=Path, default=root / "NiftyOptions_2020_2026/Options")
    p.add_argument("--sensex-options-dir", type=Path, default=root / "SensexOptions_2024_2026/Options",
                   help="only used to tag SENSEX expiry days")
    p.add_argument("--results-dir", type=Path, default=root / "backtesting/results/heads-tails")
    p.add_argument("--weekdays", nargs="+", default=["Mon", "Wed", "Fri"], choices=WD)
    p.add_argument("--entry-time", default="09:30")
    p.add_argument("--noon-time", default="12:00")
    p.add_argument("--exit-time", default="15:20")
    p.add_argument("--slippage-per-order", type=float, default=0.5)
    p.add_argument("--brokerage-per-order", type=float, default=20.0)
    p.add_argument("--opt-exchange-rate", type=float, default=0.0003503)
    p.add_argument("--sebi-rate", type=float, default=0.000001)
    p.add_argument("--opt-stamp-rate", type=float, default=0.00003)
    p.add_argument("--gst-rate", type=float, default=0.18)
    p.add_argument("--capital", type=float, default=250000.0)
    p.add_argument("--start-date", default="2020-01-01")
    p.add_argument("--end-date", default="2026-12-31")
    p.add_argument("--tag", default="heads_tails_mwf_nifty_2020_2026")
    return p.parse_args()


def ts(day: str, hm: str) -> str:
    return f"{day}T{hm}:00{IST}"


def round_to_50(x: float) -> int:
    rem = x % 50
    base = int(x - rem)
    return base if rem < 25 else base + 50


def lot_size(expiry: str) -> int:
    d = datetime.date.fromisoformat(expiry)
    if d <= datetime.date(2021, 10, 6): return 75
    if d <= datetime.date(2024, 4, 25): return 50
    if d <= datetime.date(2024, 11, 21): return 25
    if d <= datetime.date(2025, 12, 30): return 75
    return 65


def order_cost(a, price: float, qty: int, sell: bool, day: str) -> float:
    turn = max(price, 0.0) * qty
    exch = a.opt_exchange_rate * turn
    sebi = a.sebi_rate * turn
    d = datetime.date.fromisoformat(day)
    stt = next(r for cut, r in OPT_STT if d <= cut) * turn if sell else 0.0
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


def load_days(a):
    spot = defaultdict(dict)
    with a.spot_file.open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            hm = r["timestamp"][11:16]
            if hm == a.entry_time:
                spot[r["timestamp"][:10]][hm] = float(r["open"])
            elif hm == "09:15":
                spot[r["timestamp"][:10]]["09:15"] = float(r["open"])
    trading_days = sorted(spot)
    expiries = sorted(p.name for p in a.options_dir.iterdir() if p.is_dir())
    nifty_exp = set(expiries)
    sensex_exp = {p.name for p in a.sensex_options_dir.iterdir() if p.is_dir() and p.name >= "2024-10-01"} \
        if a.sensex_options_dir.exists() else set()
    want = {WD.index(w) for w in a.weekdays}
    days, skipped = [], defaultdict(int)
    for d in trading_days:
        if not (a.start_date <= d <= a.end_date):
            continue
        wd = datetime.date.fromisoformat(d).weekday()
        if wd >= 5:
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
        atm = round_to_50(s[a.entry_time])
        suf = datetime.date.fromisoformat(exp).strftime("%d_%b_%y").upper()
        ce = load_contract(a.options_dir / exp / f"NIFTY_{atm}_CE_{suf}.csv")
        pe = load_contract(a.options_dir / exp / f"NIFTY_{atm}_PE_{suf}.csv")
        te, tn, tx = ts(d, a.entry_time), ts(d, a.noon_time), ts(d, a.exit_time)
        ok = ce is not None and pe is not None and te in ce["bars"] and te in pe["bars"]
        tag = "nifty_expiry" if d in nifty_exp else ("sensex_expiry" if d in sensex_exp else "plain")
        dte = bisect.bisect_left(trading_days, exp) - bisect.bisect_left(trading_days, d)
        dd = dict(date=d, year=d[:4], weekday=WD[wd], tag=tag, expiry=exp, dte=dte, atm=atm, spot=s[a.entry_time],
                  lot=lot_size(exp), te=te, tn=tn, tx=tx, ok=ok, use=wd in want)
        if ok:
            dd.update(c={"CE": ce, "PE": pe}, e={"CE": ce["bars"][te][0], "PE": pe["bars"][te][0]},
                      n={"CE": ce["bars"].get(tn, (0.0,))[0], "PE": pe["bars"].get(tn, (0.0,))[0]})
        elif wd in want:
            skipped["missing_contract_or_candle"] += 1
        days.append(dd)
    return days, skipped


def leg_net(a, dd, entry, exit_px):
    q = dd["lot"]
    pts = entry - exit_px - 2 * a.slippage_per_order
    return pts * q - order_cost(a, entry - a.slippage_per_order, q, True, dd["date"]) \
        - order_cost(a, exit_px + a.slippage_per_order, q, False, dd["date"])


def sim_day(a, dd, first, sl, tgt, reentry):
    ex_ts, ex_px, reason = resolve_sell_leg(dd["c"][first], dd["e"][first], dd["te"], dd["tx"], sl, tgt)
    net = leg_net(a, dd, dd["e"][first], ex_px)
    opp = "PE" if first == "CE" else "CE"
    second = 0.0
    if reentry and "sl" in reason and ex_ts < dd["tn"] and dd["n"][opp] > 0:
        _, s_px, _ = resolve_sell_leg(dd["c"][opp], dd["n"][opp], dd["tn"], dd["tx"], sl, tgt)
        second = leg_net(a, dd, dd["n"][opp], s_px)
    tot = net + second
    return {"dd": dd, "net": tot, "second": second, "bps": tot / dd["lot"] / dd["spot"] * 1e4}


def run_cell(a, days, seed, sl, tgt, reentry):
    """The coin is flipped for EVERY weekday in order, so a seed's call on a given date is
    the same whichever weekdays are kept."""
    rng = random.Random(seed)
    out = []
    for dd in days:
        first = rng.choice(["CE", "PE"])
        if dd["use"] and dd["ok"]:
            out.append(sim_day(a, dd, first, sl, tgt, reentry))
    return out


def stats(rows, cap):
    eq = peak = mdd = 0.0
    ls = cur = 0
    for r in rows:
        eq += r["net"]
        peak = max(peak, eq)
        mdd = max(mdd, peak - eq)
        cur = cur + 1 if r["net"] <= 0 else 0
        ls = max(ls, cur)
    n = len(rows)
    bps = [r["bps"] for r in rows]
    sd = pstdev(bps) if n > 1 else 0.0
    yearly = defaultdict(float)
    for r in rows:
        yearly[r["dd"]["year"]] += r["net"]
    return dict(n=n, net=eq, dd=mdd, streak=ls, win=sum(r["net"] > 0 for r in rows) / n * 100 if n else 0.0,
                bps=mean(bps) if n else 0.0, t=mean(bps) / sd * n ** 0.5 if sd else 0.0, yearly=dict(yearly),
                losing=sum(v < 0 for v in yearly.values()))


def rs(x):
    return ("−Rs " if x < 0 else "Rs ") + f"{abs(x):,.0f}"


def cell_name(sl, tgt, re):
    return f"SL {sl * 100:.0f}% / {'T 50%' if tgt else 'no target'} / {'re-entry' if re else 'no re-entry'}"


def main():
    a = parse_args()
    a.results_dir.mkdir(parents=True, exist_ok=True)
    days, skipped = load_days(a)
    used = [d for d in days if d["use"] and d["ok"]]
    print(f"{len(used)} {'/'.join(a.weekdays)} sessions; skipped {dict(skipped)}")
    years = sorted({d["year"] for d in used})
    cells = [(sl, tgt, re) for sl in SL_GRID for tgt in TGT_GRID for re in (True, False)]
    res = {c: {s: run_cell(a, days, s, *c) for s in SEEDS} for c in cells}

    def agg(c, filt=lambda dd: True):
        st = [stats([r for r in res[c][s] if filt(r["dd"])], a.capital) for s in SEEDS]
        return st

    L = [f"# Heads & Tails (coin flip) on {', '.join(a.weekdays)} only — NIFTY weekly, {used[0]['date']} → {used[-1]['date']}", "",
         "Script: `backtesting/python/heads-tails/run_heads_tails_mwf_2020_2026.py`", "",
         "- 09:30 coin flip → sell one ATM leg of the nearest NIFTY weekly; stop at +SL %, target −50 % or none; if "
         "stopped before 12:00, sell the opposite ATM leg at 12:00 with the same rules; all out at 15:20.",
         f"- 1 NIFTY lot by expiry era (75/50/25/75/65), full statutory costs, {a.slippage_per_order:g} pt slippage per fill. "
         f"Capital base {rs(a.capital)}. {len(SEEDS)} coin-flip seeds; the table shows the seed mean and range.",
         f"- {len(used)} sessions used; skipped {dict(skipped)}. "
         f"Tags: {sum(d['tag'] == 'nifty_expiry' for d in used)} NIFTY-expiry (holiday shifts), "
         f"{sum(d['tag'] == 'sensex_expiry' for d in used)} SENSEX-expiry, "
         f"{sum(d['tag'] == 'plain' for d in used)} plain.",
         "- bps = net per share ÷ spot × 10⁴ (comparable across lot-size eras); t = seed-mean bps ÷ its standard error.", "",
         "## Grid (all Mon/Wed/Fri sessions, 1 lot, full costs)", "",
         "| Cell | Mean net | Seed range | Seeds > 0 | Mean max DD | Mean bps | t | Win % | Mean losing yrs | Mean loss streak |",
         "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|"]
    summary = []
    for c in cells:
        st = agg(c)
        nets = [s["net"] for s in st]
        summary.append((c, mean(nets)))
        L.append(f"| {cell_name(*c)} | {rs(mean(nets))} | {rs(min(nets))} … {rs(max(nets))} | "
                 f"{sum(x > 0 for x in nets)}/{len(nets)} | {rs(mean(s['dd'] for s in st))} | "
                 f"{mean(s['bps'] for s in st):+.2f} | {mean(s['t'] for s in st):+.1f} | {mean(s['win'] for s in st):.1f} | "
                 f"{mean(s['losing'] for s in st):.1f} | {mean(s['streak'] for s in st):.1f} |")
    best = max(summary, key=lambda x: x[1])[0]
    focus = list(dict.fromkeys([(0.20, 0.50, True), (0.40, None, True), best]))

    for c in focus:
        L += ["", f"## {cell_name(*c)}", "", "### By weekday and era (seed mean)", "",
              "| Weekday | Era | Sessions | Typical DTE | Net | Mean bps |", "|---|---|---:|---:|---:|---:|"]
        for wdn in a.weekdays:
            for era, f in (("Thu expiry (to Aug 2025)", lambda dd: dd["date"] < "2025-09-01"),
                           ("Tue expiry (Sep 2025 on)", lambda dd: dd["date"] >= "2025-09-01")):
                filt = lambda dd, wdn=wdn, f=f: dd["weekday"] == wdn and f(dd)
                st = agg(c, filt)
                dtes = [d["dte"] for d in used if filt(d)]
                if not dtes:
                    continue
                L.append(f"| {wdn} | {era} | {st[0]['n']} | {median(dtes):.0f} | {rs(mean(s['net'] for s in st))} | "
                         f"{mean(s['bps'] for s in st):+.2f} |")
        L += ["", "### By sessions to NIFTY expiry (seed mean)", "", "| DTE | Sessions | Net | Mean bps |", "|---|---:|---:|---:|"]
        for lab, f in (("0 (expiry)", lambda dd: dd["dte"] == 0), ("1", lambda dd: dd["dte"] == 1),
                       ("2", lambda dd: dd["dte"] == 2), ("3", lambda dd: dd["dte"] == 3), ("4+", lambda dd: dd["dte"] >= 4)):
            st = agg(c, f)
            if st[0]["n"]:
                L.append(f"| {lab} | {st[0]['n']} | {rs(mean(s['net'] for s in st))} | {mean(s['bps'] for s in st):+.2f} |")
        L += ["", "### By year (seed mean; 1 lot)", "", "| Year | Net | Seeds > 0 |", "|---|---:|---:|"]
        st = agg(c)
        for y in years:
            v = [s["yearly"].get(y, 0.0) for s in st]
            L.append(f"| {y} | {rs(mean(v))} | {sum(x > 0 for x in v)}/{len(v)} |")
        L += ["", "### Plain days only (no NIFTY or SENSEX expiry)", ""]
        st = agg(c, lambda dd: dd["tag"] == "plain")
        L.append(f"{st[0]['n']} sessions: mean net {rs(mean(s['net'] for s in st))}, mean DD {rs(mean(s['dd'] for s in st))}, "
                 f"mean bps {mean(s['bps'] for s in st):+.2f}.")

    (a.results_dir / f"{a.tag}_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    with (a.results_dir / f"{a.tag}_daywise.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["cell", "seed", "date", "weekday", "tag", "expiry", "dte", "lot", "spot", "net", "second_leg_net", "bps"])
        for c in focus:
            for s in SEEDS[:5]:
                for r in res[c][s]:
                    dd = r["dd"]
                    w.writerow([cell_name(*c), s, dd["date"], dd["weekday"], dd["tag"], dd["expiry"], dd["dte"], dd["lot"],
                                f"{dd['spot']:.2f}", f"{r['net']:.2f}", f"{r['second']:.2f}", f"{r['bps']:.3f}"])
    print("\n".join(L[:30]))


if __name__ == "__main__":
    main()
