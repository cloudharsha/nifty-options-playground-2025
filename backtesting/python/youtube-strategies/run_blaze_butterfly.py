#!/usr/bin/env python3
"""Blaze Butterfly: zero-adjustment NIFTY 1:2:1 broken-wing put fly, Monday 15:16 entry.

Video: Sourabh Sisodiya with Kundan, "The Zero-Adjustment Options Strategy Explained |
Strategy + Backtest Results" (2026-09-24), https://www.youtube.com/watch?v=B0wkNECz3K8

Rules as stated (timestamps in the video):
  - NIFTY puts; hold at most 5 days [slide 13:50, 13:32]; no adjustments [13:28].
  - Expiry "bi-weekly": on Monday skip tomorrow's expiry and trade the next one (8 DTE)
    [13:41-13:53]. Implemented as the first expiry >= --min-dte calendar days out.
  - Entry Monday 15:16 [slide, 13:58].
  - ATM = spot rounded to 50; if that is a 50-strike, use the 100-strike below [15:31, 18:52].
  - Buy 1 PE ATM-200, sell 2 PE ATM-400, buy 1 PE ATM-800 [15:20-16:04].
  - Net credit <= 0.6% of margin, else shift all legs one 100-strike further OTM, same
    spacing, until it fits [19:26-20:37]; net debit <= 0.7% of margin [14:50].
  - Target +1% and stop -1% of deployed margin on combined MTM [14:31]; exit by Friday [17:10].
  - Size ~Rs 10L: 13 lots at ~Rs 75k margin per fly [21:44].

Approximations (see the doc section): margin = --margin-pct of spot x lot per fly (StockMock
showed 4.75-5.55%); debit > 0.7% also shifts the fly further OTM (not shown in the video;
on the data only an OTM shift shrinks a debit); target/stop
checked on one-minute closes and filled at the next minute's opens.

Python 3.13, standard library only.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import math
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

REPO = Path(__file__).resolve().parents[3]

STT_ERAS: List[Tuple[dt.date, float]] = [
    (dt.date(2023, 3, 31), 0.000500),
    (dt.date(2024, 9, 30), 0.000625),
    (dt.date(2026, 3, 31), 0.001000),
    (dt.date(9999, 12, 31), 0.001500),
]

MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def stt_sell_rate(day: str) -> float:
    d = dt.date.fromisoformat(day)
    for cutoff, rate in STT_ERAS:
        if d <= cutoff:
            return rate
    return STT_ERAS[-1][1]


def lot_size(expiry: str) -> int:
    d = dt.date.fromisoformat(expiry)
    if d <= dt.date(2021, 10, 6):
        return 75
    if d <= dt.date(2024, 4, 25):
        return 50
    if d <= dt.date(2024, 11, 21):
        return 25
    if d <= dt.date(2025, 12, 31):
        return 75
    return 65


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--spot-file", type=Path, default=REPO / "nifty" / "NIFTY50_INDEX_5m_last_7y.csv")
    p.add_argument("--options-dir", type=Path, default=REPO / "NiftyOptions_2020_2026" / "Options")
    p.add_argument("--results-dir", type=Path,
                   default=REPO / "backtesting" / "results" / "youtube-strategies" / "blaze-butterfly")
    p.add_argument("--start-date", default="2025-01-01")
    p.add_argument("--end-date", default="2026-12-31")
    p.add_argument("--entry-weekday", type=int, default=0, help="0=Mon ... 4=Fri")
    p.add_argument("--entry-time", default="15:16")
    p.add_argument("--exit-weekday", type=int, default=4,
                   help="time exit on this weekday of the entry week (or the last trading day before it)")
    p.add_argument("--exit-time", default="15:20")
    p.add_argument("--hold-days", type=int, default=0,
                   help="if >0, time exit after this many trading days instead of --exit-weekday")
    p.add_argument("--min-dte", type=int, default=7, help="first expiry at least this many calendar days out")
    p.add_argument("--upper-otm", type=int, default=200, help="long leg distance below ATM")
    p.add_argument("--mid-gap", type=int, default=200, help="short strike = upper - this")
    p.add_argument("--lower-gap", type=int, default=400, help="lower long = short - this")
    p.add_argument("--strike-step", type=int, default=100)
    p.add_argument("--max-credit-pct", type=float, default=0.6, help="%% of margin")
    p.add_argument("--max-debit-pct", type=float, default=0.7, help="%% of margin")
    p.add_argument("--no-credit-filter", action="store_true")
    p.add_argument("--debit-action", choices=("shift", "skip"), default="shift",
                   help="shift = move all legs further OTM until the debit fits; skip = no trade")
    p.add_argument("--target-pct", type=float, default=1.0, help="%% of deployed margin; 0 = off")
    p.add_argument("--stop-pct", type=float, default=1.0, help="%% of deployed margin; 0 = off")
    p.add_argument("--margin-pct", type=float, default=5.2,
                   help="margin per fly as %% of spot x lot (StockMock showed 4.75-5.55)")
    p.add_argument("--capital", type=float, default=10_00_000.0, help="deployed capital and CAGR base")
    p.add_argument("--lots", type=int, default=0, help="fixed lots; 0 = floor(capital / margin per fly)")
    p.add_argument("--brokerage-per-order", type=float, default=20.0)
    p.add_argument("--exchange-rate", type=float, default=0.0003503)
    p.add_argument("--sebi-rate", type=float, default=0.000001)
    p.add_argument("--stamp-rate", type=float, default=0.00003)
    p.add_argument("--gst-rate", type=float, default=0.18)
    p.add_argument("--slippage-points", type=float, default=0.5)
    p.add_argument("--no-costs", action="store_true", help="zero brokerage/taxes (slippage still applies)")
    p.add_argument("--tag", default="", help="suffix for output names")
    return p.parse_args()


# --------------------------------------------------------------------------- data
Series = Dict[str, Tuple[float, float, float, float]]  # "YYYY-MM-DD HH:MM" -> o,h,l,c


def load_series(path: Path) -> Optional[Series]:
    out: Series = {}
    try:
        with path.open(newline="") as fh:
            r = csv.reader(fh)
            next(r, None)
            for row in r:
                if len(row) < 5:
                    continue
                out[row[0][:10] + " " + row[0][11:16]] = (float(row[1]), float(row[2]), float(row[3]), float(row[4]))
    except FileNotFoundError:
        return None
    return out or None


class Chain:
    def __init__(self, options_dir: Path):
        self.dir = options_dir
        self.cache: Dict[Tuple[str, int], Optional[Series]] = {}
        self.expiries = sorted(d for d in os.listdir(options_dir) if len(d) == 10 and d[4] == "-")

    def get(self, expiry: str, strike: int) -> Optional[Series]:
        key = (expiry, strike)
        if key not in self.cache:
            d = dt.date.fromisoformat(expiry)
            name = f"NIFTY_{strike}_PE_{d.day:02d}_{MONTHS[d.month - 1]}_{d.year % 100:02d}.csv"
            self.cache[key] = load_series(self.dir / expiry / name)
        return self.cache[key]

    def drop(self, expiry: str) -> None:
        for k in [k for k in self.cache if k[0] == expiry]:
            del self.cache[k]


def close_at(s: Series, ts: str) -> Optional[float]:
    """Close of bar ts, else the latest earlier bar of the same day (never a later bar)."""
    if ts in s:
        return s[ts][3]
    day, hm = ts[:10], ts[11:]
    h, m = int(hm[:2]), int(hm[3:])
    t = h * 60 + m
    while t > 9 * 60 + 15:
        t -= 1
        k = f"{day} {t // 60:02d}:{t % 60:02d}"
        if k in s:
            return s[k][3]
    return None


def fill_at(s: Series, ts: str) -> Optional[float]:
    """Fill at minute ts: that bar's open, else the latest earlier same-day close."""
    if ts in s:
        return s[ts][0]
    return close_at(s, ts)


