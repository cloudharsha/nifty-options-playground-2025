#!/usr/bin/env python3
"""Standalone NIFTY synthetic futures/options backtests; Python 3.10 stdlib only."""
from __future__ import annotations

import argparse
import bisect
import csv
import datetime
import json
import logging
import math
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

IST_SUFFIX = "+05:30"
BASE_FILENAME = "futures_options_hybrid"
STT_ERAS = [
    (datetime.date(2023, 3, 31), 0.000500),
    (datetime.date(2024, 9, 30), 0.000625),
    (datetime.date(2026, 3, 31), 0.001000),
    (datetime.date(9999, 12, 31), 0.001500),
]
VARIANTS = {
    "overnight": ("fut", "fut_put", "fut_trend", "fut_put_trend", "spot_points"),
    "covered_call": ("fut", "covered_call", "collar", "covered_call_trend"),
    "supertrend": ("fut", "fut_hedged"),
}
FIELDS = ["variant", "status", "entry_ts", "exit_ts", "direction", "expiries",
          "strikes", "qty", "spot_entry", "spot_exit", "sma20", "legs", "segments",
          "stale_entry", "stale_exit", "rolls", "flat_rolls", "gross_before_slippage", "slippage_rupees",
          "gross_rupees", "costs", "net_rupees", "net_points", "reason"]


def build_ts(day: str, hhmm: str) -> str:
    return f"{day}T{hhmm}:00{IST_SUFFIX}"


def expiry_suffix(expiry: str) -> str:
    return datetime.date.fromisoformat(expiry).strftime("%d_%b_%y").upper()


def round_to_50(price: float) -> int:
    return math.floor(price / 50.0 + 0.5) * 50


def stt_sell_rate(trade_date: str) -> float:
    day = datetime.date.fromisoformat(trade_date)
    return next(rate for cutoff, rate in STT_ERAS if day <= cutoff)


def order_cost(fill_price: float, qty: int, is_sell: bool, trade_date: str) -> float:
    turnover = max(fill_price, 0.0) * qty
    brokerage = 20.0
    exchange = 0.0003503 * turnover
    sebi = 0.000001 * turnover
    stt = stt_sell_rate(trade_date) * turnover if is_sell else 0.0
    stamp = 0.0 if is_sell else 0.00003 * turnover
    gst = 0.18 * (brokerage + exchange + sebi)
    return brokerage + exchange + sebi + stt + stamp + gst


def fill_price(quote: float, is_buy: bool, slippage: float) -> float:
    return quote + slippage if is_buy else max(0.05, quote - slippage)


def money(value: float) -> str:
    return f"{'-' if value < 0 else ''}Rs {abs(value):,.0f}"


def max_drawdown(pnls: list[float]) -> tuple[float, float]:
    equity = peak = dd = 0.0
    for pnl in pnls:
        equity += pnl
        peak = max(peak, equity)
        dd = max(dd, peak - equity)
    return dd, peak


def cagr_of(capital: float, net: float, years: float) -> float:
    if years <= 0 or capital + net <= 0:
        return -100.0
    return ((capital + net) / capital) ** (1.0 / years) * 100.0 - 100.0


@dataclass(frozen=True)
class PriceRow:
    timestamp: str
    open_value: float
    high_value: float
    low_value: float
    close_value: float


@dataclass
class ContractData:
    path: Path
    rows_by_timestamp: dict[str, PriceRow]
    timestamps: list[str] = field(init=False)

    def __post_init__(self) -> None:
        self.timestamps = sorted(self.rows_by_timestamp)


def read_bars(path: Path) -> dict[str, PriceRow]:
    rows = {}
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            ts = row["timestamp"]
            if "09:15" <= ts[11:16] < "15:30":
                rows[ts] = PriceRow(ts, float(row["open"]), float(row["high"]),
                                    float(row["low"]), float(row["close"]))
    return rows


def load_contract(path: Path, cache: dict[Path, ContractData | None]) -> ContractData | None:
    if path not in cache:
        cache[path] = ContractData(path, read_bars(path)) if path.exists() else None
    return cache[path]


