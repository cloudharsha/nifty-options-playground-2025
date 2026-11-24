"""Run: python backtesting/python/tests/test_run_futures_options_hybrid.py"""
from __future__ import annotations

import ast
import contextlib
import csv
import importlib.util
import io
import json
import logging
import math
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
MODULE_PATH = (Path(__file__).resolve().parents[1] / "futures-options-hybrid"
               / "run_futures_options_hybrid_2020_2026.py")
SPEC = importlib.util.spec_from_file_location("run_futures_options_hybrid", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
MOD = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MOD
SPEC.loader.exec_module(MOD)


def write_bars(path, bars):
    """bars: (day, hhmm, open, high, low, close)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["timestamp", "open", "high", "low", "close", "volume", "oi"])
        for day, hhmm, opening, high, low, close in bars:
            writer.writerow([MOD.build_ts(day, hhmm), opening, high, low, close, 100, 1000])


def flat(day, minute, price):
    return day, minute, price, price, price, price


def bar(day, minute, high, low, close):
    return MOD.PriceRow(MOD.build_ts(day, minute), (high + low) / 2, high, low, close)


class Fixture(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.options = self.root / "Options"
        self.options.mkdir()
        self.spot = self.root / "spot.csv"
        self.st_spot = self.root / "spot15.csv"
        self.args = MOD.parse_args([
            "--spot-file", str(self.spot), "--st-spot-file", str(self.st_spot),
            "--options-dir", str(self.options), "--results-dir", str(self.root / "results"),
            "--start-date", "2025-01-02", "--end-date", "2025-01-10",
            "--slippage-points", "0"])
        self.days = ["2024-12-31", "2025-01-02", "2025-01-03", "2025-01-06",
                     "2025-01-07", "2025-01-08", "2025-01-09", "2025-01-10"]
        write_bars(self.spot, [flat(day, minute, 23000) for day in self.days
                              for minute in ("09:15", "09:20", "09:30", "09:45", "15:15", "15:25")])
        self.expiries("2025-01-02", "2025-01-09", "2025-01-16")
        self.logger = logging.getLogger("test_futures_options_hybrid")

    def expiries(self, *expiries):
        for expiry in expiries:
            (self.options / expiry).mkdir(exist_ok=True)

    def leg(self, expiry, strike, kind, bars):
        path = self.options / expiry / f"NIFTY_{strike}_{kind}_{MOD.expiry_suffix(expiry)}.csv"
        write_bars(path, bars)
        return path

    def synthetic(self, expiry, entries, strike=23000, hedge=True):
        """entries: (day, hhmm, call, put). Also create offset hedge/call legs."""
        self.leg(expiry, strike, "CE", [flat(d, m, c) for d, m, c, p in entries])
        self.leg(expiry, strike, "PE", [flat(d, m, p) for d, m, c, p in entries])
        if hedge:
            self.leg(expiry, strike - 200, "PE", [flat(d, m, 10) for d, m, c, p in entries])
            self.leg(expiry, strike + 200, "CE", [flat(d, m, 20) for d, m, c, p in entries])

    def market(self):
        return MOD.Market(self.args)

    def plan(self, expiry="2025-01-09", entry="2025-01-03", exit_day="2025-01-06",
             entry_min="09:45", exit_min="15:15"):
        return dict(expiry=expiry, entry_ts=MOD.build_ts(entry, entry_min),
                    exit_ts=MOD.build_ts(exit_day, exit_min), reason="test_exit")

    def trade(self, variant="fut", direction=1, plans=None):
        return MOD.execute_holding(self.market(), variant, direction, plans or [self.plan()], "test_exit")


class PricingTests(Fixture):
    def test_long_and_short_synthetic_payoff_and_net_points(self):
        self.synthetic("2025-01-09", [("2025-01-03", "09:45", 100, 80),
                                      ("2025-01-06", "15:15", 130, 70)])
        for direction in (1, -1):
            with self.subTest(direction=direction):
                row = self.trade(direction=direction)
                expected = direction * ((130 - 70) - (100 - 80)) * 65
                self.assertEqual(row["status"], "TRADED")
                self.assertEqual(row["gross_before_slippage"], expected)
                self.assertEqual(row["gross_rupees"], expected)
                self.assertAlmostEqual(row["net_rupees"], expected - row["costs"])
                self.assertAlmostEqual(row["net_points"], row["net_rupees"] / 65)

    def test_slippage_directions_for_both_synthetics_and_sell_floor(self):
        self.synthetic("2025-01-09", [("2025-01-03", "09:45", 100, 80),
                                      ("2025-01-06", "15:15", 130, 70)])
        self.args.slippage_points = .5
        for direction in (1, -1):
            row = self.trade(direction=direction)
            self.assertEqual(row["slippage_rupees"], 4 * .5 * 65)
            for leg in row["legs"]:
                self.assertEqual(leg["entry_fill"], leg["entry_quote"] + leg["sign"] * .5)
                self.assertEqual(leg["exit_fill"], leg["exit_quote"] - leg["sign"] * .5)
        self.assertEqual(MOD.fill_price(.1, False, .5), .05)

    def test_each_leg_has_own_quotes_and_stale_never_uses_later_bar(self):
        path = self.leg("2025-01-09", 23000, "CE", [
            flat("2025-01-02", "15:25", 999),
            ("2025-01-03", "09:44", 10, 20, 10, 12),
            flat("2025-01-03", "09:46", 9999),
            ("2025-01-06", "15:14", 20, 22, 20, 22),
            flat("2025-01-06", "15:16", 9999)])
        self.leg("2025-01-09", 23000, "PE", [flat("2025-01-03", "09:45", 8),
                                               flat("2025-01-06", "15:15", 7)])
        row = self.trade()
        ce, pe = row["legs"]
        self.assertEqual((ce["entry_quote"], ce["exit_quote"], ce["stale_entry"], ce["stale_exit"]),
                         (12, 22, 1, 1))
        self.assertEqual((pe["entry_quote"], pe["exit_quote"], pe["stale_entry"], pe["stale_exit"]),
                         (8, 7, 0, 0))
        self.assertEqual(row["gross_rupees"], 11 * 65)
        data = MOD.load_contract(path, {})
        self.assertEqual(MOD.pick_entry(data, MOD.build_ts("2025-01-03", "09:43"))[2],
                         "missing_same_day_quote")

    def test_missing_header_only_zero_and_no_exit_day_skip_whole_trade(self):
        for case in ("missing", "empty", "later_only", "zero", "nan", "no_exit_day"):
            with self.subTest(case=case):
                self.synthetic("2025-01-09", [("2025-01-03", "09:45", 100, 80),
                                              ("2025-01-06", "15:15", 130, 70)])
                path = self.options / "2025-01-09" / "NIFTY_23000_PE_09_JAN_25.csv"
                if case == "missing":
                    path.unlink()
                else:
                    bars = {"empty": [], "later_only": [flat("2025-01-03", "09:46", 80)],
                            "zero": [flat("2025-01-03", "09:45", 0)],
                            "nan": [flat("2025-01-03", "09:45", math.nan)],
                            "no_exit_day": [flat("2025-01-03", "09:45", 80)]}[case]
                    write_bars(path, bars)
                row = self.trade()
                self.assertEqual(row["status"], "SKIPPED")
                self.assertIn("synthetic_pe:", row["reason"])
                self.assertEqual((row["gross_rupees"], row["costs"], row["net_rupees"]), (0, 0, 0))

    def test_covered_call_strike_short_sign_and_collar_long_put(self):
        self.synthetic("2025-01-09", [("2025-01-03", "09:45", 100, 80),
                                      ("2025-01-06", "15:15", 130, 70)])
        self.leg("2025-01-09", 23200, "CE", [flat("2025-01-03", "09:45", 20),
                                               flat("2025-01-06", "15:15", 50)])
        self.leg("2025-01-09", 22800, "PE", [flat("2025-01-03", "09:45", 10),
                                               flat("2025-01-06", "15:15", 15)])
        cc, collar = self.trade("covered_call"), self.trade("collar")
        short = cc["legs"][-1]
        self.assertEqual((short["strike"], short["kind"], short["sign"], short["gross_rupees"]),
                         (23200, "CE", -1, -30 * 65))
        put = collar["legs"][-1]
        self.assertEqual((put["strike"], put["kind"], put["sign"], put["gross_rupees"]),
                         (22800, "PE", 1, 5 * 65))
        self.assertEqual(collar["gross_rupees"] - cc["gross_rupees"], 5 * 65)

    def test_short_hedge_is_long_call_and_all_quantities_fixed(self):
        self.args.lots = 2
        self.synthetic("2025-01-09", [("2025-01-03", "09:45", 100, 80),
                                      ("2025-01-06", "15:15", 130, 70)])
        row = self.trade("fut_hedged", -1)
        self.assertEqual((row["legs"][-1]["kind"], row["legs"][-1]["sign"], row["legs"][-1]["strike"]),
                         ("CE", 1, 23200))
        self.assertTrue(all(leg["qty"] == 130 for leg in row["legs"]))
        self.assertAlmostEqual(row["net_points"], row["net_rupees"] / 130)

    def test_stt_uses_each_actual_order_date(self):
        self.args.start_date, self.args.end_date = "2026-03-31", "2026-04-02"
        write_bars(self.spot, [flat("2026-03-31", "09:45", 23000), flat("2026-04-01", "15:15", 23000)])
        self.expiries("2026-04-02")
        self.synthetic("2026-04-02", [("2026-03-31", "09:45", 100, 80),
                                      ("2026-04-01", "15:15", 130, 70)])
        row = self.trade(plans=[self.plan("2026-04-02", "2026-03-31", "2026-04-01")])
        expected = sum(MOD.order_cost(leg[f"{side}_fill"], 65, sell, day)
                       for leg in row["legs"]
                       for side, sell, day in [("entry", leg["sign"] == -1, "2026-03-31"),
                                               ("exit", leg["sign"] == 1, "2026-04-01")])
        self.assertAlmostEqual(row["costs"], expected)
        for day, rate in [("2023-03-31", .0005), ("2023-04-01", .000625),
                          ("2024-10-01", .001), ("2026-04-01", .0015)]:
            self.assertEqual(MOD.stt_sell_rate(day), rate)
            base = (20 + 650 * (.0003503 + .000001)) * 1.18
            self.assertAlmostEqual(MOD.order_cost(10, 65, True, day), base + 650 * rate)
            self.assertAlmostEqual(MOD.order_cost(10, 65, False, day), base + 650 * .00003)


class CalendarAndStrategyTests(Fixture):
    def test_overnight_strictly_after_entry_and_next_session_exit(self):
        self.args.start_date, self.args.end_date = "2025-01-08", "2025-01-10"
        self.synthetic("2025-01-09", [("2025-01-08", "15:15", 100, 80),
                                      ("2025-01-09", "09:20", 120, 70)])
        self.synthetic("2025-01-16", [("2025-01-09", "15:15", 100, 80),
                                      ("2025-01-10", "09:20", 120, 70)])
        rows = MOD.run_overnight(self.market())
        fut = [r for r in rows if r["variant"] == "fut"]
        self.assertEqual([r["expiries"] for r in fut], ["2025-01-09", "2025-01-16"])
        self.assertTrue(all(r["status"] == "TRADED" for r in fut))
        self.assertEqual(fut[0]["exit_ts"], MOD.build_ts("2025-01-09", "09:20"))
        self.assertEqual(fut[1]["entry_ts"], MOD.build_ts("2025-01-09", "15:15"))
        self.assertEqual(len(rows), 10)

    def test_friday_overnight_exits_monday_not_weekend(self):
        self.args.start_date, self.args.end_date = "2025-01-03", "2025-01-06"
        self.synthetic("2025-01-09", [("2025-01-03", "15:15", 100, 80),
                                      ("2025-01-06", "09:20", 110, 70)])
        with self.spot.open("a") as fh:
            fh.write(f"{MOD.build_ts('2025-01-04', '15:15')},1,1,1,1,0,0\n")
        rows = MOD.run_overnight(self.market())
        self.assertEqual(len(rows), 5)
        self.assertTrue(all(r["exit_ts"][:10] == "2025-01-06" for r in rows))

    def test_spot_control_independent_of_missing_options(self):
        self.args.start_date, self.args.end_date = "2025-01-08", "2025-01-09"
        write_bars(self.spot, [flat("2025-01-08", "15:15", 23000),
                              flat("2025-01-09", "09:20", 23123)])
        rows = MOD.run_overnight(self.market())
        control = rows[-1]
        self.assertEqual((control["variant"], control["net_points"], control["costs"]),
                         ("spot_points", 123, 0))
        self.assertEqual(control["net_rupees"], 123 * 65)
        self.assertTrue(all(r["status"] == "SKIPPED" for r in rows[:-1]))

    def test_sma20_excludes_current_day_and_uses_last_daily_close(self):
        import datetime
        first = datetime.date(2024, 11, 1)
        days = [(first + datetime.timedelta(days=i)).isoformat() for i in range(70)
                if (first + datetime.timedelta(days=i)).weekday() < 5][:22]
        bars = [b for i, day in enumerate(days)
                for b in [flat(day, "09:45", 50000), flat(day, "15:25", 100 + i)]]
        # The current day's final close is deliberately extreme and unavailable at entry.
        bars[-1] = flat(days[-1], "15:25", 999999)
        write_bars(self.spot, bars)
        market = self.market()
        self.assertNotIn(days[19], market.sma20)
        self.assertEqual(market.sma20[days[20]], 109.5)
        self.assertEqual(market.sma20[days[21]], 110.5)
        self.assertEqual(market.daily[days[20]][3], 120)

    def test_trend_filter_and_warmup_do_not_trade(self):
        market = self.market()
        entry, exit_ts = MOD.build_ts("2025-01-03", "09:45"), MOD.build_ts("2025-01-06", "15:15")
        row = MOD.scheduled_trade(market, "fut_trend", entry, exit_ts, "2025-01-09", "test")
        self.assertEqual(row["reason"], "sma_warmup")
        market.sma20["2025-01-03"] = 23000
        row = MOD.scheduled_trade(market, "covered_call_trend", entry, exit_ts, "2025-01-09", "test")
        self.assertEqual(row["reason"], "trend_filter")

    def test_covered_call_enters_first_day_after_previous_expiry(self):
        self.synthetic("2025-01-09", [("2025-01-03", "09:45", 100, 80),
                                      ("2025-01-09", "15:15", 130, 70)])
        rows = MOD.run_covered_call(self.market())
        cycle = [r for r in rows if r["expiries"] == "2025-01-09"]
        self.assertEqual(len(cycle), 4)
        self.assertTrue(all(r["entry_ts"] == MOD.build_ts("2025-01-03", "09:45") for r in cycle))
        self.assertTrue(all(r["exit_ts"] == MOD.build_ts("2025-01-09", "15:15") for r in cycle))
        self.assertEqual([r["status"] for r in cycle], ["TRADED", "TRADED", "TRADED", "SKIPPED"])
        self.assertTrue(all(r["reason"] == "no_previous_expiry" for r in rows[:4]))

    def test_spot_fallback_uses_only_completed_bar_not_later_bar(self):
        write_bars(self.spot, [("2025-01-03", "09:15", 23000, 24000, 22000, 23100),
                              flat("2025-01-03", "09:20", 23200),
                              flat("2025-01-03", "09:30", 99999)])
        market = self.market()
        self.assertEqual(market.spot_quote(MOD.build_ts("2025-01-03", "09:16")), 23000)
        self.assertEqual(market.spot_quote(MOD.build_ts("2025-01-03", "09:20")), 23200)
        self.assertEqual(market.spot_quote(MOD.build_ts("2025-01-03", "09:22")), 23100)
        self.assertEqual(market.spot_quote(MOD.build_ts("2025-01-03", "09:25")), 23200)

    def test_expiry_deadline_and_cache_eviction(self):
        market = self.market()
        self.assertEqual(market.live_expiry(MOD.build_ts("2025-01-09", "15:14")), "2025-01-09")
        self.assertEqual(market.live_expiry(MOD.build_ts("2025-01-09", "15:15")), "2025-01-16")
        old = market.contract("2025-01-02", 23000, "CE")
        self.assertIsNone(old)
        market.contract("2025-01-09", 23000, "PE")
        market.drop_before("2025-01-03")
        self.assertEqual(len(market.cache), 1)
        self.assertEqual(next(iter(market.cache)).parent.name, "2025-01-09")
        _, error = MOD.price_segment(market, "fut", 1, "2025-01-02",
                                     MOD.build_ts("2025-01-02", "09:45"),
                                     MOD.build_ts("2025-01-03", "09:20"), "test")
        self.assertEqual(error, "exit_past_expiry")


class SupertrendTests(Fixture):
    def test_hand_computed_wilder_atr_final_bands_and_flips(self):
        bars = [bar("2025-01-02", "09:15", 11, 9, 10),
                bar("2025-01-02", "09:30", 12, 10, 11),
                bar("2025-01-02", "09:45", 15, 11, 14),
                bar("2025-01-02", "10:00", 14, 10, 11),
                bar("2025-01-02", "10:15", 11, 7, 8)]
        points = MOD.supertrend(bars, 2, 1)
        expected = [(2, 13, 9, -1), (3, 13, 10, 1),
                    (3.5, 15.5, 10, 1), (3.75, 12.75, 10, -1)]
        self.assertEqual([(p.atr, p.upper, p.lower, p.direction) for p in points], expected)
        self.assertEqual(points[1].known_ts, MOD.build_ts("2025-01-02", "10:00"))
        self.assertEqual(MOD.supertrend(bars[:1], 2, 1), [])

    def test_atr_true_range_includes_previous_close_gap(self):
        bars = [bar("2025-01-02", "15:15", 11, 9, 10),
                bar("2025-01-03", "09:15", 22, 20, 21),
                bar("2025-01-03", "09:30", 23, 21, 22)]
        points = MOD.supertrend(bars, 2, 1)
        self.assertEqual(points[0].atr, (2 + 12) / 2)
        self.assertEqual(points[1].atr, (7 + 2) / 2)

    def test_flip_executes_at_bar_close_and_warms_from_prior_year(self):
        self.args.start_date, self.args.end_date = "2025-01-02", "2025-01-03"
        self.args.st_period, self.args.st_mult = 2, 1
        write_bars(self.st_spot, [
            ("2024-12-31", "09:15", 10, 11, 9, 10),
            ("2024-12-31", "09:30", 11, 12, 10, 11),
            ("2025-01-02", "09:15", 11, 12, 10, 11),
            ("2025-01-02", "09:30", 12, 15, 11, 14)])
        self.synthetic("2025-01-02", [("2025-01-02", "09:30", 100, 80),
                                      ("2025-01-02", "09:45", 120, 70),
                                      ("2025-01-02", "15:15", 125, 65)])
        self.synthetic("2025-01-09", [("2025-01-02", "15:15", 100, 80),
                                      ("2025-01-03", "15:15", 110, 75)])
        rows = MOD.run_supertrend(self.market())
        fut = [r for r in rows if r["variant"] == "fut"]
        self.assertEqual(len(fut), 2)
        self.assertEqual((fut[0]["entry_ts"], fut[0]["exit_ts"], fut[0]["direction"]),
                         (MOD.build_ts("2025-01-02", "09:30"), MOD.build_ts("2025-01-02", "09:45"), "short"))
        self.assertEqual(fut[0]["gross_rupees"], -30 * 65)
        self.assertEqual(fut[1]["entry_ts"], fut[0]["exit_ts"])
        self.assertEqual((fut[1]["rolls"], fut[1]["reason"]), (1, "end_of_range"))
        self.assertTrue(all(r["status"] == "TRADED" for r in rows))

    def test_after_session_signal_uses_actual_next_option_minute_not_0930(self):
        self.synthetic("2025-01-09", [("2025-01-03", "09:15", 100, 80),
                                      ("2025-01-03", "09:18", 101, 79)])
        market = self.market()
        self.assertEqual(MOD.action_time(market, MOD.build_ts("2025-01-02", "15:30")),
                         MOD.build_ts("2025-01-03", "09:18"))
        self.assertEqual(MOD.action_time(market, MOD.build_ts("2025-01-03", "09:30")),
                         MOD.build_ts("2025-01-03", "09:30"))
        self.synthetic("2025-01-09", [("2025-01-06", "09:16", 100, 80)])
        self.assertEqual(MOD.action_time(self.market(), MOD.build_ts("2025-01-03", "15:30")),
                         MOD.build_ts("2025-01-06", "09:16"))

    def test_roll_at_1515_new_expiry_fresh_atm_same_direction_and_costs(self):
        # Fresh ATM at the roll must be different from the original ATM.
        write_bars(self.spot, [flat("2025-01-03", "09:45", 23000),
                              flat("2025-01-09", "15:15", 23125),
                              flat("2025-01-10", "15:15", 23200)])
        self.synthetic("2025-01-09", [("2025-01-03", "09:45", 100, 80),
                                      ("2025-01-09", "15:15", 200, 20)])
        self.synthetic("2025-01-16", [("2025-01-09", "15:15", 100, 80),
                                      ("2025-01-10", "15:15", 120, 60)], strike=23150)
        market = self.market()
        plans, error = MOD.holding_plans(market, MOD.build_ts("2025-01-03", "09:45"),
                                         MOD.build_ts("2025-01-10", "15:15"), "flip")
        self.assertEqual(error, "")
        self.assertEqual(len(plans), 2)
        self.assertEqual(plans[0]["exit_ts"], MOD.build_ts("2025-01-09", "15:15"))
        self.assertEqual(plans[1]["entry_ts"], plans[0]["exit_ts"])
        row = MOD.execute_holding(market, "fut", 1, plans, "flip")
        self.assertEqual((row["status"], row["rolls"], row["expiries"]),
                         ("TRADED", 1, "2025-01-09;2025-01-16"))
        self.assertEqual([s["legs"][0]["strike"] for s in row["segments"]], [23000, 23150])
        self.assertEqual(row["gross_rupees"], (160 + 40) * 65)
        self.assertEqual(len(row["legs"]), 4)
        self.assertAlmostEqual(row["costs"], sum(leg["costs"] for leg in row["legs"]))
        self.assertGreater(row["costs"], 8 * 20)
        # Missing a next-expiry leg rejects the holding, without crossing expiry.
        (self.options / "2025-01-16" / "NIFTY_23150_PE_16_JAN_25.csv").unlink()
        row = MOD.execute_holding(self.market(), "fut", 1, plans, "flip")
        self.assertEqual((row["status"], row["costs"], row["net_rupees"]), ("SKIPPED", 0, 0))
        self.assertIn("segment1:", row["reason"])

    def test_roll_without_next_weekly_quote_reopens_next_session_0916(self):
        # 2020-24 shape: the next weekly has no bars on the old expiry day.
        write_bars(self.spot, [flat("2025-01-03", "09:45", 23000),
                              flat("2025-01-09", "15:15", 23125),
                              flat("2025-01-10", "09:15", 23150),
                              flat("2025-01-10", "15:15", 23200)])
        self.synthetic("2025-01-09", [("2025-01-03", "09:45", 100, 80),
                                      ("2025-01-09", "15:15", 200, 20)])
        self.synthetic("2025-01-16", [("2025-01-10", "09:16", 100, 80),
                                      ("2025-01-10", "15:15", 120, 60)], strike=23150)
        market = self.market()
        plans, error = MOD.holding_plans(market, MOD.build_ts("2025-01-03", "09:45"),
                                         MOD.build_ts("2025-01-10", "15:15"), "flip")
        self.assertEqual(error, "")
        self.assertEqual([p["entry_ts"] for p in plans],
                         [MOD.build_ts("2025-01-03", "09:45"), MOD.build_ts("2025-01-10", "09:16")])
        row = MOD.execute_holding(market, "fut", 1, plans, "flip")
        self.assertEqual((row["status"], row["rolls"], row["flat_rolls"]), ("TRADED", 1, 1))
        self.assertEqual(row["gross_rupees"], (160 + 40) * 65)

    def test_flip_at_roll_time_avoids_redundant_old_direction_reopen(self):
        market = self.market()
        deadline = MOD.build_ts("2025-01-09", "15:15")
        plans, error = MOD.holding_plans(market, MOD.build_ts("2025-01-03", "09:45"), deadline, "flip")
        self.assertEqual(error, "")
        self.assertEqual(len(plans), 1)
        self.assertEqual(plans[0]["reason"], "flip")
        next_plans, error = MOD.holding_plans(market, deadline, MOD.build_ts("2025-01-10", "15:15"), "end")
        self.assertEqual(next_plans[0]["expiry"], "2025-01-16")

    def test_never_trades_before_20200102(self):
        self.args.start_date, self.args.end_date = "2019-12-31", "2020-01-03"
        self.args.st_period = 1
        write_bars(self.spot, [flat(day, minute, 23000)
                              for day in ("2019-12-31", "2020-01-01", "2020-01-02", "2020-01-03")
                              for minute in ("09:15", "09:30", "15:15")])
        write_bars(self.st_spot, [flat(day, "09:15", 23000)
                                 for day in ("2019-12-31", "2020-01-01", "2020-01-02")])
        self.expiries("2020-01-09")
        rows = MOD.run_supertrend(self.market())
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(r["entry_ts"] == MOD.build_ts("2020-01-02", "09:30") for r in rows))


class ReportsAndValidationTests(Fixture):
    def test_reports_json_and_statistics_include_skips_and_control(self):
        self.args.start_date, self.args.end_date = "2025-01-08", "2025-01-09"
        self.synthetic("2025-01-09", [("2025-01-08", "15:15", 100, 80),
                                      ("2025-01-09", "09:20", 110, 75)])
        rows = MOD.run_backtest(self.args, "overnight", self.logger)
        csv_path, summary_path = self.root / "trades.csv", self.root / "summary.md"
        MOD.write_trades_csv(rows, csv_path)
        MOD.write_summary(rows, summary_path, self.args, "overnight")
        with csv_path.open(newline="") as fh:
            output = list(csv.DictReader(fh))
        self.assertEqual(len(output), 5)
        self.assertEqual(json.loads(output[0]["legs"])[0]["entry_quote"], 100)
        self.assertEqual(json.loads(output[0]["segments"])[0]["expiry"], "2025-01-09")
        text = summary_path.read_text()
        for expected in ("## Rules", "## Variant comparison", "## By year", "## Spot control by year",
                         "## Skip reasons per variant", "fut_put_trend", "sma_warmup"):
            self.assertIn(expected, text)
        for strategy in MOD.VARIANTS:
            MOD.write_summary([], summary_path, self.args, strategy)
        s = MOD.stats(rows[:1], self.args)
        self.assertEqual(s["trades"], 1)
        self.assertEqual(s["skipped"], 0)
        self.assertAlmostEqual(s["net"], rows[0]["net_rupees"])
        self.assertEqual(s["cagr"], MOD.cagr_of(self.args.capital, s["net"], 2 / 365.25))

    def test_drawdown_starts_at_zero_and_cagr_is_real_after_ruin(self):
        self.assertEqual(MOD.max_drawdown([-100, 50, -100])[0], 150)
        self.assertEqual(MOD.cagr_of(100, -200, 2), -100)
        self.assertAlmostEqual(MOD.cagr_of(100, 21, 2), 10)
        a = MOD.new_trade("fut", "2025-01-02", "2025-01-03", 1, 65)
        b = MOD.new_trade("fut", "2025-01-02", "2025-01-06", 1, 65)
        a.update(status="TRADED", net_rupees=-100)
        b.update(status="TRADED", net_rupees=50)
        self.assertEqual(MOD.stats([b, a], self.args)["dd"], 100)
        self.assertEqual(MOD.stats([b, a], self.args)["pf"], .5)

    def test_python310_syntax_and_invalid_arguments(self):
        ast.parse(MODULE_PATH.read_text(), feature_version=(3, 10))
        for flags in [["--strategy", "invalid"], ["--lot-size", "0"], ["--lots", "0"],
                      ["--hedge-offset", "201"], ["--call-offset", "-50"], ["--st-period", "0"],
                      ["--st-mult", "nan"], ["--capital", "inf"], ["--capital", "0"],
                      ["--slippage-points", "-1"], ["--slippage-points", "nan"],
                      ["--label", "../bad"], ["--on-entry", "15:16"], ["--on-exit", "09:00"],
                      ["--cc-entry", "bad"], ["--start-date", "2027-01-01"],
                      ["--end-date", "not-a-date"], ["--management", "stop"]]:
            with self.subTest(flags=flags), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    MOD.parse_args(flags)
        args = MOD.parse_args([])
        self.assertEqual((args.lot_size, args.lots, args.capital, args.slippage_points),
                         (65, 1, 250000, .5))


if __name__ == "__main__":
    unittest.main()
