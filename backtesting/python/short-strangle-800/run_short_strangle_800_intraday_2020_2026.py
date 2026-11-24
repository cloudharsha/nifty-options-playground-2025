#!/usr/bin/env python3
"""Standalone NIFTY intraday short strangle with independent resting stops."""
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
BASE_FILENAME = "short_strangle_800_intraday_2020_2026"
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
STT_ERAS = [
    (datetime.date(2023, 3, 31), 0.000500),
    (datetime.date(2024, 9, 30), 0.000625),
    (datetime.date(2026, 3, 31), 0.001000),
    (datetime.date(9999, 12, 31), 0.001500),
]
LEG_FIELDS = ["entry_ts", "entry_quote", "entry_fill", "stale_entry", "stop",
              "exit_ts", "exit_quote", "exit_fill", "exit_reason", "gross"]
FIELDS = (["date", "weekday", "status", "skip_reason", "expiry", "dte_trading",
           "dte_calendar", "spot", "atm", "ce_strike", "pe_strike", "lot_size", "qty"]
          + [f"{side}_{field}" for side in ("ce", "pe") for field in LEG_FIELDS]
          + ["gross_pnl", "costs", "net_pnl", "cumulative_net"])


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


def lot_size(expiry: str) -> int:
    d = datetime.date.fromisoformat(expiry)
    for cutoff, size in [("2021-10-06", 75), ("2024-04-25", 50),
                         ("2024-11-21", 25), ("2025-12-30", 75)]:
        if d <= datetime.date.fromisoformat(cutoff):
            return size
    return 65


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


def first_expiry_on_or_after(expiries: list[str], day: str) -> str | None:
    idx = bisect.bisect_left(expiries, day)
    return expiries[idx] if idx < len(expiries) else None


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


def resolve_leg(contract: ContractData, entry_quote: float, entry_ts: str,
                exit_ts: str, sl_mult: float = 2.0, slippage: float = 0.5,
                qty: int = 75) -> dict:
    """Resting SL: gap at open, intrabar touch at stop; never scan exit bar."""
    stop = entry_quote * sl_mult
    exit_quote, reason, fill_ts = entry_quote, "missing_exit_bar", exit_ts
    for ts in sorted(contract.rows_by_timestamp):
        if not entry_ts <= ts < exit_ts:
            continue
        row = contract.rows_by_timestamp[ts]
        if row.open_value >= stop:
            exit_quote, reason, fill_ts = row.open_value, "gap_sl", ts
            break
        if row.high_value >= stop:
            exit_quote, reason, fill_ts = stop, "sl", ts
            break
    else:
        row = contract.rows_by_timestamp.get(exit_ts)
        if row is not None:
            exit_quote, reason = row.open_value, "day_close"
        else:
            candidates = [ts for ts in contract.rows_by_timestamp
                          if ts[:10] == entry_ts[:10] and ts < exit_ts]
            if candidates:
                # The older close is an explicit stale quote proxy at scheduled exit.
                exit_quote = contract.rows_by_timestamp[max(candidates)].close_value
                reason = "last_bar_before_exit"
    sell_fill = max(0.05, entry_quote - slippage)
    buy_fill = exit_quote + slippage
    return {"entry_ts": entry_ts, "entry_quote": entry_quote, "entry_fill": sell_fill,
            "stop": stop, "exit_ts": fill_ts, "exit_quote": exit_quote,
            "exit_fill": buy_fill, "exit_reason": reason,
            "gross": (sell_fill - buy_fill) * qty}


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