def pick_entry(contract: ContractData | None, entry_ts: str) -> tuple[float | None, int, str]:
    """Exact open or latest earlier same-session close, never a later bar."""
    if contract is None:
        return None, 0, "missing_contract_file"
    row = contract.rows_by_timestamp.get(entry_ts)
    stale = 0
    if row is not None:
        quote = row.open_value
    else:
        index = bisect.bisect_left(contract.timestamps, entry_ts) - 1
        if index < 0 or contract.timestamps[index][:10] != entry_ts[:10]:
            return None, 0, "missing_same_day_quote"
        quote = contract.rows_by_timestamp[contract.timestamps[index]].close_value
        stale = 1
    if quote <= 0 or not math.isfinite(quote):
        return None, stale, "zero_price"
    return quote, stale, ""


def load_expiry_folders(options_dir: Path) -> list[str]:
    expiries = []
    for path in options_dir.iterdir():
        if path.is_dir():
            try:
                datetime.date.fromisoformat(path.name)
            except ValueError:
                continue
            expiries.append(path.name)
    return sorted(expiries)


class Market:
    def __init__(self, args: argparse.Namespace):
        self.args = args
        self.spot = ContractData(args.spot_file, read_bars(args.spot_file))
        self.days = sorted({ts[:10] for ts in self.spot.timestamps
                            if datetime.date.fromisoformat(ts[:10]).weekday() < 5})
        self.day_set = set(self.days)
        self.daily = {}
        for ts in self.spot.timestamps:
            day = ts[:10]
            if day not in self.day_set:
                continue
            bar = self.spot.rows_by_timestamp[ts]
            if day not in self.daily:
                self.daily[day] = [bar.open_value, bar.high_value, bar.low_value, bar.close_value]
            else:
                values = self.daily[day]
                values[1] = max(values[1], bar.high_value)
                values[2] = min(values[2], bar.low_value)
                values[3] = bar.close_value
        self.sma20 = {day: sum(self.daily[d][3] for d in self.days[i - 20:i]) / 20
                      for i, day in enumerate(self.days) if i >= 20}
        self.expiries = load_expiry_folders(args.options_dir)
        self.cache: dict[Path, ContractData | None] = {}

    def drop_before(self, day: str) -> None:
        for path in list(self.cache):
            if path.parent.name < day:
                del self.cache[path]

    def contract(self, expiry: str, strike: int, kind: str) -> ContractData | None:
        path = (self.args.options_dir / expiry
                / f"NIFTY_{strike}_{kind}_{expiry_suffix(expiry)}.csv")
        return load_contract(path, self.cache)

    def spot_quote(self, ts: str) -> float | None:
        bar = self.spot.rows_by_timestamp.get(ts)
        if bar is not None:
            return bar.open_value if bar.open_value > 0 and math.isfinite(bar.open_value) else None
        # A five-minute close is observable only at its stamp + five minutes.
        cutoff = (datetime.datetime.fromisoformat(ts) - datetime.timedelta(minutes=5)).isoformat()
        index = bisect.bisect_right(self.spot.timestamps, cutoff) - 1
        if index >= 0 and self.spot.timestamps[index][:10] == ts[:10]:
            value = self.spot.rows_by_timestamp[self.spot.timestamps[index]].close_value
            return value if value > 0 and math.isfinite(value) else None
        # The 09:15 open is already public at 09:16; its close is not.
        opening = self.spot.rows_by_timestamp.get(build_ts(ts[:10], "09:15"))
        if opening is not None and ts >= opening.timestamp and opening.open_value > 0:
            return opening.open_value if math.isfinite(opening.open_value) else None
        return None

    def live_expiry(self, ts: str) -> str | None:
        index = (bisect.bisect_left(self.expiries, ts[:10]) if ts[11:16] < "15:15"
                 else bisect.bisect_right(self.expiries, ts[:10]))
        return self.expiries[index] if index < len(self.expiries) else None


def leg_specs(atm: int, direction: int, variant: str, args: argparse.Namespace) -> list[dict]:
    legs = [dict(name="synthetic_ce", kind="CE", strike=atm, sign=direction),
            dict(name="synthetic_pe", kind="PE", strike=atm, sign=-direction)]
    if variant in ("covered_call", "covered_call_trend", "collar"):
        legs.append(dict(name="short_call", kind="CE", strike=atm + args.call_offset, sign=-1))
    if variant in ("fut_put", "fut_put_trend", "collar") or (variant == "fut_hedged" and direction == 1):
        legs.append(dict(name="hedge_put", kind="PE", strike=atm - args.hedge_offset, sign=1))
    if variant == "fut_hedged" and direction == -1:
        legs.append(dict(name="hedge_call", kind="CE", strike=atm + args.hedge_offset, sign=1))
    return legs