def minutes(day: str, start: str, end: str) -> List[str]:
    h, m = map(int, start.split(":"))
    eh, em = map(int, end.split(":"))
    out = []
    t, te = h * 60 + m, eh * 60 + em
    while t <= te:
        out.append(f"{day} {t // 60:02d}:{t % 60:02d}")
        t += 1
    return out


def prev_minute(ts: str) -> str:
    h, m = int(ts[11:13]), int(ts[14:16])
    t = h * 60 + m - 1
    return f"{ts[:10]} {t // 60:02d}:{t % 60:02d}"


# --------------------------------------------------------------------------- trade
@dataclass
class Trade:
    entry_date: str
    expiry: str = ""
    status: str = "SKIPPED"
    skip_reason: str = ""
    spot: float = 0.0
    atm: int = 0
    k_up: int = 0
    k_mid: int = 0
    k_low: int = 0
    shifts: int = 0
    lot: int = 0
    lots: int = 0
    qty: int = 0
    margin: float = 0.0
    net_credit_pts: float = 0.0
    credit_pct_margin: float = 0.0
    exit_ts: str = ""
    exit_reason: str = ""
    worst_mtm: float = 0.0
    best_mtm: float = 0.0
    gross_pnl: float = 0.0
    slippage: float = 0.0
    costs: float = 0.0
    net_pnl: float = 0.0
    legs: List[Tuple[int, int, float, float]] = field(default_factory=list)  # strike, sign, entry, exit


