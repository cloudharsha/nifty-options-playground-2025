#!/usr/bin/env python3
"""
NIFTY "office days" adjusted short strangle — 0.15 delta, 2020-2026.

The trader cannot watch the market on Wednesday or Friday, so the week is split
into two blocks and every position is flat before leaving for the office.

  BLOCK A   enter Monday 09:20 -> hold Monday + Tuesday -> exit Wednesday 09:20
  BLOCK B   enter Thursday 09:20 -> hold Thursday        -> exit Friday 09:20

  (Holidays: a block's hold days are whichever of Mon/Tue, or Thu, are trading
  days; its exit is 09:20 on the next trading day after the last hold day.)

  ENTRY     Sell the CE and the PE whose delta is closest to 0.15.
            Delta is Black-76 on a forward taken from ATM put-call parity
            (F = K + C - P), with implied vol backed out of each option's price.

  ADJUST    Every minute while holding: if the cheaper side's premium is
            <= 50% of the richer side's, buy back the cheaper leg and sell a
            strike on the same side, closer to ATM, priced nearest to 80% of the
            richer side. The new strike may go as far as the other leg's strike
            (a straddle) but never past it. The trigger is read on minute T's
            close and filled on minute T+1's close.

  EOD       At 15:20 on every hold day, re-centre both legs to 0.15 delta.
            A leg whose 0.15-delta strike is unchanged is kept (no orders).

  EXIT      Close everything at 09:20 on Wednesday / Friday. No monitoring
            between 09:15 and the exit.

  EXPIRY    Each block trades the nearest expiry that is still alive on the
            block's exit day. If that contract has no bar at entry the block is
            skipped — the 2020-2024 dataset only starts a weekly contract the day
            after the previous expiry, so Thursday blocks in the Thursday-expiry
            era (next week's contract) cannot be tested before 2025.

Costs per fill: Rs 20 brokerage, STT on sells by era, exchange, SEBI, stamp, GST
(same model as the Sleeve A runner) plus --slippage-points against every fill.
Fixed quantity (default 300) regardless of lot size.

--mode intraday drops the overnight hold entirely: every trading day, sell the
0.15-delta strangle at 09:20 on the nearest weekly expiry (expiry day included),
adjust with the same rule, and close everything at 15:20. No EOD re-centre.

Output: backtesting/results/office-days-strangle/
"""
from __future__ import annotations

import argparse
import bisect
import csv
import datetime
import logging
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

IST_SUFFIX = "+05:30"
BASE_FILENAME = "office_days_strangle_2020_2026"
MINUTES_PER_YEAR = 365.0 * 24 * 60


# --------------------------------------------------------------------------- #
# data containers
# --------------------------------------------------------------------------- #
@dataclass
class ContractData:
    timestamps: List[str]
    closes: List[float]


@dataclass
class Leg:
    side: str
    strike: int
    expiry: str
    data: ContractData
    entry_ts: str
    entry_price: float      # fill, slippage applied
    entry_reason: str


@dataclass
class Event:
    block_id: int
    ts: str
    action: str             # SELL / BUY
    side: str
    strike: int
    expiry: str
    quote: float
    fill: float
    reason: str
    delta: float = float("nan")
    leg_pnl_points: float = float("nan")


@dataclass
class Block:
    block_id: int
    kind: str               # "MON-WED" | "THU-FRI" | weekday name in intraday mode
    entry_date: str
    exit_date: str
    hold_days: List[str]
    expiry: str = ""
    traded: bool = False
    skip_reason: str = ""
    remarks: str = ""
    entry_spot: float = 0.0
    entry_ce: int = 0
    entry_pe: int = 0
    entry_credit: float = 0.0
    adjustments: int = 0
    adjust_blocked: int = 0
    eod_rolls: int = 0
    orders: int = 0
    stale_fills: int = 0
    gross_points: float = 0.0
    gross_pnl: float = 0.0
    costs: float = 0.0
    net_pnl: float = 0.0
    overnight_pnl: float = 0.0   # mark-to-market change across overnight gaps
    events: List[Event] = field(default_factory=list)


# --------------------------------------------------------------------------- #
# static reference data
# --------------------------------------------------------------------------- #
STT_ERAS: List[Tuple[datetime.date, float]] = [
    (datetime.date(2023, 3, 31), 0.000500),
    (datetime.date(2024, 9, 30), 0.000625),
    (datetime.date(2026, 3, 31), 0.001000),
    (datetime.date(9999, 12, 31), 0.001500),
]