def new_trade(variant: str, entry_ts: str, exit_ts: str, direction: int, qty: int,
              reason: str = "") -> dict:
    row = dict.fromkeys(FIELDS, "")
    row.update(variant=variant, status="SKIPPED", entry_ts=entry_ts, exit_ts=exit_ts,
               direction="long" if direction == 1 else "short", qty=qty, legs=[], segments=[],
               stale_entry=0, stale_exit=0, rolls=0, flat_rolls=0, gross_before_slippage=0.0,
               slippage_rupees=0.0, gross_rupees=0.0, costs=0.0,
               net_rupees=0.0, net_points=0.0, reason=reason)
    return row


def price_segment(market: Market, variant: str, direction: int, expiry: str,
                  entry_ts: str, exit_ts: str, reason: str) -> tuple[dict, str]:
    """Require every quote for the whole segment before accepting any fills."""
    args = market.args
    spot = market.spot_quote(entry_ts)
    segment = dict(expiry=expiry, entry_ts=entry_ts, exit_ts=exit_ts, reason=reason,
                   spot_entry=spot, legs=[], gross_before_slippage=0.0, gross_rupees=0.0,
                   costs=0.0, net_rupees=0.0)
    if spot is None:
        return segment, "missing_spot_entry"
    if exit_ts > build_ts(expiry, "15:15"):
        return segment, "exit_past_expiry"
    qty = args.lot_size * args.lots
    for spec in leg_specs(round_to_50(spot), direction, variant, args):
        contract = market.contract(expiry, spec["strike"], spec["kind"])
        leg = dict(spec, qty=qty)
        segment["legs"].append(leg)
        for side, ts, buy in [("entry", entry_ts, spec["sign"] == 1),
                              ("exit", exit_ts, spec["sign"] == -1)]:
            quote, stale, error = pick_entry(contract, ts)
            leg.update({f"{side}_quote": quote, f"stale_{side}": stale})
            if error:
                return segment, f"{side}:{spec['name']}:{error}"
            leg[f"{side}_fill"] = fill_price(quote, buy, args.slippage_points)
        leg["gross_before_slippage"] = spec["sign"] * qty * (leg["exit_quote"] - leg["entry_quote"])
        leg["gross_rupees"] = spec["sign"] * qty * (leg["exit_fill"] - leg["entry_fill"])
        leg["costs"] = (order_cost(leg["entry_fill"], qty, spec["sign"] == -1, entry_ts[:10])
                        + order_cost(leg["exit_fill"], qty, spec["sign"] == 1, exit_ts[:10]))
        for key in ("gross_before_slippage", "gross_rupees", "costs"):
            segment[key] += leg[key]
    segment["net_rupees"] = segment["gross_rupees"] - segment["costs"]
    return segment, ""


def execute_holding(market: Market, variant: str, direction: int,
                    plans: list[dict], final_reason: str) -> dict:
    row = new_trade(variant, plans[0]["entry_ts"], plans[-1]["exit_ts"], direction,
                    market.args.lot_size * market.args.lots)
    row["sma20"] = market.sma20.get(row["entry_ts"][:10], "")
    row["expiries"] = ";".join(p["expiry"] for p in plans)
    row["rolls"] = len(plans) - 1
    row["flat_rolls"] = sum(bool(p.get("flat_roll")) for p in plans)
    for index, plan in enumerate(plans):
        market.drop_before(plan["entry_ts"][:10])
        segment, error = price_segment(market, variant, direction,
                                       **{k: v for k, v in plan.items() if k != "flat_roll"})
        row["segments"].append(segment)
        row["legs"].extend(dict(leg, segment=index, expiry=plan["expiry"],
                                 entry_ts=plan["entry_ts"], exit_ts=plan["exit_ts"])
                           for leg in segment["legs"])
        if error:
            row["reason"] = f"segment{index}:{error}"
            break
    row["strikes"] = ";".join(f"{leg['strike']}{leg['kind']}" for leg in row["legs"])
    row["stale_entry"] = sum(leg.get("stale_entry", 0) for leg in row["legs"])
    row["stale_exit"] = sum(leg.get("stale_exit", 0) for leg in row["legs"])
    row["spot_entry"] = row["segments"][0]["spot_entry"]
    if row["reason"]:
        return row
    row.update(status="TRADED", reason=final_reason)
    for key in ("gross_before_slippage", "gross_rupees", "costs", "net_rupees"):
        row[key] = sum(segment[key] for segment in row["segments"])
    row["slippage_rupees"] = row["gross_before_slippage"] - row["gross_rupees"]
    row["net_points"] = row["net_rupees"] / row["qty"]
    return row