def run_backtest(args: argparse.Namespace, logger: logging.Logger) -> list[dict]:
    days, spots = load_spot_data(args.spot_file, args.entry_time)
    expiries = load_expiry_folders(args.options_dir)
    cache = {}
    cached_expiry = None
    results = []
    cumulative = 0.0
    for day in days:
        if not args.start_date <= day <= args.end_date:
            continue
        row = dict.fromkeys(FIELDS, "")
        row.update(date=day, weekday=WEEKDAYS[datetime.date.fromisoformat(day).weekday()],
                   status="SKIPPED", gross_pnl=0.0, costs=0.0, net_pnl=0.0)
        spot = spots.get(day)
        expiry = first_expiry_on_or_after(expiries, day)
        if spot is None:
            row["skip_reason"] = "missing_spot_entry"
        else:
            atm = round_to_50(spot)
            row.update(spot=spot, atm=atm, ce_strike=atm + args.offset,
                       pe_strike=atm - args.offset)
            if expiry is None:
                row["skip_reason"] = "no_expiry_found"
            else:
                if cached_expiry != expiry:
                    cache.clear()  # Bound memory to the current expiry's contracts.
                    cached_expiry = expiry
                row.update(expiry=expiry, lot_size=lot_size(expiry),
                           qty=lot_size(expiry) * args.lots,
                           dte_calendar=(datetime.date.fromisoformat(expiry)
                                         - datetime.date.fromisoformat(day)).days,
                           dte_trading=bisect.bisect_right(days, expiry)
                                       - bisect.bisect_right(days, day))
                entry_ts = build_ts(day, args.entry_time)
                exit_ts = build_ts(day, args.exit_time)
                legs = {}
                for side in ("ce", "pe"):
                    path = (args.options_dir / expiry /
                            f"NIFTY_{row[side + '_strike']}_{side.upper()}_{expiry_suffix(expiry)}.csv")
                    data = load_contract(path, cache)
                    quote, stale, reason = pick_entry(data, entry_ts)
                    if reason:
                        row["skip_reason"] = reason
                        break
                    legs[side] = (data, quote, stale)
                if not row["skip_reason"]:
                    for side, (data, quote, stale) in legs.items():
                        leg = resolve_leg(data, quote, entry_ts, exit_ts, args.sl_mult,
                                          args.slippage_points, row["qty"])
                        leg["stale_entry"] = stale
                        row.update({f"{side}_{key}": value for key, value in leg.items()})
                        row["costs"] += order_cost(leg["entry_fill"], row["qty"], True, day)
                        row["costs"] += order_cost(leg["exit_fill"], row["qty"], False, day)
                    row["status"] = "TRADED"
                    row["gross_pnl"] = row["ce_gross"] + row["pe_gross"]
                    row["net_pnl"] = row["gross_pnl"] - row["costs"]
        cumulative += row["net_pnl"]
        row["cumulative_net"] = cumulative
        results.append(row)
        logger.info("%s %s reason=%s expiry=%s net=%.2f cumulative=%.2f", day,
                    row["status"], row["skip_reason"], row["expiry"], row["net_pnl"], cumulative)
    return results


def stats(rows: list[dict]) -> dict:
    pnls = [r["net_pnl"] for r in rows]
    wins = [p for p in pnls if p > 0]
    losses = [p for p in pnls if p < 0]
    n = len(rows)
    return dict(n=n, net=sum(pnls), win=100 * len(wins) / n if n else 0,
                pf=sum(wins) / -sum(losses) if losses else (math.inf if wins else 0),
                avg=sum(pnls) / n if n else 0,
                ce_sl=sum(r["ce_exit_reason"] in ("sl", "gap_sl") for r in rows),
                pe_sl=sum(r["pe_exit_reason"] in ("sl", "gap_sl") for r in rows),
                ce_premium=sum(r["ce_entry_quote"] for r in rows) / n if n else 0,
                pe_premium=sum(r["pe_entry_quote"] for r in rows) / n if n else 0,
                avg_win=sum(wins) / len(wins) if wins else 0,
                avg_loss=sum(losses) / len(losses) if losses else 0)


def performance(rows: list[dict], capital: float) -> tuple[float, float]:
    if not rows:
        return 0.0, 0.0
    years = (datetime.date.fromisoformat(rows[-1]["date"])
             - datetime.date.fromisoformat(rows[0]["date"])).days / 365.25
    # One trade date has no measurable annualization interval.
    cagr = cagr_of(capital, sum(r["net_pnl"] for r in rows), years) if years else 0.0
    return cagr, max_drawdown([r["net_pnl"] for r in rows])[0]


def write_daywise_csv(rows: list[dict], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.6f}" if isinstance(v, float) else v
                             for k, v in row.items()})


