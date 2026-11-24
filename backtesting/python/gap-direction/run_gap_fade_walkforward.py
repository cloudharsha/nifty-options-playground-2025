#!/usr/bin/env python3
"""
Gap Fade — walk-forward check of the INVERSE gap-direction rule.

The inverse of run_gap_direction_nifty_grid.py (sell CE when a gap up holds,
PE when a gap down holds, and the reverse when the gap breaks) beat random in
20/24 cells over the full sample. That idea came from looking at the full
sample, so this script asks whether it survives a split:

  1. In-sample 2020–2023: pick ONE combo (rule × min gap × SL) by return/drawdown.
  2. Out-of-sample 2024–2026: report that combo untouched, against 5 coin-flip
     seeds and the original (un-inverted) rule on the same days.

Every combo's OOS result is also printed so the pick can be judged against the
whole grid, not just the winner.
"""
from __future__ import annotations

import importlib.util
import random
import statistics
import sys
from pathlib import Path
from typing import Dict, List, Tuple

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("gap_grid", HERE / "run_gap_direction_nifty_grid.py")
gd = importlib.util.module_from_spec(_spec)
sys.modules["gap_grid"] = gd
_spec.loader.exec_module(gd)
ht = gd.ht

BASE_FILENAME = "gap_fade_walkforward"
SPLIT = "2024-01-01"


def flip(c: str) -> str:
    return "PE" if c == "CE" else "CE"


def yearly(dates: List[str], pnls: List[float]) -> Dict[str, float]:
    out: Dict[str, float] = {}
    for d, p in zip(dates, pnls):
        out[d[:4]] = out.get(d[:4], 0.0) + p
    return out