def scheduled_trade(market: Market, variant: str, entry: str, exit_ts: str,
                     expiry: str | None, reason: str) -> dict:
    spot = market.spot_quote(entry)
    sma = market.sma20.get(entry[:10])
    error = ("no_live_expiry" if expiry is None else "missing_spot_entry" if spot is None
             else "sma_warmup" if variant.endswith("_trend") and sma is None
             else "trend_filter" if variant.endswith("_trend") and spot <= sma else "")
    if error:
        row = new_trade(variant, entry, exit_ts, 1, market.args.lot_size * market.args.lots, error)
        row.update(expiries=expiry or "", spot_entry=spot if spot is not None else "",
                   sma20=sma if sma is not None else "")
        return row
    return execute_holding(market, variant, 1,
                           [dict(expiry=expiry, entry_ts=entry, exit_ts=exit_ts, reason=reason)], reason)


def run_overnight(market: Market) -> list[dict]:
    args, rows = market.args, []
    for day, next_day in zip(market.days, market.days[1:]):
        if not args.start_date <= day < next_day <= args.end_date:
            continue
        market.drop_before(day)
        entry, exit_ts = build_ts(day, args.on_entry), build_ts(next_day, args.on_exit)
        index = bisect.bisect_right(market.expiries, day)
        expiry = market.expiries[index] if index < len(market.expiries) else None
        for variant in VARIANTS["overnight"][:-1]:
            rows.append(scheduled_trade(market, variant, entry, exit_ts, expiry, "overnight_exit"))
        control = new_trade("spot_points", entry, exit_ts, 1, args.lot_size * args.lots)
        spot0, spot1 = market.spot_quote(entry), market.spot_quote(exit_ts)
        if spot0 is None or spot1 is None:
            control["reason"] = "missing_spot_control"
        else:
            control.update(status="TRADED", spot_entry=spot0, spot_exit=spot1,
                           gross_before_slippage=(spot1 - spot0) * control["qty"],
                           gross_rupees=(spot1 - spot0) * control["qty"],
                           net_rupees=(spot1 - spot0) * control["qty"], net_points=spot1 - spot0,
                           reason="spot_control")
        rows.append(control)
    return rows


def run_covered_call(market: Market) -> list[dict]:
    args, rows = market.args, []
    # Folders beyond the observed calendar are never treated as weekly cycles.
    expiries = [e for e in market.expiries if e in market.day_set]
    for index, expiry in enumerate(expiries):
        if not args.start_date <= expiry <= args.end_date:
            continue
        previous = expiries[index - 1] if index else None
        day_index = bisect.bisect_right(market.days, previous) if previous else -1
        day = market.days[day_index] if 0 <= day_index < len(market.days) else None
        if day is not None and day < args.start_date:
            continue  # Do not enter a partial cycle at the date-range boundary.
        for variant in VARIANTS["covered_call"]:
            if day is None or day > expiry:
                row = new_trade(variant, "", build_ts(expiry, "15:15"), 1,
                                args.lot_size * args.lots, "no_previous_expiry")
                row["expiries"] = expiry
                rows.append(row)
            else:
                market.drop_before(day)
                rows.append(scheduled_trade(market, variant, build_ts(day, args.cc_entry),
                                            build_ts(expiry, "15:15"), expiry, "expiry_exit"))
    return rows


@dataclass(frozen=True)
class SupertrendPoint:
    timestamp: str
    known_ts: str
    atr: float
    upper: float
    lower: float
    direction: int


def supertrend(bars: list[PriceRow], period: int, multiplier: float) -> list[SupertrendPoint]:
    """Wilder ATR; seed with N TRs (first TR = high-low); initial band = upper."""
    points = []
    previous_close = None
    atr = upper = lower = None
    tr_seed = []
    direction = -1
    for bar in bars:
        tr = bar.high_value - bar.low_value
        if previous_close is not None:
            tr = max(tr, abs(bar.high_value - previous_close), abs(bar.low_value - previous_close))
        if atr is None:
            tr_seed.append(tr)
            if len(tr_seed) < period:
                previous_close = bar.close_value
                continue
            atr = sum(tr_seed) / period
        else:
            atr = (atr * (period - 1) + tr) / period
        mid = (bar.high_value + bar.low_value) / 2
        basic_upper, basic_lower = mid + multiplier * atr, mid - multiplier * atr
        if upper is None:
            upper, lower = basic_upper, basic_lower
        else:
            upper = basic_upper if basic_upper < upper or previous_close > upper else upper
            lower = basic_lower if basic_lower > lower or previous_close < lower else lower
            if direction == -1:
                direction = 1 if bar.close_value > upper else -1
            else:
                direction = -1 if bar.close_value < lower else 1
        known_ts = (datetime.datetime.fromisoformat(bar.timestamp)
                    + datetime.timedelta(minutes=15)).isoformat()
        points.append(SupertrendPoint(bar.timestamp, known_ts, atr, upper, lower, direction))
        previous_close = bar.close_value
    return points


