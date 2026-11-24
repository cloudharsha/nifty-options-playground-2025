#!/usr/bin/env python3
"""Retest of the 25-SMA overnight short with direction controls.

The original sweep (run_short_atm_nifty_ma_weekly_overnight_offsets_2020_2026.py)
only ever traded the side the signal picked, so it cannot say whether the
signal is doing anything. This script prices BOTH sides every night at the
same strike offset and then compares, on exactly the same nights:

- signal    : above SMA -> short PE, below -> short CE (the strategy)
- inverted  : the opposite side every night
- always_pe : short PE every night, ignoring the signal
- always_ce : short CE every night, ignoring the signal
- random    : a coin flip per night, repeated over many seeds

A night is kept only when both sides have an exact 15:29 entry bar and an
exact next-day 09:16 exit bar, so every series trades the identical set of
nights. Entry/exit/cost rules are otherwise unchanged from the original.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import json
import random
import statistics
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple


IST_SUFFIX = "+05:30"
CAPITAL = 10_00_000.0
DAYWISE_FILENAME = "overnight_short_retest_2020_2026_daywise.csv"
METRICS_FILENAME = "overnight_short_retest_2020_2026_metrics.json"
SUMMARY_FILENAME = "overnight_short_retest_2020_2026_summary.md"


@dataclass
class SpotRow:
    timestamp: str
    open_value: float
    close_value: float


@dataclass
class Night:
    entry_date: str
    exit_date: str
    expiry_date: str
    expiry_eve: bool          # exit day is the expiry day
    qty: int
    signal_side: str          # side the signal sells
    spot_entry: float         # 15:15 bar close (~15:30), approximate
    spot_exit: float          # next-day 09:15 bar open
    # per offset label -> {"PE": pts, "CE": pts} raw (entry - exit) premium points
    pts: Dict[str, Dict[str, float]]


def qty_for_expiry(expiry_date: str) -> int:
    # Same ~300 quantity as the original sweep; lot sizes changed but the
    # lots x lot_size product was held at 300 until the 65-lot era.
    return 300 if expiry_date <= "2025-12-30" else 325


def parse_args() -> argparse.Namespace:
    repo_root = Path(__file__).resolve().parents[3]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--spot-file", type=Path,
                        default=repo_root / "nifty" / "NIFTY50_INDEX_15m_last_7y.csv")
    parser.add_argument("--options-dir", type=Path,
                        default=repo_root / "NiftyOptions_2020_2026" / "Options")
    parser.add_argument("--results-dir", type=Path,
                        default=repo_root / "backtesting" / "results" / "25ma-overnight" / "retest")
    parser.add_argument("--signal-time", default="15:00")
    parser.add_argument("--entry-time", default="15:29")
    parser.add_argument("--exit-time", default="09:16")
    parser.add_argument("--ma-period", type=int, default=25)
    parser.add_argument("--offsets", nargs="+", default=["ITM_300", "ITM_200", "ITM_100", "ATM_0", "OTM_100"])
    parser.add_argument("--brokerage-per-order", type=float, default=25.0)
    parser.add_argument("--slippages", type=float, nargs="+", default=[1.0, 2.0, 3.0])
    parser.add_argument("--random-seeds", type=int, default=1000)
    return parser.parse_args()


def ts(day: str, hhmm: str) -> str:
    return f"{day}T{hhmm}:00{IST_SUFFIX}"


def round_to_50(price: float) -> int:
    r = price % 50
    return int(price - r) if r < 25 else int(price - r) + 50


def strike_for(atm: int, side: str, label: str) -> int:
    moneyness, pts = label.split("_")
    off = int(pts)
    if moneyness == "ATM":
        return atm
    # ITM for a PE is above ATM; ITM for a CE is below ATM.
    sign = 1 if (side == "PE") == (moneyness == "ITM") else -1
    return atm + sign * off


def load_spot(path: Path) -> Tuple[List[SpotRow], Dict[str, int], List[str]]:
    rows: List[SpotRow] = []
    index: Dict[str, int] = {}
    days: List[str] = []
    with path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            index[row["timestamp"]] = len(rows)
            rows.append(SpotRow(row["timestamp"], float(row["open"]), float(row["close"])))
            day = row["timestamp"][:10]
            if not days or days[-1] != day:
                days.append(day)
    return rows, index, days


_contract_cache: Dict[Path, Optional[Dict[str, float]]] = {}


def option_opens(path: Path) -> Optional[Dict[str, float]]:
    if path not in _contract_cache:
        if not path.exists():
            _contract_cache[path] = None
        else:
            with path.open("r", encoding="utf-8", newline="") as handle:
                _contract_cache[path] = {r["timestamp"]: float(r["open"]) for r in csv.DictReader(handle)}
    return _contract_cache[path]


def build_nights(args: argparse.Namespace) -> Tuple[List[Night], Dict[str, int]]:
    spot, index, days = load_spot(args.spot_file)
    expiries = sorted(p.name for p in args.options_dir.iterdir() if p.is_dir())
    nights: List[Night] = []
    dropped = {"no_signal": 0, "pre_options": 0, "missing_contract_or_bar": 0}

    for i, day in enumerate(days[:-1]):
        if day < expiries[0][:4] + "-01-01":
            dropped["pre_options"] += 1
            continue
        sig_idx = index.get(ts(day, args.signal_time))
        if sig_idx is None or sig_idx + 1 < args.ma_period:
            dropped["no_signal"] += 1
            continue
        close = spot[sig_idx].close_value
        sma = sum(r.close_value for r in spot[sig_idx - args.ma_period + 1: sig_idx + 1]) / args.ma_period
        if close == sma:
            dropped["no_signal"] += 1
            continue
        signal_side = "PE" if close > sma else "CE"
        next_day = days[i + 1]
        expiry = next((e for e in expiries if e > day), None)
        if expiry is None:
            dropped["missing_contract_or_bar"] += 1
            continue
        atm = round_to_50(close)
        suffix = datetime.datetime.strptime(expiry, "%Y-%m-%d").strftime("%d_%b_%y").upper()
        entry_ts, exit_ts = ts(day, args.entry_time), ts(next_day, args.exit_time)

        pts: Dict[str, Dict[str, float]] = {}
        complete = True
        for label in args.offsets:
            pts[label] = {}
            for side in ("PE", "CE"):
                opens = option_opens(args.options_dir / expiry / f"NIFTY_{strike_for(atm, side, label)}_{side}_{suffix}.csv")
                if opens is None or entry_ts not in opens or exit_ts not in opens:
                    complete = False
                    break
                pts[label][side] = opens[entry_ts] - opens[exit_ts]
            if not complete:
                break
        if not complete:
            dropped["missing_contract_or_bar"] += 1
            continue

        entry_bar = index.get(ts(day, "15:15"))
        exit_bar = index.get(ts(next_day, "09:15"))
        nights.append(Night(
            entry_date=day, exit_date=next_day, expiry_date=expiry,
            expiry_eve=(next_day == expiry), qty=qty_for_expiry(expiry),
            signal_side=signal_side,
            spot_entry=spot[entry_bar].close_value if entry_bar is not None else float("nan"),
            spot_exit=spot[exit_bar].open_value if exit_bar is not None else float("nan"),
            pts=pts,
        ))
    return nights, dropped


def net_rs(n: Night, label: str, side: str, slip: float, brokerage: float) -> float:
    return (n.pts[label][side] - 2 * slip) * n.qty - 2 * brokerage


def other(side: str) -> str:
    return "CE" if side == "PE" else "PE"


def series_stats(vals: List[float], dates: List[str]) -> Dict[str, float]:
    cum = peak = dd = 0.0
    for v in vals:
        cum += v
        peak = max(peak, cum)
        dd = max(dd, peak - cum)
    wins = [v for v in vals if v > 0]
    losses = [v for v in vals if v < 0]
    years = (datetime.date.fromisoformat(dates[-1]) - datetime.date.fromisoformat(dates[0])).days / 365.25
    ratio = 1 + cum / CAPITAL
    cagr = (ratio ** (1 / years) - 1) * 100 if ratio > 0 else -100.0
    return {
        "trades": len(vals), "net": cum, "win_pct": 100 * len(wins) / len(vals),
        "pf": sum(wins) / -sum(losses) if losses else float("inf"),
        "avg": cum / len(vals), "max_dd": dd, "cagr": cagr,
        "ret_dd": cum / dd if dd else float("inf"),
        "worst": min(vals), "best": max(vals),
    }


def main() -> None:
    args = parse_args()
    args.results_dir.mkdir(parents=True, exist_ok=True)
    nights, dropped = build_nights(args)
    dates = [n.entry_date for n in nights]
    brk = args.brokerage_per_order
    base_slip = args.slippages[0]

    rules = {
        "signal": lambda n: n.signal_side,
        "inverted": lambda n: other(n.signal_side),
        "always_pe": lambda n: "PE",
        "always_ce": lambda n: "CE",
    }

    metrics: Dict = {
        "nights": len(nights), "dropped": dropped,
        "first": dates[0], "last": dates[-1],
        "signal_pe_nights": sum(1 for n in nights if n.signal_side == "PE"),
        "offsets": {}, "slippage": {}, "yearly": {}, "expiry_eve": {}, "spot": {},
    }

    rng_master = random.Random(20261005)
    seeds = [rng_master.randrange(1 << 30) for _ in range(args.random_seeds)]

    for label in args.offsets:
        entry: Dict = {}
        for name, rule in rules.items():
            vals = [net_rs(n, label, rule(n), base_slip, brk) for n in nights]
            entry[name] = series_stats(vals, dates)
        rand_nets, rand_dds = [], []
        for seed in seeds:
            rng = random.Random(seed)
            vals = [net_rs(n, label, rng.choice(("PE", "CE")), base_slip, brk) for n in nights]
            s = series_stats(vals, dates)
            rand_nets.append(s["net"])
            rand_dds.append(s["max_dd"])
        sig_net = entry["signal"]["net"]
        entry["random"] = {
            "median_net": statistics.median(rand_nets),
            "p5_net": sorted(rand_nets)[int(0.05 * len(rand_nets))],
            "p95_net": sorted(rand_nets)[int(0.95 * len(rand_nets))],
            "median_dd": statistics.median(rand_dds),
            "signal_percentile": 100 * sum(1 for x in rand_nets if x < sig_net) / len(rand_nets),
            "median_cagr": series_stats([0.0] * (len(nights) - 1) + [statistics.median(rand_nets)], dates)["cagr"],
            "nets": sorted(round(x) for x in rand_nets),
        }
        # Equity curves for the report (cumulative, one point per night).
        curves = {}
        for name, rule in rules.items():
            cum, pts_out = 0.0, []
            for n in nights:
                cum += net_rs(n, label, rule(n), base_slip, brk)
                pts_out.append(round(cum))
            curves[name] = pts_out
        entry["curves"] = curves
        metrics["offsets"][label] = entry

    for slip in args.slippages:
        metrics["slippage"][str(slip)] = {
            label: {name: series_stats([net_rs(n, label, rule(n), slip, brk) for n in nights], dates)
                    for name, rule in (("signal", rules["signal"]), ("inverted", rules["inverted"]))}
            for label in args.offsets
        }

    for label in args.offsets:
        by_year: Dict[str, Dict[str, float]] = {}
        for n in nights:
            y = by_year.setdefault(n.entry_date[:4], {"nights": 0, "signal": 0.0, "inverted": 0.0,
                                                      "always_pe": 0.0, "always_ce": 0.0})
            y["nights"] += 1
            for name, rule in rules.items():
                y[name] += net_rs(n, label, rule(n), base_slip, brk)
        metrics["yearly"][label] = by_year

        eve: Dict[str, Dict[str, float]] = {}
        for n in nights:
            key = "expiry_eve" if n.expiry_eve else "other"
            e = eve.setdefault(key, {"nights": 0, "signal": 0.0, "inverted": 0.0})
            e["nights"] += 1
            e["signal"] += net_rs(n, label, n.signal_side, base_slip, brk)
            e["inverted"] += net_rs(n, label, other(n.signal_side), base_slip, brk)
        metrics["expiry_eve"][label] = eve

    # Spot-only check: does the signal call the overnight move?
    hits = total = 0
    fut_signal = fut_long = 0.0
    up_after_pe = up_after_ce = n_pe = n_ce = 0
    for n in nights:
        move = n.spot_exit - n.spot_entry
        if move != move:  # NaN
            continue
        total += 1
        direction = 1 if n.signal_side == "PE" else -1
        hits += 1 if direction * move > 0 else 0
        fut_signal += direction * move
        fut_long += move
        if n.signal_side == "PE":
            n_pe += 1
            up_after_pe += 1 if move > 0 else 0
        else:
            n_ce += 1
            up_after_ce += 1 if move > 0 else 0
    metrics["spot"] = {
        "nights": total, "hit_pct": 100 * hits / total,
        "signal_points": fut_signal, "always_long_points": fut_long,
        "up_pct_after_above_sma": 100 * up_after_pe / n_pe,
        "up_pct_after_below_sma": 100 * up_after_ce / n_ce,
        "n_above": n_pe, "n_below": n_ce,
    }

    with (args.results_dir / DAYWISE_FILENAME).open("w", encoding="utf-8", newline="") as handle:
        w = csv.writer(handle)
        header = ["entry_date", "exit_date", "expiry_date", "expiry_eve", "qty", "signal_side",
                  "spot_entry_approx", "spot_exit"]
        for label in args.offsets:
            header += [f"{label}_PE_pts", f"{label}_CE_pts"]
        w.writerow(header)
        for n in nights:
            row = [n.entry_date, n.exit_date, n.expiry_date, int(n.expiry_eve), n.qty, n.signal_side,
                   n.spot_entry, n.spot_exit]
            for label in args.offsets:
                row += [f"{n.pts[label]['PE']:.2f}", f"{n.pts[label]['CE']:.2f}"]
            w.writerow(row)

    with (args.results_dir / METRICS_FILENAME).open("w", encoding="utf-8") as handle:
        json.dump(metrics, handle, indent=1)

    lines = [
        "# 25-SMA Overnight Short — Retest With Direction Controls (2020-2026)", "",
        f"- Matched nights (both sides tradable at every offset): `{len(nights)}` ({dates[0]} to {dates[-1]})",
        f"- Dropped: `{dropped}`",
        f"- Costs: Rs {brk:.0f}/order, {base_slip} pt/order slippage; capital Rs 10L, CAGR over the traded span",
        f"- Random control: {args.random_seeds} seeds, coin-flip side per night", "",
        "| Offset | Signal net | Signal CAGR | Signal DD | Inverted net | Always PE | Always CE | Random median | Signal pctile vs random |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for label in args.offsets:
        e = metrics["offsets"][label]
        lines.append(
            f"| {label} | {e['signal']['net']:,.0f} | {e['signal']['cagr']:.2f}% | {e['signal']['max_dd']:,.0f} | "
            f"{e['inverted']['net']:,.0f} | {e['always_pe']['net']:,.0f} | {e['always_ce']['net']:,.0f} | "
            f"{e['random']['median_net']:,.0f} | {e['random']['signal_percentile']:.1f} |"
        )
    sp = metrics["spot"]
    lines += ["", f"Spot hit rate of the signal on the overnight move: {sp['hit_pct']:.1f}% over {sp['nights']} nights.", ""]
    (args.results_dir / SUMMARY_FILENAME).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