def stt_sell_rate(trade_date: str) -> float:
    d = datetime.date.fromisoformat(trade_date)
    for cutoff, rate in STT_ERAS:
        if d <= cutoff:
            return rate
    return STT_ERAS[-1][1]


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def parse_args() -> argparse.Namespace:
    repo_root = Path(__file__).resolve().parents[3]
    p = argparse.ArgumentParser(
        description="NIFTY office-days adjusted short strangle (0.15 delta), 2020-2026."
    )
    p.add_argument("--spot-file", type=Path,
                   default=repo_root / "nifty" / "NIFTY50_INDEX_5m_last_7y.csv")
    p.add_argument("--options-dir", type=Path,
                   default=repo_root / "NiftyOptions_2020_2026" / "Options")
    p.add_argument("--results-dir", type=Path,
                   default=repo_root / "backtesting" / "results" / "office-days-strangle")
    p.add_argument("--mode", choices=("office", "intraday"), default="office",
                   help="office: Mon->Wed and Thu->Fri overnight blocks; "
                        "intraday: every day 09:20 -> 15:20")
    p.add_argument("--start-date", default="2020-01-01")
    p.add_argument("--end-date", default="2026-12-31")
    p.add_argument("--entry-time", default="09:20")
    p.add_argument("--eod-time", default="15:20")
    p.add_argument("--exit-time", default="09:20",
                   help="Morning exit on the office day")

    p.add_argument("--target-delta", type=float, default=0.15)
    p.add_argument("--trigger-ratio", type=float, default=0.50,
                   help="Adjust when cheap side <= this x rich side")
    p.add_argument("--adjust-target-ratio", type=float, default=0.80,
                   help="New cheap leg priced nearest this x rich side")
    p.add_argument("--max-stale-minutes", type=int, default=5,
                   help="A quote older than this (same day) is not used to pick a strike")
    p.add_argument("--rate", type=float, default=0.0,
                   help="Discount rate for Black-76 (0 is fine for weeklies)")

    p.add_argument("--qty", type=int, default=300)
    p.add_argument("--capital", type=float, default=10_00_000.0,
                   help="Reference capital for CAGR (non-compounding)")
    p.add_argument("--brokerage-per-order", type=float, default=20.0)
    p.add_argument("--exchange-rate", type=float, default=0.0003503)
    p.add_argument("--sebi-rate", type=float, default=0.000001)
    p.add_argument("--stamp-rate", type=float, default=0.00003)
    p.add_argument("--gst-rate", type=float, default=0.18)
    p.add_argument("--slippage-points", type=float, default=1.0)
    p.add_argument("--label", default="")
    return p.parse_args()


def fmt(v: float) -> str:
    return f"{v:.2f}"


def money(v: float) -> str:
    sign = "-" if v < 0 else ""
    return f"{sign}Rs {abs(v):,.0f}"


def build_ts(day: str, hhmm: str) -> str:
    return f"{day}T{hhmm}:00{IST_SUFFIX}"


def round_to_50(price: float) -> int:
    return int(round(price / 50.0)) * 50


def expiry_suffix(expiry_date: str) -> str:
    return datetime.datetime.strptime(expiry_date, "%Y-%m-%d").strftime("%d_%b_%y").upper()


def minute_grid(day: str, start_hhmm: str, end_hhmm: str) -> List[str]:
    sh, sm = (int(x) for x in start_hhmm.split(":"))
    eh, em = (int(x) for x in end_hhmm.split(":"))
    cur = datetime.datetime(2000, 1, 1, sh, sm)
    end = datetime.datetime(2000, 1, 1, eh, em)
    out: List[str] = []
    while cur <= end:
        out.append(build_ts(day, cur.strftime("%H:%M")))
        cur += datetime.timedelta(minutes=1)
    return out


def add_minutes(ts: str, minutes: int) -> str:
    t = datetime.datetime.fromisoformat(ts) + datetime.timedelta(minutes=minutes)
    return t.isoformat()


def minutes_between(a: str, b: str) -> float:
    return (datetime.datetime.fromisoformat(b) - datetime.datetime.fromisoformat(a)
            ).total_seconds() / 60.0


def output_tag(args: argparse.Namespace) -> str:
    tag = f"d{int(round(args.target_delta * 100)):02d}_q{args.qty}"
    if args.mode == "intraday":
        tag = "intraday_" + tag
    if abs(args.slippage_points - 1.0) > 1e-9:
        tag += f"_slip{args.slippage_points:g}"
    if abs(args.trigger_ratio - 0.5) > 1e-9:
        tag += f"_trig{int(round(args.trigger_ratio * 100))}"
    if abs(args.adjust_target_ratio - 0.8) > 1e-9:
        tag += f"_adj{int(round(args.adjust_target_ratio * 100))}"
    if args.exit_time != "09:20":
        tag += f"_x{args.exit_time.replace(':', '')}"
    if args.label:
        tag += f"_{args.label}"
    return tag


def configure_logger(log_path: Path) -> logging.Logger:
    logger = logging.getLogger(BASE_FILENAME)
    for h in logger.handlers:
        h.close()
    logger.handlers.clear()
    logger.setLevel(logging.INFO)
    h = logging.FileHandler(log_path, mode="w", encoding="utf-8")
    h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(h)
    logger.propagate = False
    return logger


# --------------------------------------------------------------------------- #
# Black-76
# --------------------------------------------------------------------------- #
def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def b76_price(is_call: bool, f: float, k: float, t: float, vol: float, r: float) -> float:
    sd = vol * math.sqrt(t)
    d1 = (math.log(f / k) + 0.5 * sd * sd) / sd
    d2 = d1 - sd
    df = math.exp(-r * t)
    if is_call:
        return df * (f * norm_cdf(d1) - k * norm_cdf(d2))
    return df * (k * norm_cdf(-d2) - f * norm_cdf(-d1))