def action_time(market: Market, known_ts: str) -> str | None:
    if known_ts[:10] in market.day_set and "09:15" <= known_ts[11:16] < "15:30":
        return known_ts
    index = bisect.bisect_right(market.days, known_ts[:10])
    if index >= len(market.days):
        return None
    day = market.days[index]
    if day > market.args.end_date:
        return None
    # The next session's first actually observed synthetic option minute >=09:16.
    # A union is intentional: the other leg may use the permitted stale close.
    minute = datetime.datetime.fromisoformat(build_ts(day, "09:16"))
    while minute.strftime("%H:%M") < "15:30":
        ts = minute.isoformat()
        spot, expiry = market.spot_quote(ts), market.live_expiry(ts)
        if spot is not None and expiry is not None:
            atm = round_to_50(spot)
            for kind in ("CE", "PE"):
                contract = market.contract(expiry, atm, kind)
                if contract is not None and ts in contract.rows_by_timestamp:
                    return ts
        minute += datetime.timedelta(minutes=1)
    # Retain the attempted signal with an explicit quote failure in its trade row.
    return build_ts(day, "09:16")


def holding_plans(market: Market, entry: str, exit_ts: str, reason: str) -> tuple[list[dict], str]:
    expiry = market.live_expiry(entry)
    if expiry is None:
        return [], "no_live_expiry"
    plans = []
    while build_ts(expiry, "15:15") < exit_ts:
        roll_ts = build_ts(expiry, "15:15")
        if expiry not in market.day_set:
            return plans, "expiry_not_in_calendar"
        plans.append(dict(expiry=expiry, entry_ts=entry, exit_ts=roll_ts, reason="roll"))
        entry = roll_ts
        index = bisect.bisect_right(market.expiries, expiry)
        if index >= len(market.expiries):
            return plans, "no_roll_expiry"
        previous_expiry, expiry = expiry, market.expiries[index]
        # 2020-24 data starts the next weekly the day after the previous expiry, so
        # a 15:15 roll often has no quote. Then roll at the next session's 09:16,
        # flat across that night, rather than dropping the whole holding.
        spot = market.spot_quote(roll_ts)
        contract = (market.contract(expiry, round_to_50(spot), "CE")
                    if spot is not None else None)
        if contract is None or pick_entry(contract, roll_ts)[2]:
            day_index = bisect.bisect_right(market.days, previous_expiry)
            if day_index >= len(market.days):
                return plans, "no_roll_session"
            entry = build_ts(market.days[day_index], "09:16")
            plans[-1]["flat_roll"] = True
            if entry >= exit_ts:
                return plans, ""
    plans.append(dict(expiry=expiry, entry_ts=entry, exit_ts=exit_ts, reason=reason))
    return plans, ""


def run_supertrend(market: Market) -> list[dict]:
    args, rows = market.args, []
    bars = read_bars(args.st_spot_file)
    points = supertrend([bars[ts] for ts in sorted(bars)
                         if datetime.date.fromisoformat(ts[:10]).weekday() < 5
                         and ts[:10] <= args.end_date],
                        args.st_period, args.st_mult)
    start = max(args.start_date, "2020-01-02")
    days = [d for d in market.days if start <= d <= args.end_date]
    if not days:
        return rows
    end_ts = build_ts(days[-1], "15:15")
    actions = {}
    previous = None
    for point in points:
        # Seed the position from the first eligible closed bar's warmed direction.
        if point.known_ts[:10] < start:
            continue
        if previous is None or point.direction != previous:
            market.drop_before(point.known_ts[:10])
            ts = action_time(market, point.known_ts)
            if ts is not None and build_ts(start, "09:15") <= ts < end_ts:
                actions[ts] = point.direction  # Last known direction wins collisions.
        previous = point.direction
    ordered = []
    for ts, direction in sorted(actions.items()):
        if not ordered or ordered[-1][1] != direction:
            ordered.append((ts, direction))
    # Price all variants for one holding before advancing the expiry cache.
    for index, (entry, direction) in enumerate(ordered):
        exit_ts = ordered[index + 1][0] if index + 1 < len(ordered) else end_ts
        reason = "flip" if index + 1 < len(ordered) else "end_of_range"
        plans, error = holding_plans(market, entry, exit_ts, reason)
        for variant in VARIANTS["supertrend"]:
            if error:
                row = new_trade(variant, entry, exit_ts, direction, args.lot_size * args.lots, error)
            else:
                row = execute_holding(market, variant, direction, plans, reason)
            rows.append(row)
    return rows


