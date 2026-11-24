#!/usr/bin/env python3
"""Standalone weekly NIFTY 1:3:2 call ladder; Python 3.10 standard library only."""
from __future__ import annotations

import argparse
import bisect
import csv
import datetime
import logging
import math
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

IST_SUFFIX = "+05:30"
BASE_FILENAME = "call_ladder_132_weekly_2020_2026"
STT_ERAS = [
    (datetime.date(2023, 3, 31), 0.000500),
    (datetime.date(2024, 9, 30), 0.000625),
    (datetime.date(2026, 3, 31), 0.001000),
    (datetime.date(9999, 12, 31), 0.001500),
]
LEG_NAMES = ("buy1", "sell", "buy2")
LEG_FIELDS = ("strike", "lots", "qty", "entry_quote", "entry_fill", "stale_entry",
              "exit_quote", "exit_fill", "leg_pnl")
FIELDS = (["expiry", "entry_date", "entry_weekday", "expiry_weekday", "status",
           "skip_reason", "entry_shifted", "entry_ts", "spot", "atm", "lot_size"]
          + [f"{leg}_{field}" for leg in LEG_NAMES for field in LEG_FIELDS]
          + ["net_entry_points", "net_entry_rupees", "exit_ts", "exit_date",
             "exit_reason", "days_held", "mtm_at_trigger", "overshoot",
             "gross_pnl", "costs", "net_pnl", "cumulative_net"])


@dataclass(frozen=True)
class PriceRow:
    timestamp: str
    open_value: float
    high_value: float
    close_value: float


@dataclass
class ContractData:
    path: Path
    rows_by_timestamp: dict[str, PriceRow]


def build_ts(day: str, hhmm: str) -> str:
    return f"{day}T{hhmm}:00{IST_SUFFIX}"


def expiry_suffix(expiry: str) -> str:
    return datetime.date.fromisoformat(expiry).strftime("%d_%b_%y").upper()


def round_to_50(price: float) -> int:
    """Round half upwards, matching the intraday-straddle reference."""
    return math.floor(price / 50.0 + 0.5) * 50


def stt_sell_rate(trade_date: str) -> float:
    d = datetime.date.fromisoformat(trade_date)
    for cutoff, rate in STT_ERAS:
        if d <= cutoff:
            return rate
    return STT_ERAS[-1][1]


def order_cost(fill_price: float, qty: int, is_sell: bool, trade_date: str) -> float:
    turnover = max(fill_price, 0.0) * qty
    brokerage = 20.0
    exchange = 0.0003503 * turnover
    sebi = 0.000001 * turnover
    stt = stt_sell_rate(trade_date) * turnover if is_sell else 0.0
    stamp = 0.0 if is_sell else 0.00003 * turnover
    gst = 0.18 * (brokerage + exchange + sebi)
    return brokerage + exchange + sebi + stt + stamp + gst


def money(value: float) -> str:
    sign = "-" if value < 0 else ""
    return f"{sign}Rs {abs(value):,.0f}"


def max_drawdown(pnls: list[float]) -> tuple[float, float]:
    """(Max drawdown in rupees, peak cumulative profit), including initial zero."""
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


def load_spot_data(spot_file: Path, entry_time: str) -> tuple[list[str], dict[str, float]]:
    days = set()
    spot = {}
    with spot_file.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            ts = row["timestamp"]
            day = ts[:10]
            if datetime.date.fromisoformat(day).weekday() >= 5:
                continue
            days.add(day)
            if ts == build_ts(day, entry_time):
                spot.setdefault(day, float(row["open"]))
    return sorted(days), spot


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


def load_contract(path: Path, cache: dict[Path, ContractData | None]) -> ContractData | None:
    if path in cache:
        return cache[path]
    if not path.exists():
        cache[path] = None
        return None
    rows = {}
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            ts = row["timestamp"]
            rows[ts] = PriceRow(ts, float(row["open"]), float(row["high"]),
                                float(row["close"]))
    result = ContractData(path, rows)
    cache[path] = result
    return result


