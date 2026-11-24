#!/usr/bin/env python3
"""
Gap Direction — Heads & Tails with the coin replaced by the opening gap.

Same trade as heads-tails/run_heads_tails_nifty_grid.py (sell one ATM weekly
option at 09:30, % premium stop, reverse at 12:00 if stopped before noon, exit
15:20). Only the morning CE/PE choice changes:

  Gap UP   and held above prev close through 09:30  -> sell PE
  Gap UP   but traded back to prev close by 09:30   -> sell CE
  Gap DOWN and held below prev close through 09:30  -> sell CE
  Gap DOWN but traded back to prev close by 09:30   -> sell PE

Two readings of "broke the gap" are tested:
  touch  — any 5m bar from 09:15 to 09:25 reached prev close (default reading)
  close  — the 09:25 bar (closes 09:30) is on the other side of prev close

Lookahead: the signal uses only the 09:15/09:20/09:25 5-minute bars, all closed
by 09:30. Entry is the option's 09:30 open, the same fill heads-tails uses.

Controls run on exactly the same days and fills:
  inverse — the opposite choice every day (does the signal have a direction?)
  random  — 5 coin-flip seeds (does it beat the heads-tails baseline?)
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import random
import statistics
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
_HT_PATH = REPO_ROOT / "backtesting" / "python" / "heads-tails" / "run_heads_tails_nifty_grid.py"
_spec = importlib.util.spec_from_file_location("ht_grid", _HT_PATH)
ht = importlib.util.module_from_spec(_spec)
sys.modules["ht_grid"] = ht
_spec.loader.exec_module(ht)

BASE_FILENAME = "gap_direction_nifty_grid"
SL_LEVELS = [0.20, 0.30, 0.40, 0.50]
TARGET: Optional[float] = None          # hold to 15:20 — best target in heads-tails grid
MIN_GAPS = [0.0, 25.0, 50.0]            # skip days whose |gap| is below this (points)
RULES = ["touch", "close"]
SEEDS = [42, 137, 2025, 777, 1984]
SIGNAL_BARS = ("09:15", "09:20", "09:25")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Gap-direction short ATM NIFTY grid.")
    p.add_argument("--spot-file", type=Path,
                   default=REPO_ROOT / "nifty" / "NIFTY50_INDEX_5m_last_7y.csv")
    p.add_argument("--options-dir", type=Path,
                   default=REPO_ROOT / "NiftyOptions_2020_2026" / "Options")
    p.add_argument("--results-dir", type=Path,
                   default=REPO_ROOT / "backtesting" / "results" / "gap-direction")
    p.add_argument("--capital", type=float, default=500_000.0)
    return p.parse_args()


# ---------------------------------------------------------------------------
# SIGNAL
# ---------------------------------------------------------------------------

def load_gap_info(spot_file: Path) -> Dict[str, dict]:
    """Per day: prev_close, open, gap, and the 09:15–09:25 high/low/last close."""
    bars: Dict[str, List[Tuple[str, float, float, float, float]]] = {}
    with spot_file.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            ts = row["timestamp"]
            bars.setdefault(ts[:10], []).append(
                (ts[11:16], float(row["open"]), float(row["high"]),
                 float(row["low"]), float(row["close"])))
    info: Dict[str, dict] = {}
    days = sorted(bars)
    for prev, day in zip(days, days[1:]):
        prev_close = bars[prev][-1][4]
        win = [b for b in bars[day] if b[0] in SIGNAL_BARS]
        if len(win) != len(SIGNAL_BARS) or win[0][0] != "09:15":
            continue
        info[day] = {
            "prev_close": prev_close,
            "open": win[0][1],
            "gap": win[0][1] - prev_close,
            "high": max(b[2] for b in win),
            "low": min(b[3] for b in win),
            "close_0930": win[-1][4],
        }
    return info


def gap_choice(g: dict, rule: str, min_gap: float) -> Tuple[Optional[str], str]:
    """Returns (CE/PE or None to skip, label)."""
    gap = g["gap"]
    if gap == 0 or abs(gap) < min_gap:
        return None, "small_gap"
    pc = g["prev_close"]
    if gap > 0:
        broke = g["low"] <= pc if rule == "touch" else g["close_0930"] <= pc
        return ("CE", "up_broke") if broke else ("PE", "up_held")
    broke = g["high"] >= pc if rule == "touch" else g["close_0930"] >= pc
    return ("PE", "down_broke") if broke else ("CE", "down_held")


# ---------------------------------------------------------------------------
# SIMULATION
# ---------------------------------------------------------------------------

def simulate_day(dd, choice: str, sl: float) -> Tuple[float, str, str]:
    """One heads-tails day with a fixed morning choice. Returns (net, m_reason, s_reason)."""
    if choice == "CE":
        m_c, m_open, o_c, o_noon = dd.ce_contract, dd.ce_morning_open, dd.pe_contract, dd.pe_noon_open
    else:
        m_c, m_open, o_c, o_noon = dd.pe_contract, dd.pe_morning_open, dd.ce_contract, dd.ce_noon_open
    m_ts, _, m_reason, m_pts = ht.resolve_sell_leg(m_c, m_open, dd.entry_ts, dd.exit_ts, sl, TARGET)
    _, net = ht.apply_costs(m_pts, dd.qty)
    s_reason = ""
    if "sl" in m_reason and m_ts < dd.midday_ts and o_noon > 0:
        _, _, s_reason, s_pts = ht.resolve_sell_leg(o_c, o_noon, dd.midday_ts, dd.exit_ts, sl, TARGET)
        net += ht.apply_costs(s_pts, dd.qty)[1]
    return net, m_reason, s_reason


def stats(dates: List[str], pnls: List[float], capital: float) -> dict:
    if not pnls:
        return {"days": 0, "net": 0.0, "cagr": 0.0, "dd": 0.0, "win": 0.0, "min_eq": capital}
    dd, _ = ht.compute_equity_curve(pnls)
    eq = capital
    min_eq = capital
    for p in pnls:
        eq += p
        min_eq = min(min_eq, eq)
    net = sum(pnls)
    return {
        "days": len(pnls),
        "net": net,
        "cagr": ht.compute_cagr(net, capital, dates[0], dates[-1]) * 100,
        "dd": dd,
        "win": sum(1 for p in pnls if p > 0) / len(pnls) * 100,
        "min_eq": min_eq,
    }


def rs(v: float) -> str:
    sign = "−" if v < 0 else ""
    return f"{sign}Rs {abs(v):,.0f}"


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------

def main() -> None:
    args = parse_args()
    args.results_dir.mkdir(parents=True, exist_ok=True)
    ht.LOG_FILE = f"{BASE_FILENAME}.log"

    print("Loading day data ...")
    days, skipped = ht.collect_day_data(args)
    gaps = load_gap_info(args.spot_file)
    days = [d for d in days if d.entry_date in gaps]
    print(f"  {len(days)} tradable days with a gap reading, {len(skipped)} skipped")

    rows: List[dict] = []          # daywise output
    table: List[dict] = []         # summary rows
    bucket_rows: List[dict] = []   # P/L by gap scenario

    for rule in RULES:
        for min_gap in MIN_GAPS:
            picks = [(d, *gap_choice(gaps[d.entry_date], rule, min_gap)) for d in days]
            picks = [(d, c, lab) for d, c, lab in picks if c is not None]
            dates = [d.entry_date for d, _, _ in picks]
            for sl in SL_LEVELS:
                sig, inv = [], []
                by_label: Dict[str, List[float]] = {}
                for d, c, lab in picks:
                    net, mr, sr = simulate_day(d, c, sl)
                    sig.append(net)
                    by_label.setdefault(lab, []).append(net)
                    inv.append(simulate_day(d, "PE" if c == "CE" else "CE", sl)[0])
                    rows.append({"rule": rule, "min_gap": min_gap, "sl_pct": f"{sl*100:.0f}%",
                                 "entry_date": d.entry_date, "scenario": lab, "morning_choice": c,
                                 "gap_pts": round(gaps[d.entry_date]["gap"], 2), "qty": d.qty,
                                 "morning_exit_reason": mr, "second_exit_reason": sr,
                                 "total_net_pnl": round(net, 2)})
                rand = []
                for seed in SEEDS:
                    rng = random.Random(seed)
                    rand.append(stats(dates, [simulate_day(d, rng.choice(["CE", "PE"]), sl)[0]
                                              for d, _, _ in picks], args.capital))
                s, i = stats(dates, sig, args.capital), stats(dates, inv, args.capital)
                table.append({"rule": rule, "min_gap": min_gap, "sl": sl, "sig": s, "inv": i,
                              "rand_net": statistics.mean(r["net"] for r in rand),
                              "rand_cagr": statistics.mean(r["cagr"] for r in rand),
                              "rand_dd": statistics.mean(r["dd"] for r in rand),
                              "rand_beaten": sum(1 for r in rand if s["net"] > r["net"])})
                for lab, v in by_label.items():
                    bucket_rows.append({"rule": rule, "min_gap": min_gap, "sl": sl, "label": lab,
                                        "n": len(v), "net": sum(v), "avg": sum(v) / len(v),
                                        "win": sum(1 for p in v if p > 0) / len(v) * 100})
                print(f"{rule:5s} gap>={min_gap:<4.0f} SL{sl*100:.0f}%  signal {rs(s['net']):>14}"
                      f"  inverse {rs(i['net']):>14}  random avg {rs(table[-1]['rand_net']):>14}")

    with (args.results_dir / f"{BASE_FILENAME}_daywise.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    write_summary(args, days, table, bucket_rows)
    print(f"\nSummary: {args.results_dir / (BASE_FILENAME + '_summary.md')}")


def write_summary(args, days, table, bucket_rows) -> None:
    L = [
        "# Gap Direction — Short ATM NIFTY Weekly (heads-tails with the coin replaced)",
        "",
        "## Strategy",
        "",
        "- 09:30: sell one ATM weekly option, chosen by the opening gap:",
        "  - gap up, held above prev close → **sell PE**; gap up, broke back to prev close → **sell CE**",
        "  - gap down, held below prev close → **sell CE**; gap down, broke back to prev close → **sell PE**",
        "- `touch` rule: the gap is broken if any 5m bar 09:15–09:25 reached prev close",
        "- `close` rule: the gap is broken if the 09:25 bar (closes 09:30) finished past prev close",
        "- Stop at +SL% of premium; stopped before 12:00 → sell the opposite option at 12:00, same SL",
        "- No target, exit 15:20. Brokerage Rs 25/order, slippage 0.5 pt/order — identical to heads-tails",
        f"- Period {days[0].entry_date} → {days[-1].entry_date}, capital Rs {args.capital:,.0f}, qty ~300",
        "- **Inverse** = the opposite choice on every day. **Random** = mean of 5 coin-flip seeds on the same days.",
        "",
        "## Results",
        "",
        "| Rule | Min gap | SL | Days | Net P/L | CAGR | Max DD | Lowest equity | Win% | Inverse net | Random avg net | Random avg DD | Beats random seeds |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for t in table:
        s = t["sig"]
        L.append(f"| {t['rule']} | {t['min_gap']:.0f} | {t['sl']*100:.0f}% | {s['days']} | {rs(s['net'])} | "
                 f"{s['cagr']:.2f}% | {rs(s['dd'])} | {rs(s['min_eq'])} | {s['win']:.1f}% | "
                 f"{rs(t['inv']['net'])} | {rs(t['rand_net'])} | {rs(t['rand_dd'])} | {t['rand_beaten']}/5 |")
    L += ["", "## P/L by gap scenario", "",
          "| Rule | Min gap | SL | Scenario | Days | Net P/L | Avg/day | Win% |",
          "|---|---:|---:|---|---:|---:|---:|---:|"]
    for b in bucket_rows:
        L.append(f"| {b['rule']} | {b['min_gap']:.0f} | {b['sl']*100:.0f}% | {b['label']} | {b['n']} | "
                 f"{rs(b['net'])} | {rs(b['avg'])} | {b['win']:.1f}% |")
    (args.results_dir / f"{BASE_FILENAME}_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