def implied_vol(is_call: bool, price: float, f: float, k: float, t: float, r: float
                ) -> Optional[float]:
    intrinsic = max(f - k, 0.0) if is_call else max(k - f, 0.0)
    if t <= 0 or price <= intrinsic + 1e-6:
        return None
    lo, hi = 1e-4, 5.0
    if b76_price(is_call, f, k, t, hi, r) < price:
        return None
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if b76_price(is_call, f, k, t, mid, r) > price:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def abs_delta(is_call: bool, f: float, k: float, t: float, vol: float, r: float) -> float:
    sd = vol * math.sqrt(t)
    d1 = (math.log(f / k) + 0.5 * sd * sd) / sd
    df = math.exp(-r * t)
    return df * norm_cdf(d1) if is_call else df * norm_cdf(-d1)


def years_to_expiry(ts: str, expiry: str) -> float:
    return max(minutes_between(ts, build_ts(expiry, "15:30")), 1.0) / MINUTES_PER_YEAR


# --------------------------------------------------------------------------- #
# loading
# --------------------------------------------------------------------------- #
def load_spot(spot_file: Path) -> Tuple[List[str], ContractData]:
    """Trading days and the 5-minute spot close series."""
    days: List[str] = []
    seen = set()
    ts_list: List[str] = []
    px_list: List[float] = []
    with spot_file.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            ts = row["timestamp"]
            day = ts[:10]
            if day not in seen:
                seen.add(day)
                days.append(day)
            ts_list.append(ts)
            px_list.append(float(row["close"]))
    return sorted(days), ContractData(ts_list, px_list)


def load_contract(path: Path, cache: Dict[Path, Optional[ContractData]]) -> Optional[ContractData]:
    if path in cache:
        return cache[path]
    if not path.exists():
        cache[path] = None
        return None
    ts_list: List[str] = []
    cl_list: List[float] = []
    with path.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            ts_list.append(row["timestamp"])
            cl_list.append(float(row["close"]))
    data = ContractData(ts_list, cl_list) if ts_list else None
    cache[path] = data
    return data


def price_at(data: ContractData, ts: str) -> Optional[Tuple[float, str]]:
    """Last close at or before ts -> (price, bar timestamp)."""
    idx = bisect.bisect_right(data.timestamps, ts) - 1
    if idx < 0:
        return None
    return data.closes[idx], data.timestamps[idx]


def fresh_price(data: ContractData, ts: str, max_stale: int) -> Optional[float]:
    """Close at or before ts on the same day, no older than max_stale minutes."""
    got = price_at(data, ts)
    if got is None:
        return None
    px, bar_ts = got
    if bar_ts[:10] != ts[:10] or minutes_between(bar_ts, ts) > max_stale or px <= 0:
        return None
    return px


def spot_at(series: ContractData, ts: str) -> Optional[float]:
    """Spot from the last 5-minute bar that has fully closed by ts."""
    got = price_at(series, add_minutes(ts, -5))
    if got is None or got[1][:10] != ts[:10]:
        return None
    return got[0]


def order_cost(args: argparse.Namespace, fill_price: float, qty: int,
               is_sell: bool, trade_date: str) -> float:
    turnover = max(fill_price, 0.0) * qty
    brokerage = args.brokerage_per_order
    exchange = args.exchange_rate * turnover
    sebi = args.sebi_rate * turnover
    stt = stt_sell_rate(trade_date) * turnover if is_sell else 0.0
    stamp = 0.0 if is_sell else args.stamp_rate * turnover
    gst = args.gst_rate * (brokerage + exchange + sebi)
    return brokerage + exchange + sebi + stt + stamp + gst


# --------------------------------------------------------------------------- #
# schedule
# --------------------------------------------------------------------------- #
def build_blocks(days: List[str]) -> List[Block]:
    """Mon/Tue -> exit next session; Thu -> exit next session."""
    blocks: List[Block] = []
    by_week: Dict[Tuple[int, int], List[str]] = {}
    for d in days:
        iso = datetime.date.fromisoformat(d).isocalendar()
        by_week.setdefault((iso[0], iso[1]), []).append(d)
    pos = {d: i for i, d in enumerate(days)}
    bid = 0
    for wk in sorted(by_week):
        wdays = by_week[wk]
        for kind, weekdays in (("MON-WED", (0, 1)), ("THU-FRI", (3,))):
            hold = [d for d in wdays if datetime.date.fromisoformat(d).weekday() in weekdays]
            if not hold:
                continue
            nxt = pos[hold[-1]] + 1
            if nxt >= len(days):
                continue
            bid += 1
            blocks.append(Block(bid, kind, hold[0], days[nxt], hold))
    return blocks


def build_intraday_blocks(days: List[str]) -> List[Block]:
    """One block per trading day, entered and closed the same session."""
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    return [Block(i, names[datetime.date.fromisoformat(d).weekday()], d, d, [d])
            for i, d in enumerate(days, 1)]