def pick_entry(contract: ContractData | None, entry_ts: str) -> tuple[float | None, int, str]:
    """Return quote, stale flag and skip reason; stale fills occur at entry_ts."""
    if contract is None:
        return None, 0, "missing_contract_file"
    row = contract.rows_by_timestamp.get(entry_ts)
    stale = 0
    if row is not None:
        quote = row.open_value
    else:
        candidates = [ts for ts in contract.rows_by_timestamp
                      if build_ts(entry_ts[:10], "09:15") <= ts < entry_ts]
        if not candidates:
            return None, 0, "missing_entry_candle"
        quote = contract.rows_by_timestamp[max(candidates)].close_value
        stale = 1
    if quote <= 0 or not math.isfinite(quote):
        return None, stale, "zero_price"
    return quote, stale, ""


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


def mtm(prices: list[float], entries: list[float], signs: list[int],
        quantities: list[int]) -> float:
    return sum(sign * qty * (price - entry)
               for price, entry, sign, qty in zip(prices, entries, signs, quantities))


def fill_price(quote: float, is_buy: bool, slippage: float) -> float:
    return quote + slippage if is_buy else max(0.05, quote - slippage)


def resolve_exit(contracts: list[ContractData], entries: list[float],
                 signs: list[int], quantities: list[int], entry_ts: str,
                 exit_ts: str, days: list[str], target: float, stop: float,
                 trust_session_open: bool = False) -> dict:
    """Only opens/closes; a close signal executes at the next available open.

    The 09:15 open is often a single off-market print (e.g. 248.90 against a
    121.35 close on 2021-11-15), so by default a session's first bar is judged
    on its close and filled at the next open; trust_session_open restores the
    open check on that bar.

    Missing quotes are explicit stale proxies, carried from already observed closes.
    If no scheduled bar exists, liquidation is stamped at the scheduled exit time.
    """
    sessions = set(days)
    timestamps = sorted({ts for contract in contracts for ts in contract.rows_by_timestamp
                         if entry_ts <= ts <= exit_ts and ts[:10] in sessions
                         and "09:15" <= ts[11:16] <= "15:29"})
    last = list(entries)

    def opens(ts: str) -> list[float]:
        return [c.rows_by_timestamp[ts].open_value if ts in c.rows_by_timestamp else last[i]
                for i, c in enumerate(contracts)]

    def breach(value: float) -> str:
        return "target" if value >= target else "stop" if value <= -stop else ""

    def result(ts: str, prices: list[float], reason: str, trigger: float) -> dict:
        threshold = target if "target" in reason else stop if "stop" in reason else None
        return dict(exit_ts=ts, exit_date=ts[:10], exit_reason=reason,
                    exit_quotes=list(prices), mtm_at_trigger=trigger,
                    overshoot=max(0.0, abs(trigger) - threshold) if threshold else 0.0)

    previous_day = entry_ts[:10]
    for idx, ts in enumerate(timestamps):
        new_session = ts[:10] != previous_day
        session_open_bar = new_session and ts[11:16] == "09:15"
        opening = opens(ts)
        value = mtm(opening, entries, signs, quantities)
        hit = breach(value)
        if ts != entry_ts and hit and (trust_session_open or not session_open_bar):
            reason = ("gap_" + hit if new_session else hit + "_open")
            return result(ts, opening, reason, value)
        if ts == exit_ts:
            return result(ts, opening, "time_exit", value)
        for i, contract in enumerate(contracts):
            bar = contract.rows_by_timestamp.get(ts)
            if bar is not None:
                last[i] = bar.close_value
        value = mtm(last, entries, signs, quantities)
        hit = breach(value)
        if hit:
            if session_open_bar:
                hit = "gap_" + hit
            if idx + 1 < len(timestamps):
                next_ts = timestamps[idx + 1]
                return result(next_ts, opens(next_ts), hit, value)
            return result(ts, last, hit + "_last", value)
        previous_day = ts[:10]
    return result(exit_ts, last, "time_exit_stale", mtm(last, entries, signs, quantities))