def write_summary(rows: list[dict], path: Path, args: argparse.Namespace) -> None:
    traded = [r for r in rows if r["status"] == "TRADED"]
    s = stats(traded)
    cagr, dd = performance(traded, args.capital)
    streak = longest = 0
    for row in traded:
        streak = streak + 1 if row["net_pnl"] < 0 else 0
        longest = max(longest, streak)
    best = max(traded, key=lambda r: r["net_pnl"], default=None)
    worst = min(traded, key=lambda r: r["net_pnl"], default=None)
    day_text = lambda r: f"{r['date']} ({money(r['net_pnl'])})" if r else "N/A"
    lines = ["# NIFTY short strangle intraday", "", "## Rules", "",
             f"- Period: {args.start_date} to {args.end_date}; weekdays present in spot data only.",
             f"- Entry {args.entry_time}: spot bar open rounded to nearest 50 (ties up); CE ATM + {args.offset}, PE ATM - {args.offset}.",
             "- First expiry on or after trade date, including expiry day. Trading DTE counts spot sessions after trade date through expiry, using the full spot calendar.",
             "- Option entry is exact minute open, else latest same-day close from 09:15 strictly before entry; no later quote is eligible. Both legs required.",
             f"- Independent resting stops at entry quote × {args.sl_mult:g}: gap fills at open, intrabar touch at stop. Scan entry inclusive, exit exclusive.",
             f"- Exit {args.exit_time} open; else latest same-day close before exit, else entry quote. Stale quote proxies execute at scheduled entry/exit times.",
             f"- Slippage {args.slippage_points:g} points against each fill; sell floor 0.05.",
             f"- Quantity: expiry lot size × {args.lots} lots. Lot sizes: 75 through 2021-10-06; 50 through 2024-04-25; 25 through 2024-11-21; 75 through 2025-12-30; then 65.",
             "- Four orders/day: Rs 20 brokerage each, exchange 0.0003503, SEBI 0.000001, buy stamp 0.00003; GST 18% on brokerage + exchange + SEBI.",
             "- Sell STT: 0.0005 through 2023-03-31; 0.000625 through 2024-09-30; 0.001 through 2026-03-31; then 0.0015.",
             f"- Fixed capital {money(args.capital)}; no compounding of quantity. CAGR uses first to last traded date / 365.25; zero for fewer than two distinct trade dates. Drawdown includes initial zero profit.",
             "", "## Overall", "", "| Metric | Value |", "|---|---:|"]
    metrics = [("Traded", s["n"]), ("Skipped", len(rows) - s["n"]),
               ("Net", money(s["net"])), ("Gross", money(sum(r["gross_pnl"] for r in traded))),
               ("Costs", money(sum(r["costs"] for r in traded))), ("CAGR", f"{cagr:.2f}%"),
               ("Max DD", money(dd)), ("Max DD / capital", f"{100 * dd / args.capital:.2f}%"),
               ("Win rate", f"{s['win']:.2f}%"), ("Profit factor", f"{s['pf']:.2f}"),
               ("Average/day", money(s["avg"])), ("Average win", money(s["avg_win"])),
               ("Average loss", money(s["avg_loss"])), ("Best day", day_text(best)),
               ("Worst day", day_text(worst)), ("Longest losing streak", longest),
               ("Average CE entry premium", f"{s['ce_premium']:.2f}"),
               ("Average PE entry premium", f"{s['pe_premium']:.2f}"),
               ("CE SL hits", s["ce_sl"]), ("PE SL hits", s["pe_sl"]),
               ("Both-SL days", sum(all(r[f"{side}_exit_reason"] in ("sl", "gap_sl")
                                        for side in ("ce", "pe")) for r in traded)),
               ("gap_sl count", sum(r[f"{side}_exit_reason"] == "gap_sl"
                                    for r in traded for side in ("ce", "pe"))),
               ("Stale entries (legs)", sum(r[f"{side}_stale_entry"]
                                           for r in traded for side in ("ce", "pe")))]
    lines.extend(f"| {key} | {value} |" for key, value in metrics)
    groups = [("By year", sorted({r["date"][:4] for r in rows}), lambda r: r["date"][:4]),
              ("By weekday", WEEKDAYS, lambda r: r["weekday"]),
              ("By dte_trading", ["0", "1", "2", "3", "4+"],
               lambda r: str(r["dte_trading"]) if r["dte_trading"] < 4 else "4+")]
    for title, keys, key_fn in groups:
        lines.extend(["", f"## {title}", "",
                      "| Group | Trades | Net | Win% | PF | Avg | CE-SL | PE-SL | Avg CE premium | Avg PE premium |",
                      "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"])
        for key in keys:
            g = stats([r for r in traded if key_fn(r) == key])
            lines.append(f"| {key} | {g['n']} | {money(g['net'])} | {g['win']:.2f} | {g['pf']:.2f} | {money(g['avg'])} | {g['ce_sl']} | {g['pe_sl']} | {g['ce_premium']:.2f} | {g['pe_premium']:.2f} |")
    lines.extend(["", "## Top 10 worst days", "", "| Date | Net | CE exit | PE exit |",
                  "|---|---:|---|---|"])
    for r in sorted(traded, key=lambda r: r["net_pnl"])[:10]:
        lines.append(f"| {r['date']} | {money(r['net_pnl'])} | {r['ce_exit_reason']} | {r['pe_exit_reason']} |")
    lines.extend(["", "## Skip reason counts", "", "| Reason | Days |", "|---|---:|"])
    lines.extend(f"| {reason} | {count} |" for reason, count in sorted(
        Counter(r["skip_reason"] for r in rows if r["status"] == "SKIPPED").items()))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    root = Path(__file__).resolve().parents[3]
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--spot-file", type=Path, default=root / "nifty/NIFTY50_INDEX_5m_last_7y.csv")
    p.add_argument("--options-dir", type=Path, default=root / "NiftyOptions_2020_2026/Options")
    p.add_argument("--results-dir", type=Path, default=root / "backtesting/results/short-strangle-800")
    p.add_argument("--start-date", default="2020-01-01")
    p.add_argument("--end-date", default="2026-12-31")
    p.add_argument("--entry-time", default="09:45")
    p.add_argument("--exit-time", default="15:15")
    p.add_argument("--offset", type=int, default=800)
    p.add_argument("--sl-mult", type=float, default=2.0)
    p.add_argument("--slippage-points", type=float, default=0.5)
    p.add_argument("--lots", type=int, default=1)
    p.add_argument("--capital", type=float, default=300000.0)
    p.add_argument("--label", default="")
    args = p.parse_args(argv)
    try:
        start = datetime.date.fromisoformat(args.start_date)
        end = datetime.date.fromisoformat(args.end_date)
        entry = datetime.datetime.strptime(args.entry_time, "%H:%M").time()
        exit_time = datetime.datetime.strptime(args.exit_time, "%H:%M").time()
    except ValueError as exc:
        p.error(str(exc))
    if start > end or not datetime.time(9, 15) <= entry < exit_time <= datetime.time(15, 30):
        p.error("Require start-date <= end-date and 09:15 <= entry-time < exit-time <= 15:30")
    args.entry_time = entry.strftime("%H:%M")
    args.exit_time = exit_time.strftime("%H:%M")
    if (args.offset < 0 or args.offset % 50 or args.lots <= 0
            or not math.isfinite(args.capital) or args.capital <= 0
            or not math.isfinite(args.sl_mult) or args.sl_mult <= 1
            or not math.isfinite(args.slippage_points) or args.slippage_points < 0):
        p.error("Require offset >= 0 in multiples of 50, lots/capital > 0, sl-mult > 1, slippage >= 0")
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
        csv_path = args.results_dir / f"{base}_daywise.csv"
        summary_path = args.results_dir / f"{base}_summary.md"
        write_daywise_csv(rows, csv_path)
        write_summary(rows, summary_path, args)
        traded = [r for r in rows if r["status"] == "TRADED"]
        cagr, dd = performance(traded, args.capital)
        headline = f"Net {money(sum(r['net_pnl'] for r in traded))} | CAGR {cagr:.2f}% | Max DD {money(dd)} ({100 * dd / args.capital:.2f}%)"
        logger.info(headline)
        print(headline)
        for path in (csv_path, summary_path, log_path):
            print(path)
    finally:
        close_logger(logger)


if __name__ == "__main__":
    main()
