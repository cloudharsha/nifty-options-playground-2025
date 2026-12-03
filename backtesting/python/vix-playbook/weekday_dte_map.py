#!/usr/bin/env python3
"""Which existing daily strategies suit Mondays, Wednesdays and Fridays?

Reads existing result CSVs (no re-simulation) for strategies that trade every
session. It puts each session in a bucket by sessions to its index's weekly expiry
(DTE), because option P/L depends on DTE, not on the weekday name: NIFTY expired
on Thursday until Aug 2025 and on Tuesday since. It then maps the buckets to the
current calendar (NIFTY Tue, SENSEX Thu expiry):
  Mon = NIFTY DTE 1 / SENSEX DTE 3, Wed = NIFTY DTE 4 / SENSEX DTE 1,
  Fri = NIFTY DTE 2 / SENSEX DTE 4.
The metric is net bps per share of the prior session's spot open. Intraday straddle
rows are re-costed for 1 lot (NIFTY lot by era, SENSEX 20) with full statutory costs.
The other strategies keep their own cost model. Rupees per session use 1 lot today
(NIFTY 24,000 x 65, SENSEX 79,000 x 20).
"""
from __future__ import annotations

import argparse
import bisect
import csv
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STT = [("2023-03-31", 0.0005), ("2024-09-30", 0.000625), ("2026-03-31", 0.001), ("9999-12-31", 0.0015)]
MAP = {"Mon": {"NIFTY": 1, "SENSEX": 3}, "Wed": {"NIFTY": 4, "SENSEX": 1}, "Fri": {"NIFTY": 2, "SENSEX": 4}}
REF = {"NIFTY": (24000, 65), "SENSEX": (79000, 20)}


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", type=Path, default=ROOT / "backtesting" / "results")
    ap.add_argument("--nifty-spot", type=Path, default=ROOT / "nifty" / "NIFTY50_INDEX_5m_last_7y.csv")
    ap.add_argument("--sensex-spot", type=Path, default=ROOT / "nifty" / "SENSEX_INDEX_5m_last_7y.csv")
    ap.add_argument("--nifty-options", type=Path, default=ROOT / "NiftyOptions_2020_2026" / "Options")
    ap.add_argument("--sensex-options", type=Path, default=ROOT / "SensexOptions_2024_2026" / "Options")
    ap.add_argument("--out", type=Path, default=ROOT / "backtesting" / "results" / "vix-playbook" / "weekday_dte_map_summary.md")
    return ap.parse_args()


def order_cost(p, q, sell, d):
    t = max(p, 0) * q
    ex, se = 0.0003503 * t, 1e-6 * t
    stt = next(r for c, r in STT if d <= c) * t if sell else 0.0
    return 20 + ex + se + stt + (0 if sell else 3e-5 * t) + 0.18 * (20 + ex + se)


def lot(e):
    for c, l in (("2021-10-06", 75), ("2024-04-25", 50), ("2024-11-21", 25), ("2025-12-30", 75), ("9999", 65)):
        if e <= c:
            return l


def first_opens(path):
    out = {}
    for r in csv.DictReader(path.open(encoding="utf-8")):
        out.setdefault(r["timestamp"][:10], float(r["open"]))
    return out


def straddle(path, ix):
    out = []
    for r in csv.DictReader(path.open(encoding="utf-8")):
        if r["status"] != "TRADED":
            continue
        d, q = r["entry_date"], float(r["quantity"])
        pts = float(r["gross_pnl"]) / q                  # per share, already after the file's 0.5 pt slippage
        L = lot(r["expiry_date"]) if ix == "NIFTY" else 20
        c = (order_cost(float(r["ce_entry_open"]), L, True, d) + order_cost(float(r["pe_entry_open"]), L, True, d)
             + order_cost(float(r["ce_exit_price"]), L, False, d) + order_cost(float(r["pe_exit_price"]), L, False, d))
        out.append((d, pts * L - c, L, ix))
    return out


def generic(path, dcol, net, qcol, status, ok=("TRADED",), ix="NIFTY", qty=None):
    out = []
    for r in csv.DictReader(path.open(encoding="utf-8")):
        if r[status].strip().upper() not in ok:
            continue
        try:
            n, q = float(r[net]), qty or float(r[qcol])
        except ValueError:
            continue
        out.append((r[dcol][:10], n, q, ix))
    return out


def tstat(x):
    return st.mean(x) / (st.stdev(x) / len(x) ** 0.5) if len(x) > 2 and st.stdev(x) > 0 else 0.0