def run_backtest(args: argparse.Namespace, logger: logging.Logger) -> list[dict]:
    days, spots = load_spot_data(args.spot_file, args.entry_time)
    day_indices = {day: i for i, day in enumerate(days)}
    all_expiries = [e for e in load_expiry_folders(args.options_dir) if e in day_indices]
    previous_expiry = {e: all_expiries[i - 1] if i else None for i, e in enumerate(all_expiries)}
    expiries = [e for e in all_expiries if args.start_date <= e <= args.end_date]
    rows = []
    cumulative = 0.0
    for expiry in expiries:
        row = dict.fromkeys(FIELDS, "")
        row.update(expiry=expiry, expiry_weekday=datetime.date.fromisoformat(expiry).strftime("%A"),
                   status="SKIPPED", gross_pnl=0.0, costs=0.0, net_pnl=0.0,
                   lot_size=args.lot_size)
        index = day_indices[expiry] - args.days_before
        # Holiday week: N sessions back lands on (or before) the previous expiry,
        # so enter one session later instead.
        prev = previous_expiry[expiry]
        shifted = (args.holiday_fallback and index >= 0 and prev is not None
                   and days[index] <= prev and args.days_before > 1)
        if shifted:
            index += 1
        row["entry_shifted"] = int(shifted)
        if index < 0:
            row["skip_reason"] = "no_entry_day"
        else:
            day = days[index]
            entry_ts = build_ts(day, args.entry_time)
            row.update(entry_date=day, entry_weekday=datetime.date.fromisoformat(day).strftime("%A"),
                       entry_ts=entry_ts)
            spot = spots.get(day)
            if spot is None:
                row["skip_reason"] = "missing_spot_entry"
            else:
                atm = round_to_50(spot)
                row.update(spot=spot, atm=atm)
                cache = {}  # Only retain the current expiry's three contracts.
                contracts, entries, quantities = [], [], []
                signs = [1, -1, 1]
                for name, offset, lots in zip(LEG_NAMES,
                        (args.near_offset, args.mid_offset, args.far_offset),
                        (args.buy1_lots, args.sell_lots, args.buy2_lots)):
                    strike = atm + offset
                    qty = lots * args.lot_size
                    row.update({f"{name}_strike": strike, f"{name}_lots": lots, f"{name}_qty": qty})
                    path = args.options_dir / expiry / f"NIFTY_{strike}_CE_{expiry_suffix(expiry)}.csv"
                    contract = load_contract(path, cache)
                    quote, stale, reason = pick_entry(contract, entry_ts)
                    if reason:
                        row["skip_reason"] = reason
                        break
                    contracts.append(contract)
                    entries.append(quote)
                    quantities.append(qty)
                    row.update({f"{name}_entry_quote": quote, f"{name}_stale_entry": stale})
                if not row["skip_reason"]:
                    outcome = resolve_exit(contracts, entries, signs, quantities, entry_ts,
                                           build_ts(expiry, args.exit_time), days[index:day_indices[expiry] + 1],
                                           args.target, args.stop,
                                           args.gap_fill == "session-open")
                    quotes = outcome.pop("exit_quotes")
                    row.update(outcome)
                    row.update(status="TRADED", days_held=day_indices[row["exit_date"]] - index)
                    net_entry = 0.0
                    for name, sign, qty, entry, exit_quote in zip(LEG_NAMES, signs, quantities, entries, quotes):
                        entry_fill = fill_price(entry, sign == 1, args.slippage_points)
                        exit_fill = fill_price(exit_quote, sign == -1, args.slippage_points)
                        pnl = sign * qty * (exit_fill - entry_fill)
                        row.update({f"{name}_entry_fill": entry_fill, f"{name}_exit_quote": exit_quote,
                                    f"{name}_exit_fill": exit_fill, f"{name}_leg_pnl": pnl})
                        row["gross_pnl"] += pnl
                        row["costs"] += order_cost(entry_fill, qty, sign == -1, day)
                        row["costs"] += order_cost(exit_fill, qty, sign == 1, row["exit_date"])
                        net_entry -= sign * qty * entry_fill
                    row.update(net_entry_rupees=net_entry, net_entry_points=net_entry / args.lot_size,
                               net_pnl=row["gross_pnl"] - row["costs"])
        cumulative += row["net_pnl"]
        row["cumulative_net"] = cumulative
        rows.append(row)
        logger.info("%s %s entry=%s reason=%s net=%.2f", expiry, row["status"], row["entry_date"],
                    row["skip_reason"] or row["exit_reason"], row["net_pnl"])
    return rows