def order_cost(a: argparse.Namespace, price: float, qty: int, is_sell: bool, day: str) -> float:
    if a.no_costs:
        return 0.0
    turnover = max(price, 0.0) * qty
    exch = a.exchange_rate * turnover
    sebi = a.sebi_rate * turnover
    stt = stt_sell_rate(day) * turnover if is_sell else 0.0
    stamp = 0.0 if is_sell else a.stamp_rate * turnover
    gst = a.gst_rate * (a.brokerage_per_order + exch + sebi)
    return a.brokerage_per_order + exch + sebi + stt + stamp + gst


def spot_before(spot: Dict[str, float], day: str, hhmm: str) -> Optional[float]:
    """Close of the latest 5-min spot bar that has closed by hhmm on day."""
    h, m = map(int, hhmm.split(":"))
    t = h * 60 + m - 5
    t -= t % 5
    while t >= 9 * 60 + 15:
        k = f"{day} {t // 60:02d}:{t % 60:02d}"
        if k in spot:
            return spot[k]
        t -= 5
    return None


def run(a: argparse.Namespace) -> List[Trade]:
    spot: Dict[str, float] = {}
    with a.spot_file.open(newline="") as fh:
        r = csv.reader(fh)
        next(r)
        for row in r:
            spot[row[0][:10] + " " + row[0][11:16]] = float(row[4])
    days = sorted({k[:10] for k in spot if a.start_date <= k[:10] <= a.end_date})
    chain = Chain(a.options_dir)
    last_opt_day = max(chain.expiries[-1], days[-1]) if days else ""
    trades: List[Trade] = []
    day_pos = {d: i for i, d in enumerate(days)}

    weeks: Dict[Tuple[int, int], List[str]] = {}
    for d in days:
        iso = dt.date.fromisoformat(d).isocalendar()
        weeks.setdefault((iso[0], iso[1]), []).append(d)

    for wk in sorted(weeks):
        wdays = weeks[wk]
        entry = next((d for d in wdays if dt.date.fromisoformat(d).weekday() == a.entry_weekday), None)
        if entry is None:
            continue
        t = Trade(entry_date=entry)
        trades.append(t)
        ed = dt.date.fromisoformat(entry)
        exps = [e for e in chain.expiries if (dt.date.fromisoformat(e) - ed).days >= a.min_dte]
        if not exps:
            t.skip_reason = "no expiry folder"
            continue
        t.expiry = exps[0]
        if (dt.date.fromisoformat(t.expiry) - ed).days > a.min_dte + 7:
            t.skip_reason = f"no weekly expiry {a.min_dte}-{a.min_dte + 7} days out (data gap)"
            continue
        # exit day
        if a.hold_days > 0:
            i = day_pos[entry] + a.hold_days
            exit_day = days[i] if i < len(days) else days[-1]
        else:
            cands = [d for d in days if d > entry and dt.date.fromisoformat(d).isocalendar()[:2] == wk
                     and dt.date.fromisoformat(d).weekday() <= a.exit_weekday]
            exit_day = cands[-1] if cands else entry
        if exit_day >= t.expiry:
            prior = [d for d in days if entry < d < t.expiry]
            exit_day = prior[-1] if prior else entry

        s = spot_before(spot, entry, a.entry_time)
        if s is None:
            t.skip_reason = "no spot bar"
            continue
        t.spot = s
        atm = int(round(s / 50.0)) * 50
        if atm % 100:
            atm -= 50
        t.atm = atm
        t.lot = lot_size(t.expiry)
        margin_fly = a.margin_pct / 100.0 * s * t.lot
        decide_ts = prev_minute(f"{entry} {a.entry_time}")
        fill_ts = f"{entry} {a.entry_time}"

        def legs_for(up: int) -> Optional[Tuple[List[Tuple[int, int, Series]], float]]:
            ks = [(up, +1), (up - a.mid_gap, -2), (up - a.mid_gap - a.lower_gap, +1)]
            out, net = [], 0.0
            for k, sign in ks:
                ser = chain.get(t.expiry, k)
                if ser is None:
                    return None
                px = close_at(ser, decide_ts)
                if px is None:
                    return None
                out.append((k, sign, ser))
                net += -sign * px  # credit positive
            return out, net

        up = atm - a.upper_otm
        got = legs_for(up)
        if got is None:
            t.skip_reason = "missing strike or no quote at entry"
            continue
        cap_credit = a.max_credit_pct / 100.0 * margin_fly / t.lot
        cap_debit = a.max_debit_pct / 100.0 * margin_fly / t.lot
        ok = True
        if not a.no_credit_filter:
            if a.debit_action == "skip" and -got[1] > cap_debit:
                ok = False
                t.skip_reason = f"debit {-got[1]:.1f} pts > {a.max_debit_pct}% of margin"
            # Both credit and debit shrink as the whole fly moves further OTM (checked on
            # the data), so either breach shifts all legs one strike further OTM.
            while ok and (got[1] > cap_credit or -got[1] > cap_debit):
                if t.shifts >= 30:
                    ok = False
                    t.skip_reason = "no strike set within the credit/debit band"
                    break
                up -= a.strike_step
                g = legs_for(up)
                if g is None:
                    ok = False
                    t.skip_reason = "credit/debit filter: ran out of strikes with quotes"
                    break
                got = g
                t.shifts += 1
        if not ok:
            continue
        legs, net = got
        t.k_up, t.k_mid, t.k_low = legs[0][0], legs[1][0], legs[2][0]
        t.lots = a.lots if a.lots > 0 else max(1, int(a.capital // margin_fly))
        t.qty = t.lots * t.lot
        t.margin = margin_fly * t.lots
        t.net_credit_pts = net
        t.credit_pct_margin = net * t.lot / margin_fly * 100.0

        entry_px = []
        for k, sign, ser in legs:
            px = fill_at(ser, fill_ts)
            if px is None:
                entry_px = []
                break
            entry_px.append(px)
        if not entry_px:
            t.skip_reason = "no fill at entry minute"
            continue

        if max(legs[0][2]) [:10] < exit_day:
            t.skip_reason = "options data ends before the exit day"
            continue

        target = a.target_pct / 100.0 * t.margin if a.target_pct > 0 else math.inf
        stop = -a.stop_pct / 100.0 * t.margin if a.stop_pct > 0 else -math.inf

        def mtm(ts: str, use_fill: bool) -> Optional[float]:
            tot = 0.0
            for (k, sign, ser), ep in zip(legs, entry_px):
                px = fill_at(ser, ts) if use_fill else close_at(ser, ts)
                if px is None:
                    return None
                tot += sign * (px - ep)
            return tot * t.qty

        exit_ts, reason = "", ""
        hold = [d for d in days if entry <= d <= exit_day]
        for d in hold:
            start = a.entry_time if d == entry else "09:15"
            end = a.exit_time if d == exit_day else "15:29"
            mins = minutes(d, start, end)
            for i, ts in enumerate(mins):
                if d == exit_day and ts[11:] == a.exit_time:
                    exit_ts, reason = ts, "time"
                    break
                v = mtm(ts, use_fill=False)
                if v is None:
                    continue
                t.worst_mtm = min(t.worst_mtm, v)
                t.best_mtm = max(t.best_mtm, v)
                if v >= target or v <= stop:
                    nxt = mins[i + 1] if i + 1 < len(mins) else None
                    if nxt is None:  # bar closes at session end -> next session open
                        j = day_pos[d] + 1
                        nxt = f"{days[j]} 09:15" if j < len(days) else ts
                    exit_ts, reason = nxt, "target" if v >= target else "stop"
                    break
            if exit_ts:
                break
        if not exit_ts:
            exit_ts, reason = f"{exit_day} {a.exit_time}", "time"
        exit_px = []
        for (k, sign, ser), ep in zip(legs, entry_px):
            px = fill_at(ser, exit_ts)
            if px is None:
                # no bar yet this day: last close of the previous session (flagged)
                prevd = days[day_pos[exit_ts[:10]] - 1]
                px = close_at(ser, f"{prevd} 15:29")
                reason += "+stale"
            if px is None:
                px = ep
                reason += "+noquote"
            exit_px.append(px)

        gross = 0.0
        slip = 0.0
        costs = 0.0
        for (k, sign, ser), ep, xp in zip(legs, entry_px, exit_px):
            n = abs(sign) * t.qty
            gross += sign * (xp - ep) * t.qty
            slip += 2 * a.slippage_points * n
            costs += order_cost(a, ep + (a.slippage_points if sign > 0 else -a.slippage_points), n, sign < 0, entry)
            costs += order_cost(a, xp + (-a.slippage_points if sign > 0 else a.slippage_points), n, sign > 0,
                                exit_ts[:10])
            t.legs.append((k, sign, ep, xp))
        t.status = "TRADED"
        t.exit_ts, t.exit_reason = exit_ts, reason
        t.gross_pnl, t.slippage, t.costs = gross, slip, costs
        t.net_pnl = gross - slip - costs
    return trades


# --------------------------------------------------------------------------- output
def money(v: float) -> str:
    sign = "-" if v < 0 else ""
    v = abs(round(v))
    s = str(int(v))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts) + "," + tail
    return f"{sign}Rs {s}"


def cagr(capital: float, net: float, years: float) -> float:
    if years <= 0:
        return 0.0
    if capital + net <= 0:
        return -100.0
    return ((capital + net) / capital) ** (1 / years) * 100 - 100


def stats(tr: List[Trade], capital: float) -> dict:
    tt = [t for t in tr if t.status == "TRADED"]
    if not tt:
        return {"n": 0}
    eq = peak = dd = 0.0
    run_l = best_l = 0
    for t in tt:
        eq += t.net_pnl
        peak = max(peak, eq)
        dd = max(dd, peak - eq)
        run_l = run_l + 1 if t.net_pnl < 0 else 0
        best_l = max(best_l, run_l)
    d0 = dt.date.fromisoformat(tt[0].entry_date)
    d1 = dt.date.fromisoformat(tt[-1].exit_ts[:10])
    yrs = max((d1 - d0).days / 365.25, 1 / 52)
    net = sum(t.net_pnl for t in tt)
    by_year: Dict[str, float] = {}
    for t in tt:
        by_year[t.entry_date[:4]] = by_year.get(t.entry_date[:4], 0.0) + t.net_pnl
    reasons: Dict[str, int] = {}
    for t in tt:
        r = t.exit_reason.split("+")[0]
        reasons[r] = reasons.get(r, 0) + 1
    return dict(n=len(tt), net=net, gross=sum(t.gross_pnl for t in tt), slip=sum(t.slippage for t in tt),
                costs=sum(t.costs for t in tt), dd=dd, wins=sum(1 for t in tt if t.net_pnl > 0),
                cagr=cagr(capital, net, yrs), years=yrs, by_year=by_year, reasons=reasons,
                worst=min(t.net_pnl for t in tt), best=max(t.net_pnl for t in tt), losing_run=best_l,
                worst_mtm=min(t.worst_mtm for t in tt), start=tt[0].entry_date, end=tt[-1].exit_ts[:10],
                avg_lots=sum(t.lots for t in tt) / len(tt), shifted=sum(1 for t in tt if t.shifts > 0),
                avg_credit=sum(t.credit_pct_margin for t in tt) / len(tt))


def write(a: argparse.Namespace, trades: List[Trade]) -> None:
    a.results_dir.mkdir(parents=True, exist_ok=True)
    tag = (f"blaze_fly_{a.start_date[:4]}_{a.end_date[:4]}_wd{a.entry_weekday}_{a.entry_time.replace(':', '')}"
           f"_m{a.margin_pct:g}_slip{a.slippage_points:g}") + (f"_{a.tag}" if a.tag else "")
    with (a.results_dir / f"{tag}_trades.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["entry_date", "expiry", "status", "skip_reason", "spot", "atm", "k_up", "k_mid", "k_low",
                    "shifts", "lot", "lots", "qty", "margin", "net_credit_pts", "credit_pct_margin",
                    "entry_px_up_mid_low", "exit_px_up_mid_low", "exit_ts", "exit_reason", "worst_mtm",
                    "best_mtm", "gross_pnl", "slippage", "costs", "net_pnl"])
        for t in trades:
            w.writerow([t.entry_date, t.expiry, t.status, t.skip_reason, f"{t.spot:.2f}", t.atm, t.k_up, t.k_mid,
                        t.k_low, t.shifts, t.lot, t.lots, t.qty, f"{t.margin:.0f}", f"{t.net_credit_pts:.2f}",
                        f"{t.credit_pct_margin:.3f}", "/".join(f"{l[2]:.2f}" for l in t.legs),
                        "/".join(f"{l[3]:.2f}" for l in t.legs), t.exit_ts, t.exit_reason, f"{t.worst_mtm:.0f}",
                        f"{t.best_mtm:.0f}", f"{t.gross_pnl:.2f}", f"{t.slippage:.2f}", f"{t.costs:.2f}",
                        f"{t.net_pnl:.2f}"])
    s = stats(trades, a.capital)
    skipped: Dict[str, int] = {}
    for t in trades:
        if t.status != "TRADED":
            skipped[t.skip_reason] = skipped.get(t.skip_reason, 0) + 1
    L = [f"# Blaze Butterfly - {tag}", "",
         "Video: https://www.youtube.com/watch?v=B0wkNECz3K8 (Sourabh Sisodiya with Kundan, 2026-09-24).", "",
         "| Parameter | Value |", "|---|---|",
         f"| Period | {a.start_date} to {a.end_date} (traded {s.get('start', '-')} to {s.get('end', '-')}) |",
         f"| Entry | weekday {a.entry_weekday} {a.entry_time}; first expiry >= {a.min_dte} days out |",
         f"| Legs | +1 PE ATM-{a.upper_otm}, -2 PE {a.mid_gap} lower, +1 PE {a.lower_gap} lower |",
         f"| Credit / debit cap | {'off' if a.no_credit_filter else f'{a.max_credit_pct}% / {a.max_debit_pct}% of margin (debit: {a.debit_action})'} |",
         f"| Target / stop | {a.target_pct}% / {a.stop_pct}% of deployed margin; time exit weekday {a.exit_weekday} {a.exit_time}"
         f"{f' or {a.hold_days} trading days' if a.hold_days else ''} |",
         f"| Margin model | {a.margin_pct}% of spot x lot per fly |",
         f"| Capital | {money(a.capital)} ({'fixed ' + str(a.lots) + ' lots' if a.lots else 'lots = floor(capital / margin per fly)'}) |",
         f"| Costs | {'none' if a.no_costs else 'statutory (Rs 20/order, exchange, SEBI, STT by era, stamp, GST)'}; slippage {a.slippage_points} pt per fill |",
         ""]
    if s["n"]:
        L += ["| Metric | Value |", "|---|---|",
              f"| Trades | {s['n']} (skipped {sum(skipped.values())}) |",
              f"| Net P/L | {money(s['net'])} |",
              f"| Gross / slippage / costs | {money(s['gross'])} / {money(s['slip'])} / {money(s['costs'])} |",
              f"| CAGR on {money(a.capital)} | {s['cagr']:.2f}% over {s['years']:.2f} years |",
              f"| Max drawdown (closed trades) | {money(s['dd'])} |",
              f"| Worst intra-trade MTM | {money(s['worst_mtm'])} |",
              f"| Win rate | {s['wins']}/{s['n']} ({s['wins'] / s['n'] * 100:.1f}%) |",
              f"| Best / worst trade | {money(s['best'])} / {money(s['worst'])} |",
              f"| Longest losing run | {s['losing_run']} |",
              f"| Exit reasons | {', '.join(f'{k} {v}' for k, v in sorted(s['reasons'].items()))} |",
              f"| Avg lots / avg credit % margin | {s['avg_lots']:.1f} / {s['avg_credit']:.2f}% |",
              f"| Trades with credit-filter shift | {s['shifted']} |",
              "", "| Year | Net P/L |", "|---|---:|"]
        L += [f"| {y} | {money(v)} |" for y, v in sorted(s["by_year"].items())]
    L += ["", "Skipped weeks:", ""] + [f"- {k}: {v}" for k, v in sorted(skipped.items())]
    (a.results_dir / f"{tag}_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[11:30]))
    print("wrote", a.results_dir / f"{tag}_summary.md")


def main() -> None:
    a = parse_args()
    write(a, run(a))


if __name__ == "__main__":
    main()