# --------------------------------------------------------------------------- #
# engine
# --------------------------------------------------------------------------- #
class Engine:
    def __init__(self, args: argparse.Namespace, logger: logging.Logger,
                 spot_series: ContractData, expiries: List[str]) -> None:
        self.a = args
        self.log = logger
        self.spot = spot_series
        self.expiries = expiries
        self.cache: Dict[Path, Optional[ContractData]] = {}
        self.strikes: Dict[str, Dict[str, List[int]]] = {}

    # -- data access ------------------------------------------------------ #
    def contract(self, expiry: str, side: str, strike: int) -> Optional[ContractData]:
        path = self.a.options_dir / expiry / f"NIFTY_{strike}_{side}_{expiry_suffix(expiry)}.csv"
        return load_contract(path, self.cache)

    def strike_list(self, expiry: str, side: str) -> List[int]:
        if expiry not in self.strikes:
            idx: Dict[str, List[int]] = {"CE": [], "PE": []}
            folder = self.a.options_dir / expiry
            if folder.is_dir():
                for f in folder.iterdir():
                    parts = f.stem.split("_")
                    if len(parts) >= 3 and parts[0] == "NIFTY" and parts[2] in idx:
                        try:
                            idx[parts[2]].append(int(parts[1]))
                        except ValueError:
                            pass
            idx["CE"].sort()
            idx["PE"].sort()
            self.strikes[expiry] = idx
        return self.strikes[expiry][side]

    def drop_expired(self, today: str) -> None:
        for path in [p for p in self.cache if p.parent.name < today]:
            del self.cache[path]

    def expiry_for(self, exit_date: str) -> Optional[str]:
        i = bisect.bisect_left(self.expiries, exit_date)
        return self.expiries[i] if i < len(self.expiries) else None

    def forward(self, expiry: str, ts: str) -> Optional[Tuple[float, int]]:
        """Parity forward from the cleanest strike near spot."""
        s = spot_at(self.spot, ts)
        if s is None:
            return None
        atm = round_to_50(s)
        for k in (atm, atm - 50, atm + 50, atm - 100, atm + 100):
            cd, pd_ = self.contract(expiry, "CE", k), self.contract(expiry, "PE", k)
            if cd is None or pd_ is None:
                continue
            c = fresh_price(cd, ts, self.a.max_stale_minutes)
            p = fresh_price(pd_, ts, self.a.max_stale_minutes)
            if c is None or p is None:
                continue
            return k + c - p, atm
        return None

    def pick_delta(self, expiry: str, side: str, ts: str, f: float
                   ) -> Optional[Tuple[int, ContractData, float, float]]:
        """OTM strike whose |delta| is closest to target. (strike, data, quote, delta)."""
        a = self.a
        t = years_to_expiry(ts, expiry)
        is_call = side == "CE"
        strikes = self.strike_list(expiry, side)
        if is_call:
            walk = [k for k in strikes if k >= f]
        else:
            walk = [k for k in reversed(strikes) if k <= f]
        best = None
        for k in walk:
            data = self.contract(expiry, side, k)
            if data is None:
                continue
            px = fresh_price(data, ts, a.max_stale_minutes)
            if px is None:
                continue
            vol = implied_vol(is_call, px, f, k, t, a.rate)
            if vol is None:
                continue
            dl = abs_delta(is_call, f, k, t, vol, a.rate)
            if best is None or abs(dl - a.target_delta) < abs(best[3] - a.target_delta):
                best = (k, data, px, dl)
            if dl < a.target_delta * 0.5:
                break
        return best

    # -- order plumbing --------------------------------------------------- #
    def sell(self, blk: Block, side: str, strike: int, expiry: str, data: ContractData,
             quote: float, ts: str, reason: str, delta: float = float("nan")) -> Leg:
        fill = quote - self.a.slippage_points
        blk.costs += order_cost(self.a, fill, self.a.qty, True, ts[:10])
        blk.orders += 1
        blk.events.append(Event(blk.block_id, ts, "SELL", side, strike, expiry, quote, fill,
                                reason, delta))
        return Leg(side, strike, expiry, data, ts, fill, reason)

    def buy(self, blk: Block, leg: Leg, ts: str, reason: str) -> bool:
        got = price_at(leg.data, ts)
        if got is None:
            return False
        quote, bar_ts = got
        if bar_ts != ts:
            blk.stale_fills += 1
        fill = quote + self.a.slippage_points
        blk.costs += order_cost(self.a, fill, self.a.qty, False, ts[:10])
        blk.orders += 1
        pts = leg.entry_price - fill
        blk.gross_points += pts
        blk.events.append(Event(blk.block_id, ts, "BUY", leg.side, leg.strike, leg.expiry,
                                quote, fill, reason, leg_pnl_points=pts))
        return True

    def mark(self, legs: Dict[str, Leg], ts: str) -> Optional[float]:
        total = 0.0
        for leg in legs.values():
            got = price_at(leg.data, ts)
            if got is None:
                return None
            total += got[0]
        return total

    # -- strategy ---------------------------------------------------------- #
    def center(self, blk: Block, legs: Dict[str, Leg], ts: str, reason: str) -> bool:
        """Put both legs at target delta; keep a leg whose strike is unchanged."""
        fw = self.forward(blk.expiry, ts)
        if fw is None:
            return False
        f, _ = fw
        picks = {}
        for side in ("CE", "PE"):
            pk = self.pick_delta(blk.expiry, side, ts, f)
            if pk is None:
                return False
            picks[side] = pk
        for side, (k, data, px, dl) in picks.items():
            old = legs.get(side)
            if old is not None and old.strike == k:
                continue
            if old is not None:
                self.buy(blk, old, ts, reason)
            legs[side] = self.sell(blk, side, k, blk.expiry, data, px, ts, reason, dl)
        return True

    def adjust(self, blk: Block, legs: Dict[str, Leg], ts: str) -> bool:
        """Roll the cheap side in toward 80% of the rich side, fills at ts."""
        a = self.a
        ce_p = fresh_price(legs["CE"].data, ts, a.max_stale_minutes)
        pe_p = fresh_price(legs["PE"].data, ts, a.max_stale_minutes)
        if ce_p is None or pe_p is None:
            return False
        if min(ce_p, pe_p) > a.trigger_ratio * max(ce_p, pe_p):
            return False                    # condition faded by the fill bar
        cheap = "CE" if ce_p < pe_p else "PE"
        rich_px = max(ce_p, pe_p)
        cheap_leg = legs[cheap]
        other = legs["PE" if cheap == "CE" else "CE"]
        target = a.adjust_target_ratio * rich_px
        if cheap == "CE":
            cands = [k for k in self.strike_list(blk.expiry, "CE")
                     if other.strike <= k < cheap_leg.strike]
        else:
            cands = [k for k in self.strike_list(blk.expiry, "PE")
                     if cheap_leg.strike < k <= other.strike]
        best = None
        for k in cands:
            data = self.contract(blk.expiry, cheap, k)
            if data is None:
                continue
            px = fresh_price(data, ts, a.max_stale_minutes)
            if px is None:
                continue
            if best is None or abs(px - target) < abs(best[2] - target):
                best = (k, data, px)
        if best is None:
            blk.adjust_blocked += 1
            return False
        k, data, px = best
        self.buy(blk, cheap_leg, ts, "ADJUST_OUT")
        legs[cheap] = self.sell(blk, cheap, k, blk.expiry, data, px, ts, "ADJUST_IN")
        blk.adjustments += 1
        self.log.info("ADJUST blk=%d ts=%s %s %d->%d px=%s rich=%s target=%s",
                      blk.block_id, ts, cheap, cheap_leg.strike, k, fmt(px),
                      fmt(rich_px), fmt(target))
        return True

    def run_block(self, blk: Block) -> Block:
        a = self.a
        self.drop_expired(blk.entry_date)
        expiry = self.expiry_for(blk.exit_date)
        if expiry is None:
            blk.skip_reason = "no_expiry"
            return blk
        blk.expiry = expiry
        entry_ts = build_ts(blk.entry_date, a.entry_time)
        legs: Dict[str, Leg] = {}
        if self.forward(expiry, entry_ts) is None:
            blk.skip_reason = "contract_not_in_dataset"
            blk.remarks = f"No {expiry} bars near ATM at {entry_ts[:16]}"
            return blk
        if not self.center(blk, legs, entry_ts, "ENTRY"):
            blk.skip_reason = "no_delta_strike"
            blk.remarks = f"Could not price a {a.target_delta:.2f}-delta CE/PE at {entry_ts[:16]}"
            blk.events.clear()
            blk.costs = 0.0
            blk.orders = 0
            return blk
        blk.traded = True
        blk.entry_spot = spot_at(self.spot, entry_ts) or 0.0
        blk.entry_ce = legs["CE"].strike
        blk.entry_pe = legs["PE"].strike
        blk.entry_credit = legs["CE"].entry_price + legs["PE"].entry_price

        prev_mark: Optional[float] = None
        for day in blk.hold_days:
            start = a.entry_time if day == blk.entry_date else "09:15"
            grid = minute_grid(day, start, a.eod_time)
            eod_ts = grid[-1]
            if day != blk.entry_date:
                # overnight gap: yesterday's EOD mark -> this morning's first mark
                after = self.mark(legs, grid[0])
                if after is not None and prev_mark is not None:
                    blk.overnight_pnl += (prev_mark - after) * a.qty
            pending = False
            for ts in grid[1:]:
                if ts >= eod_ts:
                    break
                if pending:
                    pending = False
                    self.adjust(blk, legs, ts)
                ce_p = price_at(legs["CE"].data, ts)
                pe_p = price_at(legs["PE"].data, ts)
                if ce_p is None or pe_p is None:
                    continue
                if min(ce_p[0], pe_p[0]) <= a.trigger_ratio * max(ce_p[0], pe_p[0]):
                    pending = True          # fill on the next minute's close
            if a.mode == "intraday":
                for leg in legs.values():
                    if not self.buy(blk, leg, eod_ts, "EOD_EXIT"):
                        blk.remarks += f" no exit bar {leg.side} {leg.strike};"
                blk.gross_pnl = blk.gross_points * a.qty
                blk.net_pnl = blk.gross_pnl - blk.costs
                return blk
            if self.center(blk, legs, eod_ts, "EOD_RECENTER"):
                blk.eod_rolls += 1
            else:
                blk.remarks += f" EOD re-centre failed {day};"
            prev_mark = self.mark(legs, eod_ts)

        exit_ts = build_ts(blk.exit_date, a.exit_time)
        first_ts = build_ts(blk.exit_date, "09:15")
        after = self.mark(legs, first_ts)
        if after is not None and prev_mark is not None:
            blk.overnight_pnl += (prev_mark - after) * a.qty
        for leg in legs.values():
            if not self.buy(blk, leg, exit_ts, "MORNING_EXIT"):
                blk.remarks += f" no exit bar {leg.side} {leg.strike};"
        blk.gross_pnl = blk.gross_points * a.qty
        blk.net_pnl = blk.gross_pnl - blk.costs
        return blk