def run_backtest(args: argparse.Namespace, strategy: str, logger: logging.Logger) -> list[dict]:
    market = Market(args)
    runner = {"overnight": run_overnight, "covered_call": run_covered_call,
              "supertrend": run_supertrend}[strategy]
    rows = runner(market)
    for row in rows:
        logger.info("%s %s %s %s -> %s reason=%s net=%.2f", strategy, row["variant"],
                    row["status"], row["entry_ts"], row["exit_ts"], row["reason"], row["net_rupees"])
    return rows


def stats(rows: list[dict], args: argparse.Namespace) -> dict:
    traded = sorted((r for r in rows if r["status"] == "TRADED"), key=lambda r: r["exit_ts"])
    pnls = [r["net_rupees"] for r in traded]
    wins, losses = [p for p in pnls if p > 0], [p for p in pnls if p < 0]
    n, net = len(traded), sum(pnls)
    years = ((datetime.date.fromisoformat(args.end_date) - datetime.date.fromisoformat(args.start_date)).days + 1) / 365.25
    return dict(trades=n, skipped=len(rows) - n, net=net,
                gross=sum(r["gross_rupees"] for r in traded), costs=sum(r["costs"] for r in traded),
                points=sum(r["net_points"] for r in traded), cagr=cagr_of(args.capital, net, years),
                dd=max_drawdown(pnls)[0], win=100 * len(wins) / n if n else 0,
                pf=sum(wins) / -sum(losses) if losses else math.inf if wins else 0,
                avg=net / n if n else 0, worst=min(pnls, default=0), best=max(pnls, default=0))


def write_trades_csv(rows: list[dict], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: json.dumps(v, separators=(",", ":"), allow_nan=False)
                             if isinstance(v, (list, dict)) else f"{v:.6f}"
                             if isinstance(v, float) else v for k, v in row.items()})