def stats(rows: list[dict]) -> dict:
    pnls = [r["net_pnl"] for r in rows]
    wins = [p for p in pnls if p > 0]
    losses = [p for p in pnls if p < 0]
    n = len(pnls)
    return dict(n=n, net=sum(pnls), avg=sum(pnls) / n if n else 0.0,
                win=100 * len(wins) / n if n else 0.0,
                pf=sum(wins) / -sum(losses) if losses else (math.inf if wins else 0.0),
                avg_win=sum(wins) / len(wins) if wins else 0.0,
                avg_loss=sum(losses) / len(losses) if losses else 0.0)


def performance(rows: list[dict], capital: float) -> tuple[float, float]:
    if not rows:
        return 0.0, 0.0
    years = (datetime.date.fromisoformat(max(r["exit_date"] for r in rows))
             - datetime.date.fromisoformat(min(r["entry_date"] for r in rows))).days / 365.25
    # Realized equity is ordered by liquidation time when independent cycles overlap.
    realized = sorted(rows, key=lambda r: (r["exit_ts"], r["expiry"]))
    return (cagr_of(capital, sum(r["net_pnl"] for r in rows), years) if years else 0.0,
            max_drawdown([r["net_pnl"] for r in realized])[0])


def write_trades_csv(rows: list[dict], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.6f}" if isinstance(v, float) else v for k, v in row.items()})


