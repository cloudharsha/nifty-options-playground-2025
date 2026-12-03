#!/usr/bin/env python3
"""Calibrate an ATM put price model on real NIFTY option prices, for hedging stock
trades where no option data exists.

For each trading day D and each NIFTY expiry 3-60 calendar days away, take the ATM
put (strike = spot rounded to 50) at the 15:00 one-minute bar, with spot at the same
minute. Back out its Black-Scholes implied vol (r = --rate, no dividend). Compare it
with the realised vol known before D (20-day close-to-close, annualised, prior
sessions only). The median ratio IV / RV20 by days-to-expiry bucket is the model's
vol multiplier: estimated IV = ratio x the stock's own RV20.
Also reports the ATM put premium as % of spot by days to expiry.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import math
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MON = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spot-file", type=Path, default=ROOT / "nifty" / "NIFTY50_INDEX_5m_last_7y.csv")
    ap.add_argument("--options-dir", type=Path, default=ROOT / "NiftyOptions_2020_2026" / "Options")
    ap.add_argument("--results-dir", type=Path, default=ROOT / "backtesting" / "results" / "equity-chart-patterns")
    ap.add_argument("--rate", type=float, default=0.065)
    ap.add_argument("--time", default="15:00")
    ap.add_argument("--min-dte", type=int, default=3)
    ap.add_argument("--max-dte", type=int, default=60)
    ap.add_argument("--tag", default="atm_put_iv_calibration")
    return ap.parse_args()


def ncdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def bs_put(S, K, T, sig, r):
    if T <= 0 or sig <= 0:
        return max(K - S, 0.0)
    d1 = (math.log(S / K) + (r + 0.5 * sig * sig) * T) / (sig * math.sqrt(T))
    d2 = d1 - sig * math.sqrt(T)
    return K * math.exp(-r * T) * ncdf(-d2) - S * ncdf(-d1)


def implied(price, S, K, T, r):
    lo, hi = 0.01, 3.0
    if price <= bs_put(S, K, T, lo, r) or price >= bs_put(S, K, T, hi, r):
        return None
    for _ in range(60):
        mid = (lo + hi) / 2
        if bs_put(S, K, T, mid, r) < price:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def main():
    a = parse_args()
    spot_at, daily = {}, {}
    with a.spot_file.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d, t = r["timestamp"][:10], r["timestamp"][11:16]
            daily[d] = float(r["close"])                 # last bar of the day wins
            if t <= a.time:
                spot_at[d] = (t, float(r["close"]))
    days = sorted(daily)
    rv = {}
    for k in range(21, len(days)):
        rets = [math.log(daily[days[j]] / daily[days[j - 1]]) for j in range(k - 20, k)]
        rv[days[k]] = statistics.stdev(rets) * math.sqrt(252)
    expiries = sorted(p.name for p in a.options_dir.iterdir() if p.is_dir())
    rows = []
    for d in days:
        if d not in rv or d not in spot_at or d < "2020-01-01":
            continue
        S = spot_at[d][1]
        dd = dt.date.fromisoformat(d)
        for e in expiries:
            dte = (dt.date.fromisoformat(e) - dd).days
            if dte < a.min_dte:
                continue
            if dte > a.max_dte:
                break
            K = round(S / 50) * 50
            ed = dt.date.fromisoformat(e)
            p = a.options_dir / e / f"NIFTY_{K}_PE_{ed.day:02d}_{MON[ed.month - 1]}_{ed.year % 100:02d}.csv"
            if not p.exists():
                continue
            px = None
            with p.open(encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    if r["timestamp"][:10] == d and r["timestamp"][11:16] <= a.time:
                        px = float(r["close"])
            if not px:
                continue
            T = (dte - (15.5 - 15.0) / 24) / 365.0
            iv = implied(px, S, K, T, a.rate)
            if iv is None:
                continue
            # premium of an exactly-ATM put (K = S) at this IV, as % of spot
            rows.append({"day": d, "expiry": e, "dte": dte, "spot": S, "strike": K, "put": px, "iv": iv, "rv20": rv[d],
                         "ratio": iv / rv[d], "atm_pct": bs_put(S, S, T, iv, a.rate) / S * 100})
    a.results_dir.mkdir(parents=True, exist_ok=True)
    with (a.results_dir / f"{a.tag}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.5f}" if isinstance(v, float) else v) for k, v in r.items()})
    buckets = [(3, 7), (8, 15), (16, 30), (31, 45), (46, 60)]
    L = ["# ATM put pricing calibration on NIFTY (2020–2026)", "",
         f"- {len(rows):,} day × expiry observations: ATM put at {a.time}, IV backed out with Black-Scholes (r = {a.rate:g}).",
         "- RV20 = 20-day close-to-close vol from prior sessions only (known before the day).",
         "- Ratio = IV / RV20. Used to price stock puts as BS(IV = ratio × stock RV20).", "",
         "| Days to expiry | n | Median IV | Median RV20 | Median IV/RV20 | IQR of ratio | Median ATM put, % of spot |",
         "|---|---:|---:|---:|---:|---|---:|"]
    for lo, hi in buckets:
        b = [r for r in rows if lo <= r["dte"] <= hi]
        if len(b) < 5:
            continue
        q = statistics.quantiles([r["ratio"] for r in b], n=4)
        L.append(f"| {lo}–{hi} | {len(b):,} | {statistics.median(r['iv'] for r in b) * 100:.1f}% | "
                 f"{statistics.median(r['rv20'] for r in b) * 100:.1f}% | {statistics.median(r['ratio'] for r in b):.2f} | "
                 f"{q[0]:.2f}–{q[2]:.2f} | {statistics.median(r['atm_pct'] for r in b):.2f}% |")
    L += ["", "## By year (all expiries 3–60 days)", "", "| Year | n | Median IV/RV20 |", "|---|---:|---:|"]
    for y in sorted({r["day"][:4] for r in rows}):
        b = [r["ratio"] for r in rows if r["day"][:4] == y]
        L.append(f"| {y} | {len(b):,} | {statistics.median(b):.2f} |")
    allr = [r["ratio"] for r in rows if r["dte"] >= 8]
    L += ["", f"Overall median IV/RV20 (8–60 days): **{statistics.median(allr):.2f}**."]
    (a.results_dir / f"{a.tag}_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