def write_summary(rows: list[dict], path: Path, args: argparse.Namespace, strategy: str) -> None:
    lines = [f"# NIFTY futures/options hybrid: {strategy}", "", "## Rules", "",
             f"- Range {args.start_date} through {args.end_date}; weekday sessions from five-minute spot data. Both endpoints of a holding must be in range; covered-call boundary cycles are omitted.",
             f"- Fixed quantity {args.lot_size} shares × {args.lots} lots = {args.lot_size * args.lots} per leg in every year; no position compounding; capital {money(args.capital)}.",
             "- FUTURE is synthetic: long CE and short PE at the same ATM strike/expiry; short reverses both signs. Each option uses its own prices.",
             "- ATM rounds the exact five-minute spot open to nearest 50 (ties up); otherwise use latest fully closed same-day five-minute bar. Before the first close, carry the observed 09:15 open.",
             "- Option fills: exact one-minute open, otherwise latest earlier same-day close, flagged stale; never use later bars or prior-day quotes. Every leg is required at both endpoints.",
             f"- Slippage {args.slippage_points:g} points against every option fill; sell floor 0.05. Gross is after slippage, before fees; pre-slippage gross and slippage also appear in CSV.",
             "- Per order: Rs 20 brokerage; exchange 0.0003503, SEBI 0.000001, buy stamp 0.00003 of turnover; 18% GST on brokerage + exchange + SEBI.",
             "- Sell STT by actual fill date: 0.0005 through 2023-03-31, 0.000625 through 2024-09-30, 0.001 through 2026-03-31, then 0.0015.",
             "- Net = gross minus fees; net points = net rupees / fixed quantity. Capital is a reporting base; margin is not simulated.",
             "- CAGR annualizes (capital + total non-compounded net) / capital over the inclusive requested date range; floor -100% after capital exhaustion.",
             "- Max DD uses realized complete-trade equity ordered by exit, including initial zero; no intratrade MTM. PF and win rate use net after all costs.",
             "- Year attribution is by complete-trade exit year (including all roll segments). CSV legs/segments are JSON, with per-leg quotes, fills, timestamps, signs, fees and stale flags.",
             "- If any required entry/exit/roll quote is unavailable, reject the entire simulated holding as SKIPPED with zero P/L and a reason; any partial quote diagnostics are not executed fills."]
    if strategy == "overnight":
        lines += [f"- Every D with next trading session D+1: enter {args.on_entry}, exit {args.on_exit}. Use first expiry strictly after D; expiry-morning exits are allowed, never past expiry 15:15.",
                  f"- fut; fut_put adds long PE ATM-{args.hedge_offset}; _trend requires entry spot > SMA of the previous 20 daily closes, excluding D.",
                  "- spot_points is a cost-free spot control; rupees are points × the same fixed quantity. It is independent of option-data availability."]
    elif strategy == "covered_call":
        lines += [f"- Each observed weekly expiry: enter first spot session after previous observed expiry at {args.cc_entry}, exit expiry 15:15; management none.",
                  f"- fut; covered_call adds short CE ATM+{args.call_offset}; collar also adds long PE ATM-{args.hedge_offset}; covered_call_trend requires entry spot > previous-20-day-close SMA.",
                  "- A cycle without a known previous expiry is skipped; first-week data is not assumed available on the preceding expiry."]
    else:
        lines += [f"- Supertrend Wilder ATR({args.st_period}), multiplier {args.st_mult:g}, on 15-minute spot; first TR high-low, ATR seed mean of N TRs, standard final bands, initial direction down at seed. Available 2019 history warms the indicator.",
                  "- First eligible closed bar initializes the warmed direction; subsequent flips reverse at bar stamp + 15 minutes, never the bar start. No trades before 2020-01-02.",
                  "- A close at/after 15:30 or outside a session acts at the next session's first observed synthetic option minute >=09:16, never forced to 09:30. Simultaneous queued signals use the latest direction.",
                  "- Choose first expiry >= trade date when minute <15:15; otherwise strictly later. At expiry 15:15 close and reopen same direction in next expiry at fresh ATM. A simultaneous flip takes precedence over a redundant roll.",
                  f"- fut_hedged adds long PE ATM-{args.hedge_offset} when long, long CE ATM+{args.hedge_offset} when short. One flip-to-flip holding (all rolls) is one trade. When the next weekly has no quote at the 15:15 expiry-day roll (2020-24 data), the roll re-opens at the next session 09:16, flat overnight; final holding liquidated last in-range session 15:15."]
    lines += ["", "## Variant comparison", "",
              "| Variant | Trades | Skipped | Net Rs | Gross Rs | Costs Rs | Net points | CAGR | Max DD Rs | Win % | PF | Avg net | Worst | Best |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for variant in VARIANTS[strategy]:
        s = stats([r for r in rows if r["variant"] == variant], args)
        lines.append(f"| {variant} | {s['trades']} | {s['skipped']} | {s['net']:,.2f} | {s['gross']:,.2f} | {s['costs']:,.2f} | {s['points']:.2f} | {s['cagr']:.2f}% | {s['dd']:,.2f} | {s['win']:.2f} | {s['pf']:.2f} | {s['avg']:,.2f} | {s['worst']:,.2f} | {s['best']:,.2f} |")
    lines += ["", "## By year (exit): net Rs", "",
              "| Year | " + " | ".join(VARIANTS[strategy]) + " |",
              "|---|" + "---:|" * len(VARIANTS[strategy])]
    years = range(int(args.start_date[:4]), int(args.end_date[:4]) + 1)
    for year in years:
        values = [sum(r["net_rupees"] for r in rows if r["variant"] == v
                      and r["status"] == "TRADED" and r["exit_ts"][:4] == str(year))
                  for v in VARIANTS[strategy]]
        lines.append(f"| {year} | " + " | ".join(f"{value:,.2f}" for value in values) + " |")
    if strategy == "overnight":
        lines += ["", "## Spot control by year", "", "| Year | Trades | Spot points |", "|---|---:|---:|"]
        for year in years:
            control = [r for r in rows if r["variant"] == "spot_points" and r["status"] == "TRADED"
                       and r["exit_ts"][:4] == str(year)]
            lines.append(f"| {year} | {len(control)} | {sum(r['net_points'] for r in control):.2f} |")
    lines += ["", "## Skip reasons per variant", "", "| Variant | Reason | Count |", "|---|---|---:|"]
    counts = Counter((r["variant"], r["reason"]) for r in rows if r["status"] == "SKIPPED")
    lines += [f"| {variant} | {reason} | {count} |" for (variant, reason), count in sorted(counts.items())]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def configure_logger(path: Path) -> logging.Logger:
    logger = logging.getLogger(BASE_FILENAME)
    close_logger(logger)
    logger.setLevel(logging.INFO)
    handler = logging.FileHandler(path, mode="w", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    logger.propagate = False
    return logger


def close_logger(logger: logging.Logger) -> None:
    for handler in logger.handlers:
        handler.close()
    logger.handlers.clear()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    root = Path(__file__).resolve().parents[3]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strategy", choices=(*VARIANTS, "all"), default="all")
    parser.add_argument("--spot-file", type=Path, default=root / "nifty/NIFTY50_INDEX_5m_last_7y.csv")
    parser.add_argument("--st-spot-file", type=Path, default=root / "nifty/NIFTY50_INDEX_15m_last_7y.csv")
    parser.add_argument("--options-dir", type=Path, default=root / "NiftyOptions_2020_2026/Options")
    parser.add_argument("--results-dir", type=Path, default=root / "backtesting/results/futures-options-hybrid")
    parser.add_argument("--start-date", default="2020-01-01")
    parser.add_argument("--end-date", default="2026-12-31")
    parser.add_argument("--on-entry", default="15:15")
    parser.add_argument("--on-exit", default="09:20")
    parser.add_argument("--cc-entry", default="09:45")
    parser.add_argument("--management", choices=("none",), default="none")
    for name, default in [("lot-size", 65), ("lots", 1), ("hedge-offset", 200),
                          ("call-offset", 200), ("st-period", 10)]:
        parser.add_argument("--" + name, type=int, default=default)
    for name, default in [("slippage-points", 0.5), ("capital", 250000.0), ("st-mult", 3.0)]:
        parser.add_argument("--" + name, type=float, default=default)
    parser.add_argument("--label", default="")
    args = parser.parse_args(argv)
    try:
        start = datetime.date.fromisoformat(args.start_date)
        end = datetime.date.fromisoformat(args.end_date)
        for name in ("on_entry", "on_exit", "cc_entry"):
            value = datetime.datetime.strptime(getattr(args, name), "%H:%M").time()
            if not datetime.time(9, 15) <= value <= datetime.time(15, 15):
                raise ValueError("Entry/exit times must be between 09:15 and 15:15")
            setattr(args, name, value.strftime("%H:%M"))
    except ValueError as exc:
        parser.error(str(exc))
    if start > end:
        parser.error("Require start-date <= end-date")
    if min(args.lot_size, args.lots, args.st_period) <= 0:
        parser.error("Require positive lot-size, lots and st-period")
    if any(value <= 0 or value % 50 for value in (args.hedge_offset, args.call_offset)):
        parser.error("Require positive offsets in multiples of 50")
    if any(not math.isfinite(value) or value <= 0 for value in (args.capital, args.st_mult)):
        parser.error("Require finite positive capital and st-mult")
    if not math.isfinite(args.slippage_points) or args.slippage_points < 0:
        parser.error("Require finite nonnegative slippage")
    if any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in args.label):
        parser.error("Label may contain only letters, digits, underscores and hyphens")
    return args


def main() -> None:
    args = parse_args()
    args.results_dir.mkdir(parents=True, exist_ok=True)
    for strategy in VARIANTS if args.strategy == "all" else (args.strategy,):
        base = f"{BASE_FILENAME}_{strategy}" + (f"_{args.label}" if args.label else "")
        csv_path = args.results_dir / f"{base}_trades.csv"
        summary_path = args.results_dir / f"{base}_summary.md"
        log_path = args.results_dir / f"{base}.log"
        logger = configure_logger(log_path)
        try:
            logger.info("Arguments: %s", args)
            rows = run_backtest(args, strategy, logger)
            write_trades_csv(rows, csv_path)
            write_summary(rows, summary_path, args, strategy)
            for variant in VARIANTS[strategy]:
                s = stats([r for r in rows if r["variant"] == variant], args)
                print(f"{strategy}/{variant}: Net {money(s['net'])} | CAGR {s['cagr']:.2f}% | "
                      f"Max DD {money(s['dd'])} | {csv_path} | {summary_path} | {log_path}")
        finally:
            close_logger(logger)


if __name__ == "__main__":
    main()
