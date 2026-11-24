#!/usr/bin/env python3
"""Standalone NIFTY spot Fibonacci grid; Python 3.10 standard library only."""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import itertools
import logging
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TRADE_FIELDS = ['setup', 'retracement', 'stop', 'target', 'date', 'direction',
                'H', 'L', 'R', 'entry_ts', 'entry', 'stop_level', 'target_level',
                'exit_ts', 'exit', 'exit_reason', 'points', 'ambiguous_bar']


@dataclass(frozen=True)
class Bar:
    timestamp: dt.datetime
    open: float
    high: float
    low: float
    close: float

    @property
    def minute(self) -> int:
        return self.timestamp.hour * 60 + self.timestamp.minute


@dataclass(frozen=True)
class Swing:
    H: float
    L: float
    direction: str
    start: int

    @property
    def R(self) -> float:
        return self.H - self.L


def infer_interval(days: dict[str, list[Bar]]) -> int:
    gaps = Counter()
    for bars in days.values():
        for a, b in zip(bars, bars[1:]):
            seconds = (b.timestamp - a.timestamp).total_seconds()
            if seconds > 0 and seconds % 60 == 0:
                gaps[int(seconds // 60)] += 1
    if not gaps:
        raise ValueError('Cannot infer interval: need consecutive same-day bars')
    return min(gaps, key=lambda gap: (-gaps[gap], gap))


def load_bars(path: Path) -> tuple[dict[str, list[Bar]], int]:
    days = defaultdict(list)
    with path.open(newline='', encoding='utf-8-sig') as fh:
        reader = csv.DictReader(fh)
        if not {'timestamp', 'open', 'high', 'low', 'close', 'volume'} <= set(reader.fieldnames or []):
            raise ValueError('Bars CSV requires timestamp,open,high,low,close,volume')
        for line, row in enumerate(reader, 2):
            timestamp = dt.datetime.fromisoformat(row['timestamp'])
            if timestamp.utcoffset() != dt.timedelta(hours=5, minutes=30):
                raise ValueError(f'Line {line}: timestamp must have +05:30 offset')
            if timestamp.second or timestamp.microsecond:
                raise ValueError(f'Line {line}: timestamps must be whole minutes')
            if timestamp.weekday() >= 5 or not dt.time(9, 15) <= timestamp.time() < dt.time(15, 30):
                continue
            values = [float(row[key]) for key in ('open', 'high', 'low', 'close')]
            o, h, l, c = values
            if not all(math.isfinite(x) for x in values) or l > h:
                raise ValueError(f'Line {line}: invalid OHLC')
            days[timestamp.date().isoformat()].append(Bar(timestamp, o, h, l, c))
    for bars in days.values():
        bars.sort(key=lambda b: b.timestamp)
        if any(a.timestamp == b.timestamp for a, b in zip(bars, bars[1:])):
            raise ValueError('Duplicate bar timestamp')
    return dict(sorted(days.items())), infer_interval(days)


def build_swing(setup: str, bars: list[Bar], previous: list[Bar] | None,
                interval: int, min_range: float) -> tuple[Swing | None, str]:
    if setup == 'prev_day':
        if not previous:
            return None, 'no_previous_day'
        H, L = max(b.high for b in previous), min(b.low for b in previous)
        if previous[-1].close == previous[0].open:
            return None, 'flat_previous_day'
        direction = 'long' if previous[-1].close > previous[0].open else 'short'
        start = 555
    else:
        window = [b for b in bars if 555 <= b.minute and b.minute + interval <= 615]
        if not window:
            return None, 'missing_first_hour'
        hi = max(range(len(window)), key=lambda i: window[i].high)
        lo = min(range(len(window)), key=lambda i: window[i].low)
        if hi == lo:
            return None, 'same_bar_swing'
        H, L = window[hi].high, window[lo].low
        direction = 'long' if lo < hi else 'short'
        start = 615
    swing = Swing(H, L, direction, start)
    if swing.R <= 0 or swing.R < min_range:
        return None, 'min_range'
    return swing, ''


def levels(swing: Swing, retracement: float, stop: str, target: str) -> tuple[float, float, float]:
    sign = 1 if swing.direction == 'long' else -1
    extreme = swing.H if sign == 1 else swing.L
    entry = extreme - sign * retracement * swing.R
    if stop == 'fib0786':
        sl = extreme - sign * .786 * swing.R
    elif stop == 'fib1':
        sl = extreme - sign * swing.R
    else:
        sl = entry - sign * float(stop[5:])
    if target == 'fib0':
        tp = extreme
    elif target.startswith('ext'):
        factor = {'ext1272': 1.272, 'ext1618': 1.618}[target]
        tp = extreme + sign * (factor - 1) * swing.R
    else:
        tp = entry + float(target[2:]) * (entry - sl)
    return entry, sl, tp


def execute(bars: list[Bar], swing: Swing, entry: float, stop: float, target: float,
            last_entry: int = 870, exit_time: int = 915, slippage: float = 0,
            interval: int = 5) -> tuple[dict | None, str]:
    """Resting orders; unknown entry/target touch ordering cancels conservatively."""
    sign = 1 if swing.direction == 'long' else -1
    if sign * (entry - stop) <= 0 or sign * (target - entry) <= 0:
        return None, 'invalid_levels'
    fill = entry_bar = None
    last = None

    def result(bar: Bar, price: float, reason: str, ambiguous: bool = False,
               close_stamp: bool = False) -> tuple[dict, str]:
        stamp = bar.timestamp + dt.timedelta(minutes=interval) if close_stamp else bar.timestamp
        return dict(entry_ts=entry_bar.timestamp.isoformat(), entry=fill,
                    stop_level=stop, target_level=target, exit_ts=stamp.isoformat(),
                    exit=price, exit_reason=reason, points=sign * (price - fill) - 2 * slippage,
                    ambiguous_bar=int(ambiguous)), ''

    for bar in bars:
        if bar.minute < swing.start:
            continue
        if bar.minute >= exit_time:
            if fill is not None:
                if bar.minute == exit_time:
                    return result(bar, bar.open, 'time_exit')
                break
            break
        # Do not use an unfinished bar's high/low/close at the time cutoff.
        if bar.minute + interval > exit_time:
            break
        if fill is None:
            if bar.minute >= last_entry:
                break
            marketable = sign * (bar.open - entry) <= 0
            touches = bar.low <= entry if sign == 1 else bar.high >= entry
            target_hit = bar.high >= target if sign == 1 else bar.low <= target
            if not marketable and target_hit:
                return None, 'target_before_entry'
            if not marketable and not touches:
                continue
            fill = min(entry, bar.open) if sign == 1 else max(entry, bar.open)
            entry_bar = bar
            stop_hit = bar.low <= stop if sign == 1 else bar.high >= stop
            if stop_hit:
                # An open that gaps through both entry and stop fills beyond the stop;
                # the stop then triggers at once, so it can never exit better than the fill.
                exit_price = min(stop, fill) if sign == 1 else max(stop, fill)
                return result(bar, exit_price, 'sl' if exit_price == stop else 'gap_sl')
        else:
            if sign * (bar.open - stop) <= 0:
                return result(bar, bar.open, 'gap_sl')
            if sign * (bar.open - target) >= 0:
                return result(bar, bar.open, 'gap_target')
            stop_hit = bar.low <= stop if sign == 1 else bar.high >= stop
            target_hit = bar.high >= target if sign == 1 else bar.low <= target
            if stop_hit:
                return result(bar, stop, 'sl', target_hit)
            if target_hit:
                return result(bar, target, 'target')
        last = bar
    if fill is not None:
        return result(last, last.close, 'time_exit_fallback', close_stamp=True)
    return None, 'unfilled'


def statistics(trades: list[dict], eligible: int, years: list[int]) -> dict:
    pnls = [t['points'] for t in trades]
    wins, losses = [p for p in pnls if p > 0], [p for p in pnls if p < 0]
    equity = peak = drawdown = 0.0
    streak = longest = 0
    yearly = dict.fromkeys(years, 0.0)
    for t in trades:
        p = t['points']
        yearly[int(t['date'][:4])] += p
        equity += p
        peak = max(peak, equity)
        drawdown = max(drawdown, peak - equity)
        streak = streak + 1 if p < 0 else 0
        longest = max(longest, streak)
    n = len(trades)
    return dict(trades=n, eligible=eligible, fill_rate=100 * n / eligible if eligible else 0,
                total_points=sum(pnls), avg_points=sum(pnls) / n if n else 0,
                win_pct=100 * len(wins) / n if n else 0,
                profit_factor=sum(wins) / -sum(losses) if losses else (math.inf if wins else 0),
                avg_win=sum(wins) / len(wins) if wins else 0,
                avg_loss=sum(losses) / len(losses) if losses else 0,
                max_drawdown=drawdown, longest_losing_streak=longest,
                best_year=max(yearly, key=yearly.get) if yearly else '',
                worst_year=min(yearly, key=yearly.get) if yearly else '',
                points_2019_2022=sum(p for y, p in yearly.items() if y <= 2022),
                points_2023_2026=sum(p for y, p in yearly.items() if y >= 2023),
                time_exit_share=100 * sum(t['exit_reason'].startswith('time_exit') for t in trades) / n if n else 0,
                ambiguous_bars=sum(t['ambiguous_bar'] for t in trades))


def run_backtest(args: argparse.Namespace, logger: logging.Logger) -> tuple[int, list[dict], list[dict], Counter, list[int]]:
    days, interval = load_bars(args.bars_file)
    selected = [d for d in days if args.start_date <= d <= args.end_date]
    if not selected:
        raise ValueError('No weekday bars in requested date range')
    years = sorted({int(d[:4]) for d in selected})
    prepared = {}
    previous = None
    for day, bars in days.items():
        if args.start_date <= day <= args.end_date:
            for setup in args.setups:
                prepared[day, setup] = build_swing(setup, bars, previous, interval, args.min_range)
        previous = bars
    trades, grid, skips = [], [], Counter()
    for setup, r, stop, target in itertools.product(args.setups, args.retracements, args.stops, args.targets):
        identity = dict(setup=setup, retracement=r, stop=stop, target=target)
        combo_trades = []
        eligible = 0
        for day in selected:
            swing, reason = prepared[day, setup]
            if swing is None:
                skips[setup, reason] += 1
                continue
            E, sl, tp = levels(swing, r, stop, target)
            if (E - sl) * (1 if swing.direction == 'long' else -1) <= 0:
                skips[setup, 'invalid_levels'] += 1
                continue
            eligible += 1
            trade, reason = execute(days[day], swing, E, sl, tp, args.last_entry,
                                    args.exit_time, args.slippage_points, interval)
            if trade is None:
                skips[setup, reason] += 1
            else:
                combo_trades.append(dict(identity, date=day, direction=swing.direction,
                                         H=swing.H, L=swing.L, R=swing.R, **trade))
        trades.extend(combo_trades)
        grid.append(dict(identity, **statistics(combo_trades, eligible, years)))
    grid.sort(key=lambda row: row['total_points'], reverse=True)
    logger.info('Interval %sm; %s selected days; %s trades; %s combos', interval, len(selected), len(trades), len(grid))
    return interval, trades, grid, skips, years


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open('w', newline='', encoding='utf-8') as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def write_summary(path: Path, args: argparse.Namespace, interval: int, trades: list[dict],
                  grid: list[dict], skips: Counter, years: list[int]) -> None:
    def fmt(value):
        return f'{value:.2f}' if isinstance(value, float) else str(value)

    def table(fields, rows):
        return ['| ' + ' | '.join(fields) + ' |', '| ' + ' | '.join(['---'] * len(fields)) + ' |'] + [
            '| ' + ' | '.join(fmt(row[f]) for f in fields) + ' |' for row in rows]

    lines = ['# NIFTY SPOT Fibonacci retracement grid', '', '## Rules', '',
             f'Input: `{args.bars_file}`; interval {interval}m; dates {args.start_date} to {args.end_date}.',
             'Weekdays, 09:15–15:30 session. Each combo has at most one trade per day. Pure index points, no options or costs.',
             f'Slippage: {args.slippage_points:g} points per side. Minimum swing range: {args.min_range:g}.',
             'First hour: bars starting at 09:15 or later and closing by 10:15; low before high = long, high before low = short; same-bar extremes skip. Entries start at 10:15.',
             'Previous day: previous available weekday session in the file, including before start-date; its high/low and close versus open determine swing and direction. Entries start at 09:15.',
             'Tied extremes use their first occurrence. No requirement for a complete session; missing data is not reconstructed.',
             'Source OHLC values are preserved, including reported opens/closes outside high/low. Nonfinite prices and inverted high/low are rejected.',
             'Long E=H-rR; stops H-0.786R, L, E-N; targets H, L+1.272R, L+1.618R, E+K(E-stop). Short mirrors these. Nonpositive stop risk skips as invalid_levels.',
             f'Limits cancel on bars starting at or after {minute_text(args.last_entry)}. A marketable open fills first at the better open; otherwise a target touch before entry cancels.',
             'If entry and target touch in the same bar with no marketable open, their order is unknown: conservatively target_before_entry. Only stop is checked on the entry bar; if the open already crossed the stop, the stop exits at the fill (0 points), never better.',
             'Later bars: gap stop, gap target, then stop before target on ambiguous bars. Resting levels use touch fills; opens are used only for already marketable orders.',
             f'Time exit: {minute_text(args.exit_time)} open; if absent, last fully closed bar before cutoff. Bars crossing the cutoff are excluded. Fallback exit_ts is the close availability time.',
             'Intrabar entry/exit timestamps label the containing bar, not a known tick time; swing inputs must already be closed.',
             'Eligible = valid swing and positive stop risk. Fill rate, win rate and time-exit share are percentages; avg loss is signed. Drawdown starts at zero; zero-point trades break losing streaks.',
             'Best/worst year includes all selected calendar years, even years with no fills. Split is year <=2022 versus >=2023; no observation in a half contributes zero.',
             '', '## Grid (total points descending)', '']
    lines += table(list(grid[0]), grid)
    keys = ('setup', 'retracement', 'stop', 'target')
    grouped = defaultdict(Counter)
    for t in trades:
        grouped[tuple(t[k] for k in keys)][int(t['date'][:4])] += t['points']
    for setup in args.setups:
        lines += ['', f'## {setup}: top 5 by year', '']
        rows = []
        for combo in [g for g in grid if g['setup'] == setup][:5]:
            yearly = grouped[tuple(combo[k] for k in keys)]
            rows.append({**{k: combo[k] for k in keys}, **{str(y): yearly[y] for y in years},
                         'total_points': combo['total_points']})
        lines += table(list(keys) + [str(y) for y in years] + ['total_points'], rows)
    positive = sum(g['points_2019_2022'] > 0 and g['points_2023_2026'] > 0 for g in grid)
    lines += ['', '## Robustness', '', f'{positive} / {len(grid)} combos positive in BOTH halves (<=2022 and >=2023).',
              'A half with no observations cannot establish robustness.', '', '## Skip reasons', '',
              'Counts are combo-days (shared setup skips repeat for every combo).', '']
    lines += table(['setup', 'reason', 'count'], [dict(setup=s, reason=r, count=n) for (s, r), n in sorted(skips.items())])
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def minute_text(value: int) -> str:
    return f'{value // 60:02d}:{value % 60:02d}'


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--bars-file', type=Path, default=ROOT / 'nifty/NIFTY50_INDEX_5m_last_7y.csv')
    p.add_argument('--results-dir', type=Path, default=ROOT / 'backtesting/results/fibonacci-spot')
    p.add_argument('--start-date', default='0001-01-01')
    p.add_argument('--end-date', default='9999-12-31')
    p.add_argument('--setups', default='first_hour,prev_day')
    p.add_argument('--retracements', default='0.382,0.5,0.618')
    p.add_argument('--stops', default='fib0786,fib1,fixed30')
    p.add_argument('--targets', default='fib0,ext1272,ext1618,rr2')
    p.add_argument('--min-range', type=float, default=20)
    p.add_argument('--last-entry', default='14:30')
    p.add_argument('--exit-time', default='15:15')
    p.add_argument('--slippage-points', type=float, default=0)
    p.add_argument('--label', default='')
    args = p.parse_args(argv)
    try:
        args.start_date = dt.date.fromisoformat(args.start_date).isoformat()
        args.end_date = dt.date.fromisoformat(args.end_date).isoformat()
        if args.start_date > args.end_date:
            raise ValueError('Require start-date <= end-date')
        for name in ('last_entry', 'exit_time'):
            text = getattr(args, name)
            value = dt.datetime.strptime(text, '%H:%M')
            setattr(args, name, value.hour * 60 + value.minute)
        if not 555 < args.last_entry <= args.exit_time <= 930:
            raise ValueError('Require 09:15 < last-entry <= exit-time <= 15:30')
        for name in ('setups', 'stops', 'targets'):
            values = [s.strip() for s in getattr(args, name).split(',')]
            if not all(values) or len(set(values)) != len(values):
                raise ValueError(f'{name} must be nonempty and unique')
            setattr(args, name, values)
        if not set(args.setups) <= {'first_hour', 'prev_day'}:
            raise ValueError('Unknown setup')
        args.retracements = [float(v) for v in args.retracements.split(',')]
        if (len(set(args.retracements)) != len(args.retracements)
                or any(not math.isfinite(v) or not 0 < v < 1 for v in args.retracements)):
            raise ValueError('Retracements must be unique finite numbers between 0 and 1')
        for values, fixed, prefix in ((args.stops, {'fib0786', 'fib1'}, 'fixed'),
                                      (args.targets, {'fib0', 'ext1272', 'ext1618'}, 'rr')):
            for value in values:
                if value in fixed:
                    continue
                number = float(value[len(prefix):]) if value.startswith(prefix) else 0
                if not math.isfinite(number) or number <= 0:
                    raise ValueError(f'Invalid level type: {value}')
        if any(not math.isfinite(v) or v < 0 for v in (args.min_range, args.slippage_points)):
            raise ValueError('min-range and slippage-points must be finite and nonnegative')
        if any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-' for c in args.label):
            raise ValueError('Label may contain only letters, digits, underscores and hyphens')
    except ValueError as exc:
        p.error(str(exc))
    return args


def main() -> None:
    args = parse_args()
    logger = logging.getLogger('fibonacci_spot')
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter('%(levelname)s %(message)s'))
    logger.addHandler(handler)
    logger.propagate = False
    try:
        interval, trades, grid, skips, years = run_backtest(args, logger)
        args.results_dir.mkdir(parents=True, exist_ok=True)
        base = f'fibonacci_spot_{interval}m' + (f'_{args.label}' if args.label else '')
        paths = [args.results_dir / f'{base}_{suffix}' for suffix in ('trades.csv', 'grid.csv', 'summary.md')]
        write_csv(paths[0], trades, TRADE_FIELDS)
        write_csv(paths[1], grid, list(grid[0]))
        write_summary(paths[2], args, interval, trades, grid, skips, years)
        for setup in args.setups:
            best = next(g for g in grid if g['setup'] == setup)
            print(f"{setup}: r={best['retracement']:g} stop={best['stop']} target={best['target']} points={best['total_points']:.2f}")
        for path in paths:
            print(path)
    finally:
        handler.close()
        logger.removeHandler(handler)


if __name__ == '__main__':
    main()
