#!/usr/bin/env python3
"""
P R Sundar - "Some OPTIONS Strategies" (YouTube, 2026-11-28)
https://www.youtube.com/watch?v=UUeXEgZIykk

Two long-dated NIFTY monthly structures shown on screen, made mechanical:

  put-ratio  ("JANRATIO", entered 16-Nov-2026 10:33 on the 25-Jan-2027 monthly, ~70 days) [05:28-06:54]
             +1 lot ATM PE, -2 lots each at ATM-1000 / ATM-2000 / ATM-3000 PE.
             e.g. +26000PE @1039.25, -2x 25000PE @513.55, -2x 24000PE @235.8, -2x 23000PE @113.
  synth-call ("synthetic future + double call", 25-Nov-2026 on the Jan-2027 monthly, ~61 days) [17:32-18:11]
             +1 CE and -1 PE at ATM-1000 (synthetic long), -2 lots CE at ATM.
             e.g. +25000CE @1313.95, -25000PE @250, -2x 26000CE @666.
             Bearish mirror [18:11]: -1 CE/+1 PE at ATM+1000 (synthetic short), -2 lots PE at ATM.

The creator has no stop ("businesses have no stop loss" [13:20]) and adjusts discretionarily;
adjustments are withheld for his paid workshop [13:59], so they are NOT modelled.

Defaults (see video-research/UUeXEgZIykk/strategy_spec.md):
  * monthly expiry = last expiry folder of the calendar month;
  * entry --entry-dte calendar days before expiry at --entry-time; if a leg is unpriced that day,
    try the next trading day (up to --max-entry-tries);
  * ATM = 500-multiple nearest the parity forward (100-pt strike with min |CE-PE|, F = K + CE - PE);
  * a leg strike missing from the folder falls back to the nearest strike within --strike-tolerance;
  * hold to expiry and close at the last bar before --exit-time; optional --profit-target-frac of the
    max expiry profit, checked daily at --check-time with prices from bars that have closed;
  * --direction bull (always enter) or trend (prior close vs --sma-days SMA of prior closes;
    put-ratio skips when bearish, synth-call takes the bearish mirror).

Only Jan 2025 - Aug 2026 monthlies have contracts listed ~60-70 days before expiry in our data
(2020-2024 monthlies only start a week before expiry), so the sample is ~18 cycles.

Lot size keyed to expiry date. Costs: statutory model copied from office-days-strangle
(Rs 20/order, exchange, SEBI, STT by era, stamp, GST) plus --slippage-points per fill.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import math
import os
import re
from collections import OrderedDict, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

STT_ERAS: List[Tuple[dt.date, float]] = [
    (dt.date(2023, 3, 31), 0.000500),
    (dt.date(2024, 9, 30), 0.000625),
    (dt.date(2026, 3, 31), 0.001000),
    (dt.date(9999, 12, 31), 0.001500),
]
FNAME = re.compile(r"NIFTY_(\d+)_(CE|PE)_\d\d_[A-Z]{3}_\d\d\.csv$")


def stt_sell_rate(d: str) -> float:
    day = dt.date.fromisoformat(d)
    for cutoff, rate in STT_ERAS:
        if day <= cutoff:
            return rate
    return STT_ERAS[-1][1]


def nifty_lot_size(expiry: dt.date) -> int:
    if expiry <= dt.date(2021, 10, 6):
        return 75
    if expiry <= dt.date(2024, 4, 25):
        return 50
    if expiry <= dt.date(2024, 11, 21):
        return 25
    if expiry <= dt.date(2025, 12, 31):
        return 75
    return 65


def parse_args() -> argparse.Namespace:
    root = Path(__file__).resolve().parents[3]
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--spot-file", type=Path, default=root / "nifty" / "NIFTY50_INDEX_5m_last_7y.csv")
    p.add_argument("--options-dir", type=Path, default=root / "NiftyOptions_2020_2026" / "Options")
    p.add_argument("--results-dir", type=Path,
                   default=root / "backtesting" / "results" / "youtube-strategies" / "prsundar-long-dated-ratios")
    p.add_argument("--structure", choices=("put-ratio", "synth-call"), default="put-ratio")
    p.add_argument("--start-expiry", default="2020-01-01")
    p.add_argument("--end-expiry", default="2026-12-31")
    p.add_argument("--entry-dte", type=int, default=None, help="calendar days before expiry (70 put-ratio, 61 synth-call)")
    p.add_argument("--entry-time", default="10:30")
    p.add_argument("--max-entry-tries", type=int, default=5)
    p.add_argument("--atm-round", type=int, default=500)
    p.add_argument("--step", type=int, default=1000, help="strike spacing between legs (points)")
    p.add_argument("--strike-tolerance", type=int, default=100)
    p.add_argument("--exit-time", default="15:25")
    p.add_argument("--check-time", default="15:20")
    p.add_argument("--profit-target-frac", type=float, default=0.0, help="0 = hold to expiry")
    p.add_argument("--missing-leg", choices=("skip", "bs"), default="skip",
                   help="skip: every leg needs a real price; bs: a leg absent from the data is priced with "
                        "Black-76 at the IV of the nearest real same-type strike (approximation)")
    p.add_argument("--direction", choices=("bull", "trend"), default="bull")
    p.add_argument("--sma-days", type=int, default=50)
    p.add_argument("--lots-long", type=int, default=1)
    p.add_argument("--lots-short", type=int, default=2)
    p.add_argument("--capital", type=float, default=1_200_000.0, help="book capital (~3 overlapping cycles)")
    p.add_argument("--margin-per-position", type=float, default=400_000.0, help="creator's ~Rs 4L estimate")
    p.add_argument("--brokerage-per-order", type=float, default=20.0)
    p.add_argument("--exchange-rate", type=float, default=0.0003503)
    p.add_argument("--sebi-rate", type=float, default=0.000001)
    p.add_argument("--stamp-rate", type=float, default=0.00003)
    p.add_argument("--gst-rate", type=float, default=0.18)
    p.add_argument("--slippage-points", type=float, default=0.5)
    p.add_argument("--tag", default="")
    a = p.parse_args()
    if a.entry_dte is None:
        a.entry_dte = 70 if a.structure == "put-ratio" else 61
    return a


def order_cost(a, price: float, qty: int, is_sell: bool, day: str) -> float:
    turnover = max(price, 0.0) * qty
    exch = a.exchange_rate * turnover
    sebi = a.sebi_rate * turnover
    stt = stt_sell_rate(day) * turnover if is_sell else 0.0
    stamp = 0.0 if is_sell else a.stamp_rate * turnover
    gst = a.gst_rate * (a.brokerage_per_order + exch + sebi)
    return a.brokerage_per_order + exch + sebi + stt + stamp + gst


def compute_cagr(net: float, capital: float, d0: str, d1: str) -> float:
    days = (dt.date.fromisoformat(d1) - dt.date.fromisoformat(d0)).days
    if capital <= 0 or days <= 0:
        return 0.0
    base = 1.0 + net / capital
    if base <= 0:
        return -1.0
    return base ** (365.25 / days) - 1.0


# --------------------------------------------------------------------------- data
class Contract:
    """1-min bars grouped by date: {date: [(hhmm, open, close), ...]} sorted."""

    def __init__(self, path: Path):
        self.by_day: Dict[str, List[Tuple[str, float, float]]] = defaultdict(list)
        with open(path, newline="") as fh:
            r = csv.reader(fh)
            next(r, None)
            for row in r:
                if len(row) < 5:
                    continue
                ts = row[0]
                self.by_day[ts[:10]].append((ts[11:16], float(row[1]), float(row[4])))
        for v in self.by_day.values():
            v.sort()
        self.days = sorted(self.by_day)

    def price_before(self, day: str, hhmm: str) -> Optional[float]:
        """Close of the latest same-day bar stamped strictly before hhmm (closed by hhmm)."""
        best = None
        for t, _o, c in self.by_day.get(day, ()):
            if t < hhmm:
                best = c
            else:
                break
        return best

    def mark(self, day: str, hhmm: str) -> Optional[float]:
        """Same-day price before hhmm, else the last close of an earlier day (stale, causal)."""
        px = self.price_before(day, hhmm)
        if px is not None:
            return px
        for d in reversed(self.days):
            if d < day:
                return self.by_day[d][-1][2]
        return None


class Chain:
    def __init__(self, folder: Path):
        self.folder = folder
        self.files: Dict[Tuple[int, str], Path] = {}
        for fn in os.listdir(folder):
            m = FNAME.match(fn)
            if m:
                self.files[(int(m.group(1)), m.group(2))] = folder / fn
        self._cache: Dict[Tuple[int, str], Optional[Contract]] = {}
        self._fwd: Dict[Tuple[str, str], Optional[float]] = {}

    def forward(self, day: str, hhmm: str) -> Optional[float]:
        key = (day, hhmm)
        if key not in self._fwd:
            self._fwd[key] = forward_on(self, day, hhmm)
        return self._fwd[key]

    def get(self, strike: int, typ: str) -> Optional[Contract]:
        key = (strike, typ)
        if key not in self._cache:
            path = self.files.get(key)
            c = Contract(path) if path else None
            self._cache[key] = c if c and c.days else None
        return self._cache[key]

    def strikes(self) -> List[int]:
        return sorted({k for k, _ in self.files})


def monthly_expiries(options_dir: Path) -> List[dt.date]:
    by_month: "OrderedDict[Tuple[int,int], dt.date]" = OrderedDict()
    for name in sorted(os.listdir(options_dir)):
        try:
            d = dt.date.fromisoformat(name)
        except ValueError:
            continue
        by_month[(d.year, d.month)] = d
    return list(by_month.values())


def load_spot_daily(path: Path) -> "OrderedDict[str, float]":
    closes: "OrderedDict[str, float]" = OrderedDict()
    if not path.exists():
        return closes
    with open(path, newline="") as fh:
        r = csv.DictReader(fh)
        for row in r:
            closes[row["timestamp"][:10]] = float(row["close"])
    return closes


# --------------------------------------------------------------------------- model
@dataclass
class Leg:
    typ: str
    target_strike: int
    strike: int
    sign: int          # +1 long, -1 short
    qty: int
    contract: Contract
    entry_raw: float = 0.0
    entry_fill: float = 0.0
    exit_raw: float = 0.0
    exit_fill: float = 0.0
    exit_stale: bool = False
    proxy: Optional[Contract] = None   # set when the leg is BS-priced off this real contract
    proxy_strike: int = 0


@dataclass
class Cycle:
    expiry: str
    status: str = "SKIPPED"
    skip_reason: str = ""
    entry_date: str = ""
    exit_date: str = ""
    exit_reason: str = ""
    direction: str = ""
    forward: float = 0.0
    atm: int = 0
    lot: int = 0
    legs: List[Leg] = field(default_factory=list)
    net_credit: float = 0.0     # per share (+ = credit) at fills
    max_profit: float = 0.0     # Rs at expiry, after entry fills (before costs)
    gross: float = 0.0
    costs: float = 0.0
    net: float = 0.0
    fallback_strikes: int = 0
    bs_legs: int = 0
    marks: Dict[str, float] = field(default_factory=dict)   # day -> unrealised MTM (Rs, gross)


def forward_on(chain: Chain, day: str, hhmm: str) -> Optional[float]:
    best = None
    for k in chain.strikes():
        if k % 100:
            continue
        ce, pe = chain.get(k, "CE"), chain.get(k, "PE")
        if not ce or not pe:
            continue
        c, p = ce.price_before(day, hhmm), pe.price_before(day, hhmm)
        if c is None or p is None:
            continue
        diff = abs(c - p)
        if best is None or diff < best[0]:
            best = (diff, k + c - p)
    return best[1] if best else None


def leg_specs(a, atm: int, direction: str) -> List[Tuple[str, int, int, int]]:
    """(type, strike, sign, lots)"""
    s, L, S = a.step, a.lots_long, a.lots_short
    if a.structure == "put-ratio":
        return [("PE", atm, +1, L), ("PE", atm - s, -1, S), ("PE", atm - 2 * s, -1, S), ("PE", atm - 3 * s, -1, S)]
    if direction == "bull":
        return [("CE", atm - s, +1, L), ("PE", atm - s, -1, L), ("CE", atm, -1, S)]
    return [("PE", atm + s, +1, L), ("CE", atm + s, -1, L), ("PE", atm, -1, S)]


def resolve_leg(chain: Chain, typ: str, strike: int, day: str, hhmm: str, tol: int):
    cands = sorted({k for k, t in chain.files if t == typ and abs(k - strike) <= tol},
                   key=lambda k: (abs(k - strike), k))
    for k in cands:
        c = chain.get(k, typ)
        if c and c.price_before(day, hhmm) is not None:
            return k, c
    return None


def direction_for(a, spot: "OrderedDict[str, float]", spot_days: List[str], day: str) -> Optional[str]:
    if a.direction == "bull":
        return "bull"
    prior = [d for d in spot_days if d < day]
    if len(prior) < a.sma_days or (dt.date.fromisoformat(day) - dt.date.fromisoformat(prior[-1])).days > 5:
        return None
    window = [spot[d] for d in prior[-a.sma_days:]]
    return "bull" if spot[prior[-1]] > sum(window) / len(window) else "bear"


def _ncdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def black76(F: float, K: float, T: float, vol: float, typ: str) -> float:
    if T <= 0 or vol <= 0:
        return max(F - K, 0.0) if typ == "CE" else max(K - F, 0.0)
    sd = vol * math.sqrt(T)
    d1 = (math.log(F / K) + 0.5 * sd * sd) / sd
    d2 = d1 - sd
    if typ == "CE":
        return F * _ncdf(d1) - K * _ncdf(d2)
    return K * _ncdf(-d2) - F * _ncdf(-d1)


def implied_vol(price: float, F: float, K: float, T: float, typ: str) -> Optional[float]:
    lo, hi = 0.01, 3.0
    if price <= black76(F, K, T, lo, typ) or price >= black76(F, K, T, hi, typ):
        return None
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if black76(F, K, T, mid, typ) < price:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def year_frac(day: str, hhmm: str, expiry: str) -> float:
    t0 = dt.datetime.fromisoformat(f"{day}T{hhmm}")
    t1 = dt.datetime.fromisoformat(f"{expiry}T15:30")
    return max((t1 - t0).total_seconds(), 0.0) / (365.0 * 86400.0)


def leg_price(chain: "Chain", g: "Leg", day: str, hhmm: str, expiry: str, same_day: bool) -> Optional[float]:
    if g.proxy is None:
        return g.contract.price_before(day, hhmm) if same_day else g.contract.mark(day, hhmm)
    F = chain.forward(day, hhmm)
    if F is None:
        return None
    T = year_frac(day, hhmm, expiry)
    if day == expiry and hhmm >= "15:20":
        return black76(F, g.strike, 0.0, 0.0, g.typ)
    pp = g.proxy.price_before(day, hhmm) if same_day else g.proxy.mark(day, hhmm)
    if pp is None:
        return None
    iv = implied_vol(pp, F, g.proxy_strike, T, g.typ)
    if iv is None:
        return None
    return max(black76(F, g.strike, T, iv, g.typ), 0.05)


def payoff_max(legs: List[Leg], atm: int) -> float:
    best = -math.inf
    for s in range(atm - 8000, atm + 8001, 25):
        v = 0.0
        for g in legs:
            intr = max(s - g.strike, 0) if g.typ == "CE" else max(g.strike - s, 0)
            v += g.sign * g.qty * (intr - g.entry_fill)
        best = max(best, v)
    return best


def run_cycle(a, expiry: dt.date, spot, spot_days) -> Cycle:
    cy = Cycle(expiry=expiry.isoformat())
    chain = Chain(a.options_dir / expiry.isoformat())
    cy.lot = nifty_lot_size(expiry)
    exp_s = expiry.isoformat()
    # trading days seen in the chain (any contract), from the strike files near the money
    days_set = set()
    for k in chain.strikes():
        for t in ("CE", "PE"):
            if (k, t) in chain.files and k % 500 == 0:
                c = chain.get(k, t)
                if c:
                    days_set.update(c.days)
    days = sorted(d for d in days_set if d <= exp_s)
    if exp_s not in days_set:
        cy.skip_reason = "no expiry-day bars"
        return cy
    start = (expiry - dt.timedelta(days=a.entry_dte)).isoformat()
    cand = [d for d in days if d >= start][: a.max_entry_tries]
    if not cand or (dt.date.fromisoformat(cand[0]) - dt.date.fromisoformat(start)).days > 7:
        cy.skip_reason = f"contracts not listed {a.entry_dte}d before expiry"
        return cy
    reason = "legs unpriced at entry"
    for day in cand:
        fwd = chain.forward(day, a.entry_time)
        if fwd is None:
            reason = "no forward (parity) at entry"
            continue
        direction = direction_for(a, spot, spot_days, day)
        if direction is None:
            reason = "no spot history for trend filter"
            continue
        if a.structure == "put-ratio" and direction == "bear":
            cy.skip_reason = "trend bearish"
            cy.entry_date = day
            return cy
        atm = int(round(fwd / a.atm_round) * a.atm_round)
        legs: List[Leg] = []
        ok = True
        for typ, strike, sign, lots in leg_specs(a, atm, direction):
            r = resolve_leg(chain, typ, strike, day, a.entry_time, a.strike_tolerance)
            if r:
                k, c = r
                legs.append(Leg(typ, strike, k, sign, lots * cy.lot, c))
                continue
            if a.missing_leg == "bs":
                # IV proxy: nearest real same-type strike (100-multiple) priced at entry
                prox = None
                for k in sorted((k for k, t in chain.files if t == typ and k % 100 == 0),
                                key=lambda k: abs(k - strike)):
                    c = chain.get(k, typ)
                    if c and c.price_before(day, a.entry_time) is not None:
                        prox = (k, c)
                        break
                if prox and abs(prox[0] - strike) <= 2 * a.step:
                    legs.append(Leg(typ, strike, strike, sign, lots * cy.lot, prox[1],
                                    proxy=prox[1], proxy_strike=prox[0]))
                    if leg_price(chain, legs[-1], day, a.entry_time, exp_s, True) is not None:
                        continue
                    legs.pop()
            ok = False
            break
        if not ok:
            continue
        cy.entry_date, cy.forward, cy.atm, cy.direction, cy.legs = day, fwd, atm, direction, legs
        break
    else:
        cy.skip_reason = reason
        return cy

    cy.status = "TRADED"
    slip = a.slippage_points
    for g in cy.legs:
        g.entry_raw = leg_price(chain, g, cy.entry_date, a.entry_time, exp_s, True)
        cy.bs_legs += int(g.proxy is not None)
        g.entry_fill = g.entry_raw + slip if g.sign > 0 else max(g.entry_raw - slip, 0.05)
        cy.costs += order_cost(a, g.entry_fill, g.qty, g.sign < 0, cy.entry_date)
        if g.strike != g.target_strike:
            cy.fallback_strikes += 1
    cy.net_credit = -sum(g.sign * g.entry_fill * g.qty for g in cy.legs) / (cy.lot * a.lots_long)
    cy.max_profit = payoff_max(cy.legs, cy.atm)

    hold_days = [d for d in days if d >= cy.entry_date]
    exit_day, exit_reason = exp_s, "EXPIRY"
    for d in hold_days:
        mtm = 0.0
        for g in cy.legs:
            m = leg_price(chain, g, d, a.exit_time, exp_s, False)
            mtm += g.sign * g.qty * ((m if m is not None else g.entry_raw) - g.entry_fill)
        cy.marks[d] = mtm
        if a.profit_target_frac > 0 and d > cy.entry_date and d < exp_s:
            chk = 0.0
            for g in cy.legs:
                m = leg_price(chain, g, d, a.check_time, exp_s, False)
                m = g.entry_raw if m is None else m
                fill = m - slip if g.sign > 0 else m + slip
                chk += g.sign * g.qty * (fill - g.entry_fill)
            if chk >= a.profit_target_frac * cy.max_profit:
                exit_day, exit_reason = d, f"TARGET_{a.profit_target_frac:g}"
                break
    when = a.check_time if exit_reason != "EXPIRY" else a.exit_time
    for g in cy.legs:
        px = leg_price(chain, g, exit_day, when, exp_s, True)
        if px is None:
            px = leg_price(chain, g, exit_day, when, exp_s, False)
            g.exit_stale = True
        if px is None:
            px = g.entry_raw
            g.exit_stale = True
        g.exit_raw = px
        g.exit_fill = px - slip if g.sign > 0 else px + slip
        g.exit_fill = max(g.exit_fill, 0.0)
        cy.costs += order_cost(a, g.exit_fill, g.qty, g.sign > 0, exit_day)
        cy.gross += g.sign * g.qty * (g.exit_fill - g.entry_fill)
    cy.marks = {d: v for d, v in cy.marks.items() if d < exit_day}
    cy.marks[exit_day] = cy.gross
    cy.exit_date, cy.exit_reason = exit_day, exit_reason
    cy.net = cy.gross - cy.costs
    return cy


# --------------------------------------------------------------------------- output
def base_name(a) -> str:
    parts = [f"prsundar_{a.structure.replace('-', '_')}", f"dte{a.entry_dte}", a.direction]
    if a.missing_leg == "bs":
        parts.append("bsleg")
    if a.profit_target_frac > 0:
        parts.append(f"pt{a.profit_target_frac:g}")
    parts.append(f"slip{a.slippage_points:g}")
    if a.tag:
        parts.append(a.tag)
    return "_".join(parts)


def main() -> None:
    a = parse_args()
    a.results_dir.mkdir(parents=True, exist_ok=True)
    spot = load_spot_daily(a.spot_file)
    spot_days = list(spot)
    cycles: List[Cycle] = []
    for e in monthly_expiries(a.options_dir):
        if not (a.start_expiry <= e.isoformat() <= a.end_expiry):
            continue
        cycles.append(run_cycle(a, e, spot, spot_days))
    traded = [c for c in cycles if c.status == "TRADED"]
    base = base_name(a)

    with open(a.results_dir / f"{base}_trades.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["expiry", "status", "skip_reason", "direction", "entry_date", "exit_date", "exit_reason",
                    "forward", "atm", "lot_size", "legs", "net_credit_pts", "max_profit_rs", "gross_pnl",
                    "costs", "net_pnl", "return_on_margin_pct", "fallback_strikes", "bs_legs"])
        for c in cycles:
            legs = " ".join(f"{'+' if g.sign > 0 else '-'}{g.qty // c.lot}x{g.strike}{g.typ}@{g.entry_fill:.2f}>{g.exit_fill:.2f}"
                            for g in c.legs)
            w.writerow([c.expiry, c.status, c.skip_reason, c.direction, c.entry_date, c.exit_date, c.exit_reason,
                        f"{c.forward:.1f}", c.atm, c.lot, legs, f"{c.net_credit:.2f}", f"{c.max_profit:.0f}",
                        f"{c.gross:.2f}", f"{c.costs:.2f}", f"{c.net:.2f}",
                        f"{100 * c.net / a.margin_per_position:.2f}" if c.status == "TRADED" else "",
                        c.fallback_strikes, c.bs_legs])
    with open(a.results_dir / f"{base}_legs.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["expiry", "type", "target_strike", "strike", "side", "qty", "entry_date", "entry_raw",
                    "entry_fill", "exit_date", "exit_raw", "exit_fill", "exit_stale", "bs_priced", "leg_gross"])
        for c in traded:
            for g in c.legs:
                w.writerow([c.expiry, g.typ, g.target_strike, g.strike, "BUY" if g.sign > 0 else "SELL", g.qty,
                            c.entry_date, g.entry_raw, f"{g.entry_fill:.2f}", c.exit_date, g.exit_raw,
                            f"{g.exit_fill:.2f}", int(g.exit_stale), int(g.proxy is not None), f"{g.sign * g.qty * (g.exit_fill - g.entry_fill):.2f}"])

    # book equity: realised (net) + open gross MTM, entry costs booked at entry
    all_days = sorted({d for c in traded for d in c.marks})
    eq_rows, peak, max_dd, max_open = [], 0.0, 0.0, 0
    for d in all_days:
        val, n_open = 0.0, 0
        for c in traded:
            if d < c.entry_date:
                continue
            if d >= c.exit_date:
                val += c.net
            else:
                n_open += 1
                last = max(x for x in c.marks if x <= d)
                entry_costs = sum(order_cost(a, g.entry_fill, g.qty, g.sign < 0, c.entry_date) for g in c.legs)
                val += c.marks[last] - entry_costs
        max_open = max(max_open, n_open)
        peak = max(peak, val)
        max_dd = max(max_dd, peak - val)
        eq_rows.append((d, round(val, 2), n_open, round(peak - val, 2)))
    with open(a.results_dir / f"{base}_equity.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["date", "equity_pnl", "open_positions", "drawdown"])
        w.writerows(eq_rows)

    net = sum(c.net for c in traded)
    wins = sum(1 for c in traded if c.net > 0)
    by_year: Dict[str, List[float]] = defaultdict(list)
    for c in traded:
        by_year[c.exit_date[:4]].append(c.net)
    worst = min(traded, key=lambda c: c.net) if traded else None
    best = max(traded, key=lambda c: c.net) if traded else None
    cagr = compute_cagr(net, a.capital, traded[0].entry_date, traded[-1].exit_date) if traded else 0.0
    skipped = [c for c in cycles if c.status != "TRADED"]
    skip_counts: Dict[str, int] = defaultdict(int)
    for c in skipped:
        skip_counts[c.skip_reason] += 1

    L = [f"# P R Sundar long-dated ratio - {a.structure} ({base})", "",
         "Video: https://www.youtube.com/watch?v=UUeXEgZIykk", "",
         f"- Structure: `{a.structure}`, direction `{a.direction}`, entry {a.entry_dte} calendar days before the "
         f"monthly expiry at {a.entry_time}, step {a.step} pts, ATM rounded to {a.atm_round} on the parity forward.",
         f"- Exit: {'hold to expiry (' + a.exit_time + ')' if a.profit_target_frac <= 0 else f'{a.profit_target_frac:g} x max expiry profit, checked {a.check_time}; else expiry'}; no stop, no adjustments.",
         f"- Size: {a.lots_long} lot long / {a.lots_short} lots per short leg; lot by expiry (75 in 2025, 65 from 2026).",
         f"- Costs: Rs {a.brokerage_per_order:g}/order + exchange/SEBI/STT-by-era/stamp/GST; slippage {a.slippage_points:g} pt per fill.",
         f"- Capital: book Rs {a.capital:,.0f} (CAGR base); per-cycle return on Rs {a.margin_per_position:,.0f} margin (creator's estimate).",
         "", "## Headline", "",
         "| Metric | Value |", "|---|---:|",
         f"| Monthly expiries scanned | {len(cycles)} |",
         f"| Traded cycles | {len(traded)} |",
         f"| Skipped | {len(skipped)} |",
         f"| Period | {traded[0].entry_date if traded else '-'} -> {traded[-1].exit_date if traded else '-'} |",
         f"| Net P/L | Rs {net:,.0f} |",
         f"| Costs | Rs {sum(c.costs for c in traded):,.0f} |",
         f"| CAGR on Rs {a.capital:,.0f} | {100 * cagr:.2f}% |",
         f"| Max drawdown (daily MTM book) | Rs {max_dd:,.0f} |",
         f"| Max concurrent positions | {max_open} |",
         f"| Win rate | {100 * wins / len(traded) if traded else 0:.1f}% ({wins}/{len(traded)}) |",
         f"| Avg net / cycle | Rs {net / len(traded) if traded else 0:,.0f} ({100 * net / len(traded) / a.margin_per_position if traded else 0:.2f}% of margin) |",
         f"| Best cycle | {best.expiry if best else '-'}: Rs {best.net if best else 0:,.0f} |",
         f"| Worst cycle | {worst.expiry if worst else '-'}: Rs {worst.net if worst else 0:,.0f} |",
         f"| Profit-target exits | {sum(1 for c in traded if c.exit_reason.startswith('TARGET'))} |",
         f"| Legs on a fallback strike | {sum(c.fallback_strikes for c in traded)} |",
         f"| Legs priced by Black-76 (absent from data) | {sum(c.bs_legs for c in traded)} |",
         f"| Exit legs priced from an earlier bar | {sum(g.exit_stale for c in traded for g in c.legs)} |",
         "", "## By exit year", "", "| Year | Cycles | Net P/L | Wins |", "|---|---:|---:|---:|"]
    for y in sorted(by_year):
        v = by_year[y]
        L.append(f"| {y} | {len(v)} | Rs {sum(v):,.0f} | {sum(1 for x in v if x > 0)} |")
    L += ["", "## Cycles", "",
          "| Expiry | Dir | Entry | Fwd | Legs (fill>exit) | Credit pts | Max profit | Exit | Net |",
          "|---|---|---|---:|---|---:|---:|---|---:|"]
    for c in traded:
        legs = " ".join(f"{'+' if g.sign > 0 else '-'}{g.qty // c.lot}x{g.strike}{g.typ[0]} {g.entry_fill:.0f}>{g.exit_fill:.0f}"
                        for g in c.legs)
        L.append(f"| {c.expiry} | {c.direction} | {c.entry_date} | {c.forward:,.0f} | {legs} | {c.net_credit:.0f} | "
                 f"{c.max_profit:,.0f} | {c.exit_date} {c.exit_reason} | {c.net:,.0f} |")
    L += ["", "## Skipped", "", "| Reason | Count |", "|---|---:|"]
    for r, n in sorted(skip_counts.items(), key=lambda x: -x[1]):
        L.append(f"| {r} | {n} |")
    (a.results_dir / f"{base}_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{base}: traded {len(traded)} net Rs {net:,.0f} CAGR {100 * cagr:.2f}% maxDD Rs {max_dd:,.0f} "
          f"win {wins}/{len(traded)}")


if __name__ == "__main__":
    main()
