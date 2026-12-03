#!/usr/bin/env python3
"""
Spot-path stress test for the P R Sundar long-dated ratios
(https://www.youtube.com/watch?v=UUeXEgZIykk; runner: run_prsundar_long_dated_ratios.py).

Our option data only lists monthlies 60-70 days early from Nov 2024, so the premium backtest
never sees a crash. This script applies each structure's *expiry payoff* to every NIFTY
spot window of --horizon calendar days since 2019 (one window per trading day), with strike
offsets scaled to the entry level (--step-pct, default 1000/24000 = 4.17%) and a net credit
of --credit-pct of spot (default: about the average net credit seen in the premium backtest).

It ignores time value before expiry, IV, costs and the creator's adjustments: it answers only
"how often, and how badly, does the shape lose at expiry if held".

  put-ratio : +1 ATM PE, -2 PE at ATM-1s, -2s, -3s
  synth-call: +1 CE/-1 PE at ATM-1s, -2 CE at ATM
Payoff rows are % of entry spot; rupees use --lot x --ref-level (one position).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
from collections import OrderedDict
from pathlib import Path


def parse_args():
    root = Path(__file__).resolve().parents[3]
    p = argparse.ArgumentParser(description="Spot-path expiry-payoff stress for the PR Sundar ratios.")
    p.add_argument("--spot-file", type=Path, default=root / "nifty" / "NIFTY50_INDEX_5m_last_7y.csv")
    p.add_argument("--results-dir", type=Path,
                   default=root / "backtesting" / "results" / "youtube-strategies" / "prsundar-long-dated-ratios")
    p.add_argument("--horizon", type=int, default=70, help="calendar days entry -> expiry")
    p.add_argument("--step-pct", type=float, default=1000 / 24000)
    p.add_argument("--put-credit-pct", type=float, default=0.004, help="net credit, put-ratio (~100 pts)")
    p.add_argument("--call-credit-pct", type=float, default=0.002, help="net credit, synth-call (~50 pts)")
    p.add_argument("--lot", type=int, default=65)
    p.add_argument("--ref-level", type=float, default=25000.0)
    return p.parse_args()


def put_ratio(m: float, s: float) -> float:
    """m = S_T/S_0 - 1; strikes relative to ATM=1.0; returns payoff as fraction of S_0."""
    S = 1.0 + m
    v = max(1.0 - S, 0)
    for k in (1, 2, 3):
        v -= 2 * max(1.0 - k * s - S, 0)
    return v


def synth_call(m: float, s: float) -> float:
    S = 1.0 + m
    return (S - (1.0 - s)) - 2 * max(S - 1.0, 0)


def main():
    a = parse_args()
    closes: "OrderedDict[str, float]" = OrderedDict()
    with open(a.spot_file, newline="") as fh:
        for row in csv.DictReader(fh):
            closes[row["timestamp"][:10]] = float(row["close"])
    days = list(closes)
    rows = []
    j = 0
    for i, d in enumerate(days):
        target = (dt.date.fromisoformat(d) + dt.timedelta(days=a.horizon)).isoformat()
        j = max(j, i)
        while j < len(days) and days[j] < target:
            j += 1
        if j >= len(days):
            break
        m = closes[days[j]] / closes[d] - 1
        rows.append((d, days[j], m,
                     put_ratio(m, a.step_pct) + a.put_credit_pct,
                     synth_call(m, a.step_pct) + a.call_credit_pct))
    a.results_dir.mkdir(parents=True, exist_ok=True)
    with open(a.results_dir / "prsundar_spot_stress_windows.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["entry", "expiry", "spot_move_pct", "put_ratio_payoff_pct", "synth_call_payoff_pct"])
        for r in rows:
            w.writerow([r[0], r[1], f"{100*r[2]:.2f}", f"{100*r[3]:.3f}", f"{100*r[4]:.3f}"])

    rupee = a.lot * a.ref_level
    L = ["# P R Sundar ratios - spot-path expiry stress", "",
         f"Windows: every trading day {rows[0][0]} -> {rows[-1][0]}, {a.horizon} calendar days to expiry "
         f"({len(rows)} windows, overlapping). Step {100*a.step_pct:.2f}% of spot; net credit "
         f"{100*a.put_credit_pct:.2f}% (put-ratio) / {100*a.call_credit_pct:.2f}% (synth-call). "
         f"Rupees = 1 position at lot {a.lot}, NIFTY {a.ref_level:,.0f}. Expiry payoff only: no costs, "
         "no adjustments, no early exit.", ""]
    for name, idx in (("put-ratio", 3), ("synth-call", 4)):
        L += [f"## {name}", "", "| Period | Windows | Loss % | Mean payoff (Rs) | Worst (Rs) | Worst window | P5 (Rs) |",
              "|---|---:|---:|---:|---:|---|---:|"]
        for label, lo, hi in (("2019-2026", "0", "9"), ("2020", "2020", "2020-12-31"),
                              ("2021-2022", "2021", "2022-12-31"), ("2023-2024", "2023", "2024-12-31"),
                              ("2025-2026", "2025", "9")):
            sub = [r for r in rows if lo <= r[0] <= hi]
            if not sub:
                continue
            vals = sorted(r[idx] for r in sub)
            worst = min(sub, key=lambda r: r[idx])
            p5 = vals[int(0.05 * (len(vals) - 1))]
            L.append(f"| {label} | {len(sub)} | {100*sum(v < 0 for v in vals)/len(vals):.1f}% | "
                     f"{sum(vals)/len(vals)*rupee:,.0f} | {worst[idx]*rupee:,.0f} | {worst[0]}->{worst[1]} "
                     f"({100*worst[2]:+.1f}%) | {p5*rupee:,.0f} |")
        L.append("")
    (a.results_dir / "prsundar_spot_stress_summary.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