def write_summary(rows: list[dict], path: Path, args: argparse.Namespace) -> None:
    traded = [r for r in rows if r["status"] == "TRADED"]
    s = stats(traded)
    cagr, dd = performance(traded, args.capital)
    streak = longest = overlaps = 0
    previous_exit = ""
    for row in traded:
        streak = streak + 1 if row["net_pnl"] < 0 else 0
        longest = max(longest, streak)
        overlaps += row["entry_date"] <= previous_exit
        previous_exit = row["exit_date"]
    best = max(traded, key=lambda r: r["net_pnl"], default=None)
    worst = min(traded, key=lambda r: r["net_pnl"], default=None)
    trade_text = lambda r: f"{r['expiry']} ({money(r['net_pnl'])})" if r else "N/A"
    avg_entry = sum(r["net_entry_rupees"] for r in traded) / len(traded) if traded else 0.0
    lines = ["# NIFTY weekly call ladder 1:3:2", "", "## Rules", "",
             f"- Expiry folders in the weekday spot calendar, {args.start_date} through {args.end_date}; no expiry after the last spot session.",
             f"- Entry {args.days_before} spot sessions before expiry at {args.entry_time}; exact spot open, nearest 50, ties up.",
             f"- Holiday fallback: {'on' if args.holiday_fallback else 'off'}. When that day is on or before the previous expiry (holiday week), enter {args.days_before - 1} sessions before expiry instead.",
             f"- CE legs: buy {args.buy1_lots} at ATM+{args.near_offset}, sell {args.sell_lots} at ATM+{args.mid_offset}, buy {args.buy2_lots} at ATM+{args.far_offset}; fixed lot size {args.lot_size} in every year.",
             "- Entry uses exact minute open, else latest same-day close from 09:15 strictly before entry, flagged stale. All legs required; positive entry quotes only.",
             f"- Price-only MTM target Rs {args.target:g}, stop Rs {args.stop:g}; excludes costs/slippage. Opens checked before closes, except entry open. High/low unused.",
             "- Monitor the union of leg minutes on spot sessions, 09:15..15:29, from entry through scheduled exit. Missing legs carry their last known close, initialized to entry quotes.",
             f"- Gap fill mode: {args.gap_fill}. next-open judges each later session's first bar on its close and fills at the next open; session-open fills at the 09:15 open print.",
             "- First bar of each later session captures gaps. Close breaches execute all legs at next timestamp opens, never at the triggering bar open. Last close breaches use that close with _last reason.",
             f"- Scheduled expiry exit at {args.exit_time} open after open-trigger check; if absent for every leg, use last known closes at scheduled exit (time_exit_stale). No later bars are used.",
             f"- Slippage {args.slippage_points:g} against every fill: buys add, sells subtract with floor 0.05. MTM at trigger can differ from execution P/L; overshoot is magnitude beyond the breached threshold.",
             "- Six orders: Rs 20 brokerage/order; exchange 0.0003503, SEBI 0.000001, buy stamp 0.00003; GST 18% on brokerage + exchange + SEBI.",
             "- Sell STT: 0.0005 through 2023-03-31; 0.000625 through 2024-09-30; 0.001 through 2026-03-31; then 0.0015. Costs use each order's actual trade date.",
             "- Net entry points = signed fill cashflow per one lot-size unit; rupees = points × lot size. Debit negative, credit positive; excludes fees.",
             "- Days held counts elapsed spot sessions (same-day exit = 0). Independent cycles may overlap; overlap counts entry on/before previous traded cycle's exit date.",
             f"- Fixed capital {money(args.capital)}; no position compounding. CAGR uses first entry to last exit / 365.25 (zero for zero span). Max DD includes initial zero and orders realized P/L by exit time; CSV cumulative net follows expiry order.",
             "", "## Overall", "", "| Metric | Value |", "|---|---:|"]
    metrics = [("Trades", s["n"]), ("Skipped", len(rows) - s["n"]), ("Net", money(s["net"])),
               ("Gross", money(sum(r["gross_pnl"] for r in traded))),
               ("Costs", money(sum(r["costs"] for r in traded))), ("CAGR", f"{cagr:.2f}%"),
               ("Max DD", money(dd)), ("Max DD / capital", f"{100 * dd / args.capital:.2f}%"),
               ("Win rate", f"{s['win']:.2f}%"), ("Profit factor", f"{s['pf']:.2f}"),
               ("Average", money(s["avg"])), ("Average win", money(s["avg_win"])),
               ("Average loss", money(s["avg_loss"])), ("Best", trade_text(best)), ("Worst", trade_text(worst)),
               ("Longest losing streak", longest), ("Average net entry debit/credit", money(avg_entry)),
               ("Overlaps", overlaps),
               ("Holiday-shifted entries", sum(int(r["entry_shifted"] or 0) for r in traded))]
    lines.extend(f"| {k} | {v} |" for k, v in metrics)
    for title, keys, key_fn in [
            ("By year (expiry)", sorted({r["expiry"][:4] for r in rows}), lambda r: r["expiry"][:4]),
            ("By exit_reason", sorted({r["exit_reason"] for r in traded}), lambda r: r["exit_reason"]),
            ("By expiry weekday (Thursday era vs Tuesday era)",
             ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], lambda r: r["expiry_weekday"])]:
        lines.extend(["", f"## {title}", "", "| Group | Count | Avg net | Total net | Win% | PF |",
                      "|---|---:|---:|---:|---:|---:|"])
        for key in keys:
            g = stats([r for r in traded if key_fn(r) == key])
            lines.append(f"| {key} | {g['n']} | {money(g['avg'])} | {money(g['net'])} | {g['win']:.2f} | {g['pf']:.2f} |")
    lines.extend(["", "## Net P/L distribution", "", "| Bucket | Count |", "|---|---:|"])
    # Disjoint boundaries: -2000 <= x < -1000, ..., 1000 <= x <= 2000.
    buckets = Counter()
    for row in traded:
        p = row["net_pnl"]
        key = ("< -2000" if p < -2000 else "-2000..-1000" if p < -1000
               else "-1000..0" if p < 0 else "0..1000" if p < 1000
               else "1000..2000" if p <= 2000 else "> 2000")
        buckets[key] += 1
    for key in ("< -2000", "-2000..-1000", "-1000..0", "0..1000", "1000..2000", "> 2000"):
        lines.append(f"| {key} | {buckets[key]} |")
    lines.append("\nBucket lower bounds are inclusive; upper bounds exclusive, except 2000 belongs to 1000..2000.")
    for title, reverse in [("worst", False), ("best", True)]:
        lines.extend(["", f"## Top 10 {title} trades", "", "| Expiry | Entry | Exit | Reason | Net |",
                      "|---|---|---|---|---:|"])
        for r in sorted(traded, key=lambda r: r["net_pnl"], reverse=reverse)[:10]:
            lines.append(f"| {r['expiry']} | {r['entry_date']} | {r['exit_ts']} | {r['exit_reason']} | {money(r['net_pnl'])} |")
    lines.extend(["", "## Skip reason counts", "", "| Reason | Count |", "|---|---:|"])
    lines.extend(f"| {reason} | {count} |" for reason, count in sorted(
        Counter(r["skip_reason"] for r in rows if r["status"] == "SKIPPED").items()))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    root = Path(__file__).resolve().parents[3]
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--spot-file", type=Path, default=root / "nifty/NIFTY50_INDEX_5m_last_7y.csv")
    p.add_argument("--options-dir", type=Path, default=root / "NiftyOptions_2020_2026/Options")
    p.add_argument("--results-dir", type=Path, default=root / "backtesting/results/call-ladder-132")
    p.add_argument("--start-date", default="2020-01-01")
    p.add_argument("--end-date", default="2026-12-31")
    p.add_argument("--entry-time", default="09:45")
    p.add_argument("--exit-time", default="15:15")
    for name, default in [("days-before", 4), ("lot-size", 65), ("buy1-lots", 1),
                          ("sell-lots", 3), ("buy2-lots", 2), ("near-offset", 200),
                          ("mid-offset", 400), ("far-offset", 600)]:
        p.add_argument("--" + name, type=int, default=default)
    for name, default in [("slippage-points", 0.25), ("target", 1000.0),
                          ("stop", 1000.0), ("capital", 100000.0)]:
        p.add_argument("--" + name, type=float, default=default)
    p.add_argument("--no-holiday-fallback", dest="holiday_fallback", action="store_false",
                   help="Skip, instead of entering one session later, when the entry day "
                        "falls on or before the previous expiry (holiday weeks)")
    p.add_argument("--gap-fill", choices=("next-open", "session-open"), default="next-open",
                   help="next-open: judge a session's first bar on its close, fill at the next "
                        "open; session-open: fill gaps at the 09:15 open print")
    p.add_argument("--label", default="")
    args = p.parse_args(argv)
    try:
        start = datetime.date.fromisoformat(args.start_date)
        end = datetime.date.fromisoformat(args.end_date)
        entry = datetime.datetime.strptime(args.entry_time, "%H:%M").time()
        exit_time = datetime.datetime.strptime(args.exit_time, "%H:%M").time()
    except ValueError as exc:
        p.error(str(exc))
    if start > end or not datetime.time(9, 15) <= entry < exit_time <= datetime.time(15, 29):
        p.error("Require start-date <= end-date and 09:15 <= entry-time < exit-time <= 15:29")
    args.entry_time, args.exit_time = entry.strftime("%H:%M"), exit_time.strftime("%H:%M")
    offsets = [args.near_offset, args.mid_offset, args.far_offset]
    if (args.days_before < 0 or min(args.lot_size, args.buy1_lots, args.sell_lots, args.buy2_lots) <= 0
            or any(x < 0 or x % 50 for x in offsets) or not offsets[0] < offsets[1] < offsets[2]):
        p.error("Require days-before >= 0, positive lot size/lots, and increasing nonnegative offsets in multiples of 50")
    if (any(not math.isfinite(x) or x <= 0 for x in (args.target, args.stop, args.capital))
            or not math.isfinite(args.slippage_points) or args.slippage_points < 0):
        p.error("Require finite target/stop/capital > 0 and finite slippage >= 0")
    if any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in args.label):
        p.error("Label may contain only letters, digits, underscores and hyphens")
    return args


def main() -> None:
    args = parse_args()
    args.results_dir.mkdir(parents=True, exist_ok=True)
    base = BASE_FILENAME + (f"_{args.label}" if args.label else "")
    log_path = args.results_dir / f"{base}.log"
    logger = configure_logger(log_path)
    try:
        logger.info("Arguments: %s", args)
        rows = run_backtest(args, logger)
        csv_path = args.results_dir / f"{base}_trades.csv"
        summary_path = args.results_dir / f"{base}_summary.md"
        write_trades_csv(rows, csv_path)
        write_summary(rows, summary_path, args)
        traded = [r for r in rows if r["status"] == "TRADED"]
        cagr, dd = performance(traded, args.capital)
        headline = (f"Net {money(sum(r['net_pnl'] for r in traded))} | CAGR {cagr:.2f}% | "
                    f"Max DD {money(dd)} ({100 * dd / args.capital:.2f}%) | Win rate {stats(traded)['win']:.2f}%")
        logger.info(headline)
        print(headline)
        for path in (csv_path, summary_path, log_path):
            print(path)
    finally:
        close_logger(logger)


if __name__ == "__main__":
    main()
