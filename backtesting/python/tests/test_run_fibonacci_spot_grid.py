"""Run: python backtesting/python/tests/test_run_fibonacci_spot_grid.py"""
from __future__ import annotations

import ast
import contextlib
import csv
import datetime as dt
import importlib.util
import io
import logging
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
MODULE_PATH = Path(__file__).resolve().parents[1] / 'fibonacci-spot/run_fibonacci_spot_grid.py'
SPEC = importlib.util.spec_from_file_location('run_fibonacci_spot_grid', MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
MOD = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MOD
SPEC.loader.exec_module(MOD)


def bar(time, opening=150, high=160, low=140, close=150, day='2025-01-02'):
    return MOD.Bar(dt.datetime.fromisoformat(f'{day}T{time}:00+05:30'), opening, high, low, close)


def hour(interval=5, day='2025-01-02'):
    result = []
    for minute in range(555, 615, interval):
        result.append(bar(f'{minute // 60:02d}:{minute % 60:02d}',
                          low=100 if minute == 555 else 140,
                          high=200 if minute == 615 - interval else 160, day=day))
    return result


class SwingAndLevelTests(unittest.TestCase):
    def test_interval_mode_ignores_overnight_and_missing_bars(self):
        for interval in (1, 5, 15):
            bars = hour(interval)
            self.assertEqual(MOD.infer_interval({'a': bars[1:], 'b': hour(interval, '2025-01-03')}), interval)
        with self.assertRaises(ValueError):
            MOD.infer_interval({'a': [bar('09:15')]})

    def test_first_hour_closes_by_1015(self):
        for interval in (5, 15):
            bars = hour(interval) + [bar('10:15', high=999, low=1)]
            swing, reason = MOD.build_swing('first_hour', bars, None, interval, 20)
            self.assertEqual(reason, '')
            self.assertEqual((swing.H, swing.L, swing.direction, swing.start), (200, 100, 'long', 615))
            # Reverse the extreme ordering, with the same window and levels.
            first, last = bars[0], bars[-2]
            bars[0] = MOD.Bar(first.timestamp, 150, 200, 140, 150)
            bars[-2] = MOD.Bar(last.timestamp, 150, 160, 100, 150)
            self.assertEqual(MOD.build_swing('first_hour', bars, None, interval, 20)[0].direction, 'short')

    def test_same_bar_missing_window_and_range(self):
        self.assertEqual(MOD.build_swing('first_hour', [bar('09:15')], None, 5, 0)[1], 'same_bar_swing')
        self.assertEqual(MOD.build_swing('first_hour', [bar('10:15')], None, 5, 0)[1], 'missing_first_hour')
        self.assertEqual(MOD.build_swing('first_hour', hour(), None, 5, 101)[1], 'min_range')
        self.assertIsNotNone(MOD.build_swing('first_hour', hour(), None, 5, 100)[0])

    def test_previous_day_uses_full_session_and_open_close_direction(self):
        previous = [bar('09:15', 120, 170, 100, 150), bar('15:25', 170, 220, 160, 180)]
        today = [bar('09:15', high=999, low=1)]
        swing, _ = MOD.build_swing('prev_day', today, previous, 5, 20)
        self.assertEqual((swing.H, swing.L, swing.direction, swing.start), (220, 100, 'long', 555))
        previous[-1] = bar('15:25', 110, 130, 90, 100)
        self.assertEqual(MOD.build_swing('prev_day', today, previous, 5, 20)[0].direction, 'short')
        previous[-1] = bar('15:25', 110, 130, 90, 120)
        self.assertEqual(MOD.build_swing('prev_day', today, previous, 5, 20)[1], 'flat_previous_day')
        self.assertEqual(MOD.build_swing('prev_day', today, None, 5, 20)[1], 'no_previous_day')
        self.assertEqual(MOD.build_swing('prev_day', today, [bar('09:15', close=151)], 5, 21)[1], 'min_range')

    def test_all_levels_in_both_directions(self):
        for direction in ('long', 'short'):
            swing = MOD.Swing(200, 100, direction, 615)
            mirror = (lambda price: price) if direction == 'long' else (lambda price: 300 - price)
            for stop, expected_sl in [('fib0786', 121.4), ('fib1', 100), ('fixed30', 120)]:
                for target, expected_tp in [('fib0', 200), ('ext1272', 227.2), ('ext1618', 261.8),
                                             ('rr2', 150 + 2 * (150 - expected_sl)),
                                             ('rr1.5', 150 + 1.5 * (150 - expected_sl))]:
                    with self.subTest(direction=direction, stop=stop, target=target):
                        E, sl, tp = MOD.levels(swing, .5, stop, target)
                        self.assertAlmostEqual(E, mirror(150))
                        self.assertAlmostEqual(sl, mirror(expected_sl))
                        self.assertAlmostEqual(tp, mirror(expected_tp))
            self.assertAlmostEqual(MOD.levels(swing, .382, 'fib1', 'fib0')[0], mirror(161.8))


class ExecutionTests(unittest.TestCase):
    def execute(self, bars, direction='long', **kwargs):
        # Mirror every price so all execution cases exercise both trade directions.
        if direction == 'short':
            bars = [MOD.Bar(b.timestamp, 300-b.open, 300-b.low, 300-b.high, 300-b.close) for b in bars]
        return MOD.execute(bars, MOD.Swing(200, 100, direction, kwargs.pop('start', 615)),
                           150, 130 if direction == 'long' else 170,
                           200 if direction == 'long' else 100, **kwargs)

    def test_limit_touch_and_improved_open(self):
        for direction in ('long', 'short'):
            for opening, expected in ((170, 150), (145, 145)):
                t, reason = self.execute([bar('10:15', opening, 180, 140), bar('15:15')], direction)
                self.assertEqual(reason, '')
                self.assertEqual(t['entry'], expected if direction == 'long' else 300-expected)
                self.assertEqual(t['entry_ts'][11:16], '10:15')
        t, _ = self.execute([bar('09:15', 145, 180, 140), bar('15:15')], start=555)
        self.assertEqual(t['entry'], 145)

    def test_target_before_entry_and_conservative_unknown_order(self):
        for direction in ('long', 'short'):
            for low in (160, 140):
                t, reason = self.execute([bar('10:15', 170, 210, low), bar('10:20')], direction)
                self.assertIsNone(t)
                self.assertEqual(reason, 'target_before_entry')
            # A known open fill precedes any subsequent target touch.
            t, _ = self.execute([bar('10:15', 145, 210, 140), bar('15:15')], direction)
            self.assertEqual(t['exit_reason'], 'time_exit')

    def test_entry_bar_only_stop_and_no_ambiguous_flag(self):
        for direction in ('long', 'short'):
            t, _ = self.execute([bar('10:15', 145, 210, 140), bar('15:15', 175, 999, 1)], direction)
            self.assertEqual(t['exit_reason'], 'time_exit')
            t, _ = self.execute([bar('10:15', 145, 210, 120)], direction)
            self.assertEqual((t['exit_reason'], t['ambiguous_bar']), ('sl', 0))
            self.assertEqual(t['exit'], 130 if direction == 'long' else 170)

    def test_open_through_entry_and_stop_never_exits_better_than_fill(self):
        # Entry 150, stop 130 (long): the bar opens at 120, below both.
        for direction in ('long', 'short'):
            t, _ = self.execute([bar('10:15', 120, 125, 110)], direction)
            self.assertEqual((t['exit_reason'], t['points']), ('gap_sl', 0))

    def test_later_ambiguous_bar_stop_first(self):
        for direction in ('long', 'short'):
            t, _ = self.execute([bar('10:15'), bar('10:20', 160, 210, 120)], direction)
            self.assertEqual((t['exit_reason'], t['ambiguous_bar']), ('sl', 1))
            self.assertEqual(t['points'], -20)

    def test_gap_and_touch_exits(self):
        for direction in ('long', 'short'):
            for b, reason, expected in [(bar('10:20', 120, 150, 110), 'gap_sl', 120),
                                        (bar('10:20', 210, 220, 190), 'gap_target', 210),
                                        (bar('10:20', 160, 190, 120), 'sl', 130),
                                        (bar('10:20', 160, 210, 140), 'target', 200)]:
                t, _ = self.execute([bar('10:15'), b], direction)
                self.assertEqual(t['exit_reason'], reason)
                self.assertEqual(t['exit'], expected if direction == 'long' else 300-expected)
                self.assertEqual(t['ambiguous_bar'], 0)

    def test_time_exit_uses_open_not_hlc_and_charges_slippage(self):
        t, _ = self.execute([bar('10:15'), bar('15:15', 175, 999, 1, 900)], slippage=1.25)
        self.assertEqual((t['exit_reason'], t['exit'], t['points']), ('time_exit', 175, 22.5))
        self.assertEqual(t['exit_ts'][11:16], '15:15')
        t, _ = self.execute([bar('10:15'), bar('15:10', 160, 180, 140, 170), bar('15:20', 900, 999, 1)])
        self.assertEqual((t['exit_reason'], t['exit'], t['exit_ts'][11:16]), ('time_exit_fallback', 170, '15:15'))

    def test_crossing_cutoff_does_not_read_future_close(self):
        t, _ = self.execute([bar('10:15'), bar('15:10', 170, 180, 140, 175),
                             bar('15:13', 170, 999, 1, 900)])
        self.assertEqual(t['exit'], 175)

    def test_marketable_open_fills_even_if_source_range_excludes_open(self):
        for direction in ('long', 'short'):
            t, _ = self.execute([bar('10:15', 145, 180, 160), bar('15:15')], direction)
            self.assertEqual(t['entry'], 145 if direction == 'long' else 155)

    def test_last_entry_and_setup_start(self):
        for time in ('14:30', '14:35', '15:15'):
            self.assertEqual(self.execute([bar(time)]), (None, 'unfilled'))
        t, _ = self.execute([bar('10:10', 120, 140, 110), bar('10:15', 170, 180, 160),
                             bar('14:25'), bar('15:15')])
        self.assertEqual(t['entry_ts'][11:16], '14:25')
        self.assertEqual(self.execute([bar('10:15', 170, 180, 160)]), (None, 'unfilled'))

    def test_invalid_stop_risk(self):
        self.assertEqual(MOD.execute([bar('10:15')], MOD.Swing(200, 100, 'long', 615),
                                     120, 130, 200), (None, 'invalid_levels'))


class ReportingAndCliTests(unittest.TestCase):
    def test_statistics(self):
        trades = [dict(date=f'{year}-01-02', points=p, ambiguous_bar=a, exit_reason=r)
                  for year, p, a, r in [(2022, 10, 0, 'target'), (2022, -20, 1, 'sl'),
                                        (2023, -5, 0, 'sl'), (2023, 0, 0, 'time_exit'),
                                        (2023, 30, 0, 'time_exit_fallback')]]
        s = MOD.statistics(trades, 10, [2022, 2023])
        for k, v in dict(trades=5, eligible=10, fill_rate=50, total_points=15,
                         avg_points=3, win_pct=40, profit_factor=1.6, avg_win=20,
                         avg_loss=-12.5, max_drawdown=25, longest_losing_streak=2,
                         best_year=2023, worst_year=2022, points_2019_2022=-10,
                         points_2023_2026=25, time_exit_share=40, ambiguous_bars=1).items():
            self.assertAlmostEqual(s[k], v, msg=k)
        self.assertEqual(MOD.statistics([], 0, [])['profit_factor'], 0)

    def test_python310_and_invalid_arguments(self):
        ast.parse(MODULE_PATH.read_text(), feature_version=(3, 10))
        for flags in [['--min-range', '-1'], ['--min-range', 'nan'], ['--slippage-points', 'inf'],
                      ['--slippage-points', '-1'], ['--retracements', '0'], ['--retracements', 'nan'],
                      ['--retracements', '.5,.5'], ['--stops', 'fixed0'], ['--stops', 'fixedinf'],
                      ['--stops', 'bad'], ['--targets', 'rr-1'], ['--targets', 'ext2'],
                      ['--setups', 'bad'], ['--setups', ''], ['--stops', 'fib1,'],
                      ['--label', '../bad'], ['--last-entry', '09:15'], ['--exit-time', '14:00'],
                      ['--start-date', '2026-01-01', '--end-date', '2025-01-01']]:
            with self.subTest(flags=flags), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    MOD.parse_args(flags)

    def test_source_open_outside_reported_range_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'bars.csv'
            path.write_text('timestamp,open,high,low,close,volume\n'
                            '2025-01-02T09:15:00+05:30,170,160,140,150,0\n'
                            '2025-01-02T09:20:00+05:30,150,160,140,130,0\n')
            days, interval = MOD.load_bars(path)
            self.assertEqual(interval, 5)
            self.assertEqual(days['2025-01-02'][0].open, 170)
            self.assertEqual(days['2025-01-02'][1].close, 130)

    def test_csv_filter_previous_day_and_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / 'bars.csv'
            bars = hour(day='2025-01-03') + [bar('15:25', 170, 180, 160, 175, '2025-01-03')]
            bars += hour(day='2025-01-06') + [bar('10:15', 145, 180, 140, 155, '2025-01-06'),
                                             bar('15:15', 175, 180, 170, 175, '2025-01-06')]
            bars += [bar('09:15', day='2025-01-04')]
            with path.open('w', newline='') as fh:
                writer = csv.writer(fh)
                writer.writerow(['timestamp', 'open', 'high', 'low', 'close', 'volume'])
                for b in reversed(bars):
                    writer.writerow([b.timestamp.isoformat(), b.open, b.high, b.low, b.close, 0])
            days, interval = MOD.load_bars(path)
            self.assertEqual(list(days), ['2025-01-03', '2025-01-06'])
            self.assertEqual(interval, 5)
            args = MOD.parse_args(['--bars-file', str(path), '--start-date', '2025-01-06',
                                   '--end-date', '2025-01-06', '--retracements', '.5',
                                   '--stops', 'fixed30', '--targets', 'fib0', '--label', 'test'])
            interval, trades, grid, skips, years = MOD.run_backtest(args, logging.getLogger('test_fib'))
            self.assertEqual(len(grid), 2)
            self.assertEqual(len(trades), 2)
            self.assertTrue(all(t['date'] == '2025-01-06' for t in trades))
            self.assertTrue(all(t['H'] == 200 and t['L'] == 100 for t in trades))
            self.assertEqual(grid[0]['eligible'], 1)
            self.assertFalse(skips)
            MOD.write_csv(root / 'trades.csv', trades, MOD.TRADE_FIELDS)
            MOD.write_csv(root / 'grid.csv', grid, list(grid[0]))
            MOD.write_summary(root / 'summary.md', args, interval, trades, grid, skips, years)
            summary = (root / 'summary.md').read_text()
            self.assertIn('0 / 2 combos positive in BOTH halves', summary)
            self.assertIn('first_hour: top 5 by year', summary)
            self.assertIn('2025', summary)
            with (root / 'trades.csv').open() as fh:
                self.assertEqual(len(list(csv.DictReader(fh))), 2)
            # The first available session cannot manufacture a previous day.
            args.start_date = args.end_date = '2025-01-03'
            _, _, _, skips, _ = MOD.run_backtest(args, logging.getLogger('test_fib'))
            self.assertEqual(skips['prev_day', 'no_previous_day'], 1)


if __name__ == '__main__':
    unittest.main()