# --------------------------------------------------------------------------- #
# reporting
# --------------------------------------------------------------------------- #
def max_drawdown(pnls: List[float]) -> Tuple[float, float]:
    """(max drawdown in rupees, peak equity)."""
    eq = peak = dd = 0.0
    for p in pnls:
        eq += p
        peak = max(peak, eq)
        dd = max(dd, peak - eq)
    return dd, peak


def cagr_of(capital: float, net: float, years: float) -> float:
    if years <= 0 or capital + net <= 0:
        return -100.0
    return ((capital + net) / capital) ** (1.0 / years) * 100.0 - 100.0


def stats(rows: List[Block], capital: float) -> dict:
    traded = [b for b in rows if b.traded]
    pnls = [b.net_pnl for b in traded]
    wins = [p for p in pnls if p > 0]
    losses = [p for p in pnls if p <= 0]
    dd, _ = max_drawdown(pnls)
    net = sum(pnls)
    if traded:
        d0 = datetime.date.fromisoformat(traded[0].entry_date)
        d1 = datetime.date.fromisoformat(traded[-1].exit_date)
        years = max((d1 - d0).days / 365.25, 1e-9)
    else:
        years = 0.0
    return {
        "n": len(traded),
        "skipped": len(rows) - len(traded),
        "net": net,
        "gross": sum(b.gross_pnl for b in traded),
        "costs": sum(b.costs for b in traded),
        "win": len(wins) / len(traded) * 100 if traded else 0.0,
        "avg": net / len(traded) if traded else 0.0,
        "avg_win": sum(wins) / len(wins) if wins else 0.0,
        "avg_loss": sum(losses) / len(losses) if losses else 0.0,
        "best": max(pnls) if pnls else 0.0,
        "worst": min(pnls) if pnls else 0.0,
        "pf": (sum(wins) / -sum(losses)) if losses and sum(losses) < 0 else float("inf"),
        "dd": dd,
        "years": years,
        "cagr": cagr_of(capital, net, years) if years >= 0.9 else float("nan"),
        "adj": sum(b.adjustments for b in traded),
        "overnight": sum(b.overnight_pnl for b in traded),
    }