def main():
    a = parse_args()
    R = a.results
    spot = {"NIFTY": first_opens(a.nifty_spot), "SENSEX": first_opens(a.sensex_spot)}
    days = sorted(spot["NIFTY"])
    E = {"NIFTY": sorted(p.name for p in a.nifty_options.iterdir() if p.is_dir()),
         "SENSEX": sorted(p.name for p in a.sensex_options.iterdir() if p.is_dir())}
    S = {
        "NIFTY straddle 09:20, 20% SL/leg": straddle(R / "intraday-straddle/intraday_atm_straddle_expiry_incl_nifty_daywise.csv", "NIFTY"),
        "NIFTY straddle 09:20, 40% SL/leg": straddle(R / "intraday-straddle/intraday_atm_straddle_expiry_incl_nifty_sl40_daywise.csv", "NIFTY"),
        "NIFTY straddle 09:20, 50% SL/leg": straddle(R / "intraday-straddle/intraday_atm_straddle_expiry_incl_nifty_sl50_daywise.csv", "NIFTY"),
        "SENSEX straddle 09:20, 20% SL/leg": straddle(R / "intraday-straddle/intraday_atm_straddle_expiry_incl_sensex_daywise.csv", "SENSEX"),
        "Adjusted straddle, daily (300 qty, own costs)": generic(
            R / "adjusted-straddle-half-add/adjusted_straddle_half_add_2020_2026_intraday_otm_srch5_fb_cap3_0dte_q300_stat_slip0.2_brk20_cycles.csv",
            "entry_date", "net_pnl", None, "traded", ("YES", "1", "TRUE"), qty=300.0),
        "Short strangle +-800": generic(R / "short-strangle-800/short_strangle_800_intraday_2020_2026_daywise.csv",
                                        "date", "net_pnl", "qty", "status"),
        "Opening-range breakout (option)": generic(
            R / "directional-intraday/opening_range_breakout_2020_2026_or30_close_r1.5_min0_lots1_daywise.csv",
            "entry_date", "option_net", "qty", "option_status"),
        "Prev-day range breakout (option)": generic(
            R / "directional-intraday/prev_day_range_breakout_2020_2026_skip_atr1.5_r1.5_buf0_lots1_daywise.csv",
            "entry_date", "option_net", "qty", "option_status"),
        "Opening gap fade/go (option)": generic(
            R / "directional-intraday/opening_gap_2020_2026_fade30-100_go150_stall3_r1.5_lots1_daywise.csv",
            "entry_date", "option_net", "qty", "option_status"),
    }

    def dte(d, ix):
        e = E[ix]
        k = bisect.bisect_left(e, d)
        return bisect.bisect_left(days, e[k]) - bisect.bisect_left(days, d) if k < len(e) else None

    def prior(d, ix):
        k = max(bisect.bisect_left(days, d) - 1, 0)
        return spot[ix].get(days[k])

    L = ["# Existing daily strategies by days to expiry, mapped to Mon / Wed / Fri", "",
         "Net bps per share of the prior spot. Brackets: t-stat, sessions, years with a positive mean. "
         "Mon/Wed/Fri now = mean rupees per session at 1 lot today (Mon = NIFTY DTE 1 / SENSEX DTE 3; "
         "Wed = NIFTY DTE 4 / SENSEX DTE 1; Fri = NIFTY DTE 2 / SENSEX DTE 4).", "",
         "| Strategy | Sessions | All-day bps | t | DTE 0 (expiry) | DTE 1 | DTE 2 | DTE 3 | DTE 4+ | Mon now | Wed now | Fri now |",
         "|---|---:|---:|---:|---|---|---|---|---|---:|---:|---:|"]
    for name, rows in S.items():
        ix, B = rows[0][3], {}
        for d, n, q, _ in rows:
            sp, k = prior(d, ix), dte(d, ix)
            if sp and k is not None and q > 0:
                B.setdefault(min(k, 4), []).append((d, n / q / sp * 1e4))
        allb = [b for v in B.values() for _, b in v]
        line = [name, str(len(allb)), f"{st.mean(allb):+.2f}", f"{tstat(allb):+.1f}"]
        for k in range(5):
            x = [b for _, b in B.get(k, [])]
            if not x:
                line.append("—")
                continue
            yrs = {}
            for d, b in B[k]:
                yrs.setdefault(d[:4], []).append(b)
            py = sum(st.mean(v) > 0 for v in yrs.values())
            line.append(f"{st.mean(x):+.2f} (t {tstat(x):+.1f}, n {len(x)}, {py}/{len(yrs)} yrs)")
        sp, l = REF[ix]
        for wd in ("Mon", "Wed", "Fri"):
            x = [b for _, b in B.get(MAP[wd][ix], [])]
            line.append(f"Rs {st.mean(x) * sp * l / 1e4:+,.0f}" if x else "—")
        L.append("| " + " | ".join(line) + " |")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