def main() -> None:
    args = gd.parse_args()
    args.results_dir.mkdir(parents=True, exist_ok=True)
    ht.LOG_FILE = f"{BASE_FILENAME}.log"
    days, _ = ht.collect_day_data(args)
    gaps = gd.load_gap_info(args.spot_file)
    days = [d for d in days if d.entry_date in gaps]
    cap = args.capital

    combos: List[dict] = []
    for rule in gd.RULES:
        for min_gap in gd.MIN_GAPS:
            picks = [(d, gd.gap_choice(gaps[d.entry_date], rule, min_gap)[0]) for d in days]
            picks = [(d, c) for d, c in picks if c is not None]
            dates = [d.entry_date for d, _ in picks]
            for sl in gd.SL_LEVELS:
                fade = [gd.simulate_day(d, flip(c), sl)[0] for d, c in picks]
                orig = [gd.simulate_day(d, c, sl)[0] for d, c in picks]
                rand = []
                for seed in gd.SEEDS:
                    rng = random.Random(seed)
                    rand.append([gd.simulate_day(d, rng.choice(["CE", "PE"]), sl)[0] for d, _ in picks])
                combos.append({"rule": rule, "min_gap": min_gap, "sl": sl, "dates": dates,
                               "fade": fade, "orig": orig, "rand": rand})
                print(f"{rule} gap>={min_gap:.0f} SL{sl*100:.0f}% done")

    def split(c, key_pnls):
        ins = [(d, p) for d, p in zip(c["dates"], key_pnls) if d < SPLIT]
        oos = [(d, p) for d, p in zip(c["dates"], key_pnls) if d >= SPLIT]
        return ins, oos

    def st(pairs):
        return gd.stats([d for d, _ in pairs], [p for _, p in pairs], cap)

    rows = []
    for c in combos:
        ins, oos = split(c, c["fade"])
        s_in, s_out = st(ins), st(oos)
        o_out = st(split(c, c["orig"])[1])
        r_out = [st(split(c, r)[1]) for r in c["rand"]]
        r_in = [st(split(c, r)[0]) for r in c["rand"]]
        rows.append({**{k: c[k] for k in ("rule", "min_gap", "sl")},
                     "in": s_in, "out": s_out, "orig_out": o_out,
                     "rand_in_net": statistics.mean(r["net"] for r in r_in),
                     "rand_out_net": statistics.mean(r["net"] for r in r_out),
                     "rand_out_dd": statistics.mean(r["dd"] for r in r_out),
                     "beats_out": sum(1 for r in r_out if s_out["net"] > r["net"]),
                     "in_score": s_in["net"] / s_in["dd"] if s_in["dd"] else 0.0,
                     "combo": c})
    best = max(rows, key=lambda r: r["in_score"])
    bc = best["combo"]
    yr_fade = yearly(bc["dates"], bc["fade"])
    yr_rand = [yearly(bc["dates"], r) for r in bc["rand"]]
    full = gd.stats(bc["dates"], bc["fade"], cap)

    rs = gd.rs
    L = [
        "# Gap Fade — Walk-Forward (inverse of the gap-direction rule)",
        "",
        "Inverse rule: gap up held → **sell CE**; gap up broke → **sell PE**; gap down held → **sell PE**; "
        "gap down broke → **sell CE**. Trade mechanics identical to heads-tails (09:30 ATM short, % SL, "
        "noon reverse, exit 15:20, Rs 25/order, 0.5 pt slippage/order, Rs 5L capital).",
        "",
        f"- In-sample: 2020-01-01 → 2023-12-31. Out-of-sample: {SPLIT} → end of data.",
        "- Selection: highest in-sample Net P/L ÷ Max DD across all 24 combos, chosen before looking at OOS.",
        "- Caveat: the *idea* of inverting came from the full 2020–2026 run, so OOS is not fully blind.",
        "",
        "## Selected combo",
        "",
        f"**{best['rule']} rule, min gap {best['min_gap']:.0f} pts, SL {best['sl']*100:.0f}%**",
        "",
        "| Period | Days | Net P/L | CAGR | Max DD | Lowest equity | Win% | Random avg net | Original rule net | Beats random seeds |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        f"| In-sample | {best['in']['days']} | {rs(best['in']['net'])} | {best['in']['cagr']:.2f}% | "
        f"{rs(best['in']['dd'])} | {rs(best['in']['min_eq'])} | {best['in']['win']:.1f}% | "
        f"{rs(best['rand_in_net'])} | — | — |",
        f"| Out-of-sample | {best['out']['days']} | {rs(best['out']['net'])} | {best['out']['cagr']:.2f}% | "
        f"{rs(best['out']['dd'])} | {rs(best['out']['min_eq'])} | {best['out']['win']:.1f}% | "
        f"{rs(best['rand_out_net'])} | {rs(best['orig_out']['net'])} | {best['beats_out']}/5 |",
        f"| Full period | {full['days']} | {rs(full['net'])} | {full['cagr']:.2f}% | {rs(full['dd'])} | "
        f"{rs(full['min_eq'])} | {full['win']:.1f}% | — | — | — |",
        "",
        "### Year by year (selected combo)",
        "",
        "| Year | Gap fade | Random avg | Random min | Random max |",
        "|---|---:|---:|---:|---:|",
    ]
    for y in sorted(yr_fade):
        rv = [r.get(y, 0.0) for r in yr_rand]
        L.append(f"| {y} | {rs(yr_fade[y])} | {rs(statistics.mean(rv))} | {rs(min(rv))} | {rs(max(rv))} |")
    L += [
        "",
        "## Every combo, out-of-sample",
        "",
        "| Rule | Min gap | SL | IS net | IS DD | IS score | OOS net | OOS CAGR | OOS DD | OOS random avg | OOS random DD | OOS original rule | Beats random |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in sorted(rows, key=lambda r: -r["in_score"]):
        L.append(f"| {r['rule']} | {r['min_gap']:.0f} | {r['sl']*100:.0f}% | {rs(r['in']['net'])} | "
                 f"{rs(r['in']['dd'])} | {r['in_score']:.2f} | {rs(r['out']['net'])} | {r['out']['cagr']:.2f}% | "
                 f"{rs(r['out']['dd'])} | {rs(r['rand_out_net'])} | {rs(r['rand_out_dd'])} | "
                 f"{rs(r['orig_out']['net'])} | {r['beats_out']}/5 |")
    out = args.results_dir / f"{BASE_FILENAME}_summary.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"\nSummary: {out}")


if __name__ == "__main__":
    main()