def stat_row(label: str, s: dict) -> str:
    cagr = "n/a" if math.isnan(s["cagr"]) else f"{s['cagr']:.2f}%"
    pf = "inf" if math.isinf(s["pf"]) else f"{s['pf']:.2f}"
    return (f"| {label} | {s['n']} | {money(s['net'])} | {cagr} | {money(s['dd'])} | "
            f"{s['win']:.1f}% | {pf} | {money(s['avg'])} | {money(s['worst'])} | {s['adj']} |")


STAT_HEAD = ("| Slice | Blocks | Net P/L | CAGR | Max DD | Win % | PF | Avg / block | "
             "Worst block | Adjustments |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")


def write_outputs(args: argparse.Namespace, blocks: List[Block]) -> None:
    tag = output_tag(args)
    out = args.results_dir
    out.mkdir(parents=True, exist_ok=True)
    stem = f"{BASE_FILENAME}_{tag}"

    with (out / f"{stem}_blocks.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["block_id", "kind", "entry_date", "exit_date", "hold_days", "expiry",
                    "traded", "skip_reason", "entry_spot", "entry_ce", "entry_pe",
                    "entry_credit", "adjustments", "adjust_blocked", "eod_rolls", "orders",
                    "stale_fills", "gross_points", "gross_pnl", "costs", "net_pnl",
                    "overnight_pnl", "remarks"])
        for b in blocks:
            w.writerow([b.block_id, b.kind, b.entry_date, b.exit_date, " ".join(b.hold_days),
                        b.expiry, b.traded, b.skip_reason, fmt(b.entry_spot), b.entry_ce,
                        b.entry_pe, fmt(b.entry_credit), b.adjustments, b.adjust_blocked,
                        b.eod_rolls, b.orders, b.stale_fills, fmt(b.gross_points),
                        fmt(b.gross_pnl), fmt(b.costs), fmt(b.net_pnl), fmt(b.overnight_pnl),
                        b.remarks.strip()])

    with (out / f"{stem}_events.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["block_id", "ts", "action", "side", "strike", "expiry", "quote", "fill",
                    "reason", "delta", "leg_pnl_points"])
        for b in blocks:
            for e in b.events:
                w.writerow([e.block_id, e.ts, e.action, e.side, e.strike, e.expiry,
                            fmt(e.quote), fmt(e.fill), e.reason,
                            "" if math.isnan(e.delta) else f"{e.delta:.3f}",
                            "" if math.isnan(e.leg_pnl_points) else fmt(e.leg_pnl_points)])

    if args.mode == "intraday":
        write_intraday_summary(args, blocks, stem)
        return

    traded = [b for b in blocks if b.traded]
    cap = args.capital
    full_from = "2025-01-01"
    lines: List[str] = []
    lines += [
        "# NIFTY Office-Days Adjusted Short Strangle (0.15 delta)",
        "",
        "## Rules",
        "",
        f"- **Mon→Wed block:** sell a {args.target_delta:.2f}-delta strangle Monday "
        f"{args.entry_time}, hold Monday and Tuesday, close Wednesday {args.exit_time}.",
        f"- **Thu→Fri block:** sell Thursday {args.entry_time}, close Friday {args.exit_time}.",
        f"- **Adjustment:** when the cheap side <= {args.trigger_ratio:.0%} of the rich side, "
        f"roll the cheap leg toward ATM to the strike nearest {args.adjust_target_ratio:.0%} "
        "of the rich side, never past the other leg's strike. Read on minute T's close, "
        "filled on T+1's close.",
        f"- **EOD:** at {args.eod_time} each hold day, re-centre both legs to "
        f"{args.target_delta:.2f} delta (unchanged strikes are kept).",
        "- **Delta:** Black-76, IV from each option's price, forward from ATM put-call parity.",
        "- **Expiry:** nearest expiry still alive on the block's exit day.",
        f"- **Size:** {args.qty} qty fixed. **Slippage:** {args.slippage_points:g} pt per fill. "
        "**Costs:** Rs 20/order + STT + exchange + SEBI + stamp + GST.",
        f"- **CAGR** is non-compounding on a Rs {cap:,.0f} reference capital.",
        "",
        "## Headline",
        "",
        STAT_HEAD,
    ]
    full = [b for b in blocks if b.entry_date >= full_from]
    lines.append(stat_row(f"Full schedule, {full_from[:4]}→end (both blocks testable)",
                          stats(full, cap)))
    lines.append(stat_row("Mon→Wed block only, 2020→end",
                          stats([b for b in blocks if b.kind == "MON-WED"], cap)))
    lines.append(stat_row("Thu→Fri block only, where testable",
                          stats([b for b in blocks if b.kind == "THU-FRI"], cap)))
    lines.append(stat_row("Everything traded, 2020→end", stats(blocks, cap)))
    lines += ["", "## By year (both blocks)", "", STAT_HEAD]
    for y in sorted({b.entry_date[:4] for b in traded}):
        yr = [b for b in blocks if b.entry_date[:4] == y]
        lines.append(stat_row(y, stats(yr, cap)))
    lines += ["", "## By year and block", "", STAT_HEAD]
    for y in sorted({b.entry_date[:4] for b in traded}):
        for kind in ("MON-WED", "THU-FRI"):
            sl = [b for b in blocks if b.entry_date[:4] == y and b.kind == kind]
            if any(b.traded for b in sl):
                lines.append(stat_row(f"{y} {kind}", stats(sl, cap)))

    s_all = stats(blocks, cap)
    lines += [
        "",
        "## Where the money goes",
        "",
        f"- Gross P/L {money(s_all['gross'])}, costs + slippage-free charges "
        f"{money(s_all['costs'])}, slippage already inside gross "
        f"({money(sum(b.orders for b in traded) * args.slippage_points * args.qty)}).",
        f"- Overnight gap P/L (EOD mark → next 09:15 mark): {money(s_all['overnight'])}.",
        f"- Orders: {sum(b.orders for b in traded)}; adjustments "
        f"{sum(b.adjustments for b in traded)}; adjustments blocked (no strike left before "
        f"crossing) {sum(b.adjust_blocked for b in traded)}.",
        "",
        "## Worst 10 blocks",
        "",
        "| Block | Entry | Exit | Expiry | Net P/L | Adjustments | Overnight P/L |",
        "|---|---|---|---|---:|---:|---:|",
    ]
    for b in sorted(traded, key=lambda x: x.net_pnl)[:10]:
        lines.append(f"| {b.kind} | {b.entry_date} | {b.exit_date} | {b.expiry} | "
                     f"{money(b.net_pnl)} | {b.adjustments} | {money(b.overnight_pnl)} |")
    skips: Dict[str, int] = {}
    for b in blocks:
        if not b.traded:
            key = f"{b.kind} {b.skip_reason}"
            skips[key] = skips.get(key, 0) + 1
    lines += ["", "## Skipped blocks", ""]
    for k, v in sorted(skips.items()):
        lines.append(f"- `{k}`: {v}")
    lines += [
        "",
        "## Output files",
        "",
        f"- `{stem}_blocks.csv` — one row per block",
        f"- `{stem}_events.csv` — every fill",
        "",
    ]
    (out / f"{stem}_summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[lines.index("## Headline"):lines.index("## Where the money goes")]))


def write_intraday_summary(args: argparse.Namespace, blocks: List[Block], stem: str) -> None:
    traded = [b for b in blocks if b.traded]
    cap = args.capital
    office = ("Wed", "Fri")
    home = [b for b in blocks if b.kind not in office]
    head = (STAT_HEAD.replace("Blocks", "Days").replace("Avg / block", "Avg / day")
            .replace("Worst block", "Worst day"))
    lines: List[str] = [
        "# NIFTY Intraday Adjusted Short Strangle (0.15 delta)",
        "",
        "## Rules",
        "",
        f"- Every trading day: sell the {args.target_delta:.2f}-delta CE and PE at "
        f"{args.entry_time}, close everything at {args.eod_time}. Nothing held overnight.",
        "- Expiry: nearest weekly expiry on or after the trade date (expiry day trades "
        "the expiring contract).",
        f"- Adjustment: when the cheap side <= {args.trigger_ratio:.0%} of the rich side, "
        f"roll the cheap leg toward ATM to the strike nearest {args.adjust_target_ratio:.0%} "
        "of the rich side, never past the other leg's strike. Read on minute T's close, "
        "filled on T+1's close.",
        "- Delta: Black-76, IV from each option's price, forward from ATM put-call parity.",
        f"- Size: {args.qty} qty fixed. Slippage: {args.slippage_points:g} pt per fill. "
        "Costs: Rs 20/order + STT + exchange + SEBI + stamp + GST.",
        f"- CAGR is non-compounding on a Rs {cap:,.0f} reference capital.",
        "",
        "## Headline",
        "",
        head,
        stat_row("All days (Mon-Fri)", stats(blocks, cap)),
        stat_row("Without Wed & Fri (Mon, Tue, Thu)", stats(home, cap)),
        stat_row("Wed & Fri only", stats([b for b in blocks if b.kind in office], cap)),
        "",
        "## By weekday",
        "",
        head,
    ]
    for wd in ("Mon", "Tue", "Wed", "Thu", "Fri"):
        lines.append(stat_row(wd, stats([b for b in blocks if b.kind == wd], cap)))
    lines += ["", "## Expiry day vs other days", "", head,
              stat_row("Expiry day (0 DTE)",
                       stats([b for b in blocks if b.expiry == b.entry_date], cap)),
              stat_row("Non-expiry days",
                       stats([b for b in blocks if b.expiry != b.entry_date], cap))]
    for label, rows in (("All days", blocks), ("Without Wed & Fri", home)):
        lines += ["", f"## By year — {label}", "", head]
        for y in sorted({b.entry_date[:4] for b in traded}):
            lines.append(stat_row(y, stats([b for b in rows if b.entry_date[:4] == y], cap)))
    orders = sum(b.orders for b in traded)
    s_all = stats(blocks, cap)
    lines += [
        "",
        "## Where the money goes (all days)",
        "",
        f"- Gross P/L after slippage {money(s_all['gross'])}; charges {money(s_all['costs'])}.",
        f"- Slippage inside gross: {orders} orders x {args.slippage_points:g} pt x "
        f"{args.qty} = {money(orders * args.slippage_points * args.qty)}.",
        f"- Adjustments {s_all['adj']} ({s_all['adj'] / max(len(traded), 1):.2f} per day); "
        f"blocked (already at a straddle) {sum(b.adjust_blocked for b in traded)}.",
        "",
        "## Worst 10 days",
        "",
        "| Day | Date | Expiry | Net P/L | Adjustments |",
        "|---|---|---|---:|---:|",
    ]
    for b in sorted(traded, key=lambda x: x.net_pnl)[:10]:
        lines.append(f"| {b.kind} | {b.entry_date} | {b.expiry} | {money(b.net_pnl)} | "
                     f"{b.adjustments} |")
    skips: Dict[str, int] = {}
    for b in blocks:
        if not b.traded:
            skips[b.skip_reason] = skips.get(b.skip_reason, 0) + 1
    lines += ["", "## Skipped days", ""]
    lines += [f"- `{k}`: {v}" for k, v in sorted(skips.items())] or ["- none"]
    lines += ["", "## Output files", "",
              f"- `{stem}_blocks.csv` — one row per day",
              f"- `{stem}_events.csv` — every fill", ""]
    (args.results_dir / f"{stem}_summary.md").write_text("\n".join(lines), encoding="utf-8")
    end = lines.index("## Where the money goes (all days)")
    print("\n".join(lines[lines.index("## Headline"):end]))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args()
    args.results_dir.mkdir(parents=True, exist_ok=True)
    logger = configure_logger(args.results_dir / f"{BASE_FILENAME}_{output_tag(args)}.log")
    days, spot_series = load_spot(args.spot_file)
    days = [d for d in days if args.start_date <= d <= args.end_date]
    expiries = sorted(p.name for p in args.options_dir.iterdir() if p.is_dir())
    engine = Engine(args, logger, spot_series, expiries)
    blocks = build_intraday_blocks(days) if args.mode == "intraday" else build_blocks(days)
    for i, blk in enumerate(blocks, 1):
        engine.run_block(blk)
        logger.info("BLOCK %d %s %s->%s exp=%s traded=%s net=%s %s", blk.block_id, blk.kind,
                    blk.entry_date, blk.exit_date, blk.expiry, blk.traded, fmt(blk.net_pnl),
                    blk.skip_reason)
        if i % 50 == 0:
            print(f"  {i}/{len(blocks)} blocks ({blk.entry_date})", flush=True)
    write_outputs(args, blocks)


if __name__ == "__main__":
    main()
