"""Run: python backtesting/python/tests/test_run_call_ladder_132_weekly.py"""
from __future__ import annotations

import ast
import contextlib
import csv
import importlib.util
import io
import logging
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
MODULE_PATH = (Path(__file__).resolve().parents[1] / "call-ladder-132"
               / "run_call_ladder_132_weekly_2020_2026.py")
SPEC = importlib.util.spec_from_file_location("run_call_ladder_132_weekly", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
MOD = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MOD
SPEC.loader.exec_module(MOD)
# Jan 1 is deliberately absent: a holiday between entry and expiry.
DAYS = ["2024-12-31", "2025-01-02", "2025-01-03", "2025-01-06", "2025-01-07"]
ENTRY = MOD.build_ts(DAYS[0], "09:45")
EXIT = MOD.build_ts(DAYS[-1], "15:15")


def contract(bars):
    """bars: (day, hhmm, open, close); preserve arbitrary input order."""
    rows = {}
    for day, hhmm, opening, close in bars:
        ts = MOD.build_ts(day, hhmm)
        # Extreme highs deliberately have no effect on this close/open strategy.
        rows[ts] = MOD.PriceRow(ts, opening, 99999, close)
    return MOD.ContractData(Path("synthetic.csv"), rows)


class MonitoringTests(unittest.TestCase):
    def resolve(self, near, middle=(), far=(), **kwargs):
        return MOD.resolve_exit([contract(near), contract(middle), contract(far)],
                                [10, 10, 10], [1, -1, 1], [65, 195, 130],
                                ENTRY, EXIT, DAYS, **dict(target=1000, stop=1000, **kwargs))

    def test_mtm_signs_and_quantities(self):
        self.assertEqual(MOD.mtm([12, 13, 14], [10, 10, 10], [1, -1, 1], [65, 195, 130]), 65)

    def test_close_breach_fills_next_timestamp_open_not_trigger_bar(self):
        r = self.resolve([(DAYS[0], "09:45", 10, 30),
                          (DAYS[0], "09:46", 40, 2)])
        self.assertEqual((r["exit_reason"], r["exit_ts"], r["exit_quotes"]),
                         ("target", MOD.build_ts(DAYS[0], "09:46"), [40, 10, 10]))
        self.assertEqual(r["mtm_at_trigger"], 1300)
        self.assertEqual(r["overshoot"], 300)

    def test_stop_close_breach_uses_next_open_and_forward_fills_other_legs(self):
        r = self.resolve([(DAYS[0], "09:45", 10, 11)],
                         [(DAYS[0], "09:45", 10, 16), (DAYS[0], "09:48", 20, 20)])
        self.assertEqual((r["exit_reason"], r["exit_quotes"]), ("stop", [11, 20, 10]))
        self.assertEqual(r["mtm_at_trigger"], 65 - 1170)

    def test_next_session_gap_target_and_stop_fill_that_open(self):
        for price, reason in [(30, "gap_target"), (0, "gap_stop")]:
            with self.subTest(reason=reason):
                r = self.resolve([], [], [(DAYS[0], "15:29", 10, 10),
                                          (DAYS[1], "09:17", price, 10)],
                                 trust_session_open=True)
                self.assertEqual((r["exit_reason"], r["exit_ts"], r["exit_quotes"]),
                                 (reason, MOD.build_ts(DAYS[1], "09:17"), [10, 10, price]))

    def test_default_gap_ignores_session_open_print_and_fills_next_open(self):
        # Off-market 09:15 print breaches, but the bar closes back inside the band.
        r = self.resolve([], [], [(DAYS[0], "15:29", 10, 10),
                                  (DAYS[1], "09:15", 30, 10), (DAYS[1], "09:16", 10, 10)])
        self.assertTrue(r["exit_reason"].startswith("time_exit"))
        # A genuine gap that holds through the 09:15 close exits at the 09:16 open.
        r = self.resolve([], [], [(DAYS[0], "15:29", 10, 10),
                                  (DAYS[1], "09:15", 30, 28), (DAYS[1], "09:16", 27, 27)])
        self.assertEqual((r["exit_reason"], r["exit_ts"], r["exit_quotes"]),
                         ("gap_target", MOD.build_ts(DAYS[1], "09:16"), [10, 10, 27]))

    def test_open_check_is_not_applied_on_entry_bar(self):
        r = self.resolve([(DAYS[0], "09:45", 100, 10), (DAYS[-1], "15:15", 10, 100)])
        self.assertEqual((r["exit_reason"], r["exit_ts"]), ("time_exit", EXIT))
        self.assertEqual(r["mtm_at_trigger"], 0)

    def test_same_day_open_target_and_stop_precede_close_and_time_exit(self):
        for price, reason in [(30, "target_open"), (0, "stop_open")]:
            r = self.resolve([], [], [(DAYS[0], "09:45", 10, 10),
                                      (DAYS[0], "09:46", price, 10)])
            self.assertEqual(r["exit_reason"], reason)
        r = self.resolve([(DAYS[-1], "15:14", 10, 10), (DAYS[-1], "15:15", 30, 10)])
        self.assertEqual(r["exit_reason"], "target_open")

    def test_forward_fill_uses_last_close_not_last_open(self):
        r = self.resolve([(DAYS[0], "09:45", 8, 11)],
                         [(DAYS[0], "09:45", 10, 10), (DAYS[0], "09:46", 16, 10)])
        self.assertEqual(r["exit_reason"], "stop_open")
        self.assertEqual(r["exit_quotes"], [11, 16, 10])
        self.assertEqual(r["mtm_at_trigger"], -1105)

    def test_time_exit_uses_1515_open_and_missing_leg_closes(self):
        r = self.resolve([(DAYS[-1], "15:14", 10, 12), (DAYS[-1], "15:16", 1000, 1000)],
                         [(DAYS[-1], "15:15", 11, 1000)])
        self.assertEqual((r["exit_reason"], r["exit_ts"], r["exit_quotes"]),
                         ("time_exit", EXIT, [12, 11, 10]))

    def test_missing_scheduled_bar_uses_closes_with_stale_reason(self):
        r = self.resolve([(DAYS[-1], "15:14", 11, 12), (DAYS[-1], "15:16", 100, 100)])
        self.assertEqual((r["exit_reason"], r["exit_ts"], r["exit_quotes"]),
                         ("time_exit_stale", EXIT, [12, 10, 10]))

    def test_final_close_breaches_have_last_suffix(self):
        for price, reason in [(30, "target_last"), (0, "stop_last")]:
            r = self.resolve([], [], [(DAYS[-1], "15:14", 10, price)])
            self.assertEqual(r["exit_reason"], reason)
            self.assertEqual(r["exit_quotes"], [10, 10, price])

    def test_noncalendar_days_and_outside_session_are_ignored(self):
        r = self.resolve([(DAYS[0], "09:44", 100, 100),
                          (DAYS[0], "15:30", 100, 100),
                          ("2025-01-01", "09:45", 100, 100),
                          (DAYS[-1], "15:15", 10, 100)])
        self.assertEqual(r["exit_reason"], "time_exit")

    def test_slippage_direction_and_sell_floor(self):
        self.assertEqual(MOD.fill_price(10, True, .25), 10.25)
        self.assertEqual(MOD.fill_price(10, False, .25), 9.75)
        self.assertEqual(MOD.fill_price(.1, False, .25), .05)


class EntryAndHelperTests(unittest.TestCase):
    def test_rounding_half_up(self):
        for price, expected in [(23024, 23000), (23025, 23050), (23074, 23050), (23075, 23100)]:
            self.assertEqual(MOD.round_to_50(price), expected)

    def test_exact_and_stale_entry(self):
        data = contract([(DAYS[0], "09:44", 8, 9), (DAYS[0], "09:45", 10, 30)])
        self.assertEqual(MOD.pick_entry(data, ENTRY), (10, 0, ""))
        data = contract([(DAYS[0], "09:44", 8, 9), (DAYS[0], "09:46", 100, 100)])
        self.assertEqual(MOD.pick_entry(data, ENTRY), (9, 1, ""))

    def test_missing_header_only_zero_and_invalid_entry(self):
        for data, reason in [(None, "missing_contract_file"), (contract([]), "missing_entry_candle"),
                             (contract([(DAYS[0], "09:45", 0, 2)]), "zero_price"),
                             (contract([(DAYS[0], "09:44", 2, float('nan'))]), "zero_price"),
                             (contract([(DAYS[0], "09:14", 1, 1),
                                        (DAYS[1], "09:44", 1, 1)]), "missing_entry_candle")]:
            self.assertEqual(MOD.pick_entry(data, ENTRY)[2], reason)

    def test_cost_eras_drawdown_and_cagr(self):
        for day, rate in [("2023-03-31", .0005), ("2023-04-01", .000625),
                          ("2024-10-01", .001), ("2026-04-01", .0015)]:
            base = 20 + 650 * (.0003503 + .000001)
            self.assertAlmostEqual(MOD.order_cost(10, 65, True, day), base * 1.18 + 650 * rate)
            self.assertAlmostEqual(MOD.order_cost(10, 65, False, day), base * 1.18 + 650 * .00003)
        self.assertEqual(MOD.max_drawdown([-100, 50, -100])[0], 150)
        self.assertEqual(MOD.cagr_of(100, -200, 2), -100)
        self.assertAlmostEqual(MOD.cagr_of(100, 21, 2), 10)

    def test_python310_syntax_and_invalid_arguments(self):
        ast.parse(MODULE_PATH.read_text(), feature_version=(3, 10))
        for flags in [["--days-before", "-1"], ["--lot-size", "0"], ["--buy1-lots", "0"],
                      ["--near-offset", "401"], ["--mid-offset", "200"],
                      ["--target", "nan"], ["--stop", "0"], ["--capital", "inf"],
                      ["--slippage-points", "-1"], ["--label", "../bad"],
                      ["--entry-time", "09:00"], ["--exit-time", "15:30"],
                      ["--start-date", "2027-01-01"]]:
            with self.subTest(flags=flags), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    MOD.parse_args(flags)


class BacktestTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.spot = self.root / "spot.csv"
        self.spot.write_text("timestamp,open\n" + "".join(
            f"{MOD.build_ts(day, '09:45')},23025\n" for day in DAYS))
        self.options = self.root / "Options"
        (self.options / DAYS[-1]).mkdir(parents=True)
        self.args = MOD.parse_args(["--spot-file", str(self.spot), "--options-dir", str(self.options),
                                    "--start-date", "2025-01-07", "--end-date", "2025-01-07"])
        self.logger = logging.getLogger("test_call_ladder")

    def write_leg(self, name, bars, expiry=None):
        expiry = expiry or DAYS[-1]
        strike = {"buy1": 23250, "sell": 23450, "buy2": 23650}[name]
        path = self.options / expiry / f"NIFTY_{strike}_CE_{MOD.expiry_suffix(expiry)}.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["timestamp", "open", "high", "low", "close", "volume", "oi"])
            for day, hhmm, opening, close in bars:
                writer.writerow([MOD.build_ts(day, hhmm), opening, 99999, 0, close, 100, 1000])

    def write_all(self):
        for name in MOD.LEG_NAMES:
            self.write_leg(name, [(DAYS[0], "09:45", 10, 10), (DAYS[-1], "15:15", 10, 9999)])

    def run_rows(self):
        return MOD.run_backtest(self.args, self.logger)

    def test_calendar_holiday_strikes_fixed_lots_costs_and_reports(self):
        self.write_all()
        # One stale leg, with the exact minute missing.
        self.write_leg("buy2", [(DAYS[0], "09:44", 12, 10), (DAYS[-1], "15:15", 10, 9999)])
        rows = self.run_rows()
        r = rows[0]
        self.assertEqual((r["status"], r["entry_date"], r["expiry"], r["days_held"]),
                         ("TRADED", DAYS[0], DAYS[-1], 4))
        self.assertEqual((r["entry_weekday"], r["expiry_weekday"]), ("Tuesday", "Tuesday"))
        self.assertEqual((r["atm"], r["buy1_strike"], r["sell_strike"], r["buy2_strike"]),
                         (23050, 23250, 23450, 23650))
        self.assertEqual((r["lot_size"], r["buy1_qty"], r["sell_qty"], r["buy2_qty"]), (65, 65, 195, 130))
        self.assertEqual(r["buy2_stale_entry"], 1)
        self.assertEqual((r["exit_reason"], r["exit_ts"], r["mtm_at_trigger"]), ("time_exit", EXIT, 0))
        self.assertEqual((r["buy1_entry_fill"], r["buy1_exit_fill"]), (10.25, 9.75))
        self.assertEqual((r["sell_entry_fill"], r["sell_exit_fill"]), (9.75, 10.25))
        self.assertEqual((r["buy2_entry_fill"], r["buy2_exit_fill"]), (10.25, 9.75))
        self.assertEqual((r["gross_pnl"], r["net_entry_points"], r["net_entry_rupees"]), (-195, -1.5, -97.5))
        expected = sum(MOD.order_cost(fill, qty, is_sell, day)
                       for fill, qty, is_sell, day in [(10.25, 65, False, DAYS[0]),
                           (9.75, 65, True, DAYS[-1]), (9.75, 195, True, DAYS[0]),
                           (10.25, 195, False, DAYS[-1]), (10.25, 130, False, DAYS[0]),
                           (9.75, 130, True, DAYS[-1])])
        self.assertAlmostEqual(r["costs"], expected)
        self.assertAlmostEqual(r["net_pnl"], -195 - expected)
        self.assertEqual(r["cumulative_net"], r["net_pnl"])
        output, summary = self.root / "trades.csv", self.root / "summary.md"
        MOD.write_trades_csv(rows, output)
        MOD.write_summary(rows, summary, self.args)
        with output.open(newline="") as fh:
            self.assertEqual(next(csv.DictReader(fh))["exit_reason"], "time_exit")
        for text in ["## Rules", "## Overall", "## By year", "## By exit_reason", "## By expiry weekday",
                     "## Net P/L distribution", "## Top 10 worst trades", "## Top 10 best trades", "## Skip reason counts"]:
            self.assertIn(text, summary.read_text())

    def test_holiday_week_entry_on_previous_expiry_shifts_one_session_later(self):
        (self.options / DAYS[0]).mkdir()  # DAYS[0] is now the previous expiry
        for name in MOD.LEG_NAMES:
            self.write_leg(name, [(DAYS[1], "09:45", 10, 10), (DAYS[-1], "15:15", 10, 9999)])
        r = self.run_rows()[0]
        self.assertEqual((r["status"], r["entry_date"], r["entry_shifted"], r["days_held"]),
                         ("TRADED", DAYS[1], 1, 3))
        self.args.holiday_fallback = False
        r = self.run_rows()[0]
        self.assertEqual((r["entry_date"], r["entry_shifted"], r["status"]), (DAYS[0], 0, "SKIPPED"))

    def test_missing_leg_file_skips_cycle(self):
        self.write_leg("buy1", [(DAYS[0], "09:45", 10, 10)])
        r = self.run_rows()[0]
        self.assertEqual((r["status"], r["skip_reason"]), ("SKIPPED", "missing_contract_file"))
        self.assertEqual((r["gross_pnl"], r["costs"], r["net_pnl"]), (0, 0, 0))
        MOD.write_summary([r], self.root / "summary.md", self.args)
        MOD.write_summary([], self.root / "empty.md", self.args)

    def test_header_only_missing_spot_and_no_entry_day(self):
        self.write_leg("buy1", [])
        self.assertEqual(self.run_rows()[0]["skip_reason"], "missing_entry_candle")
        self.spot.write_text(self.spot.read_text().replace(ENTRY, MOD.build_ts(DAYS[0], "09:40")))
        self.assertEqual(self.run_rows()[0]["skip_reason"], "missing_spot_entry")
        self.args.days_before = 5
        self.assertEqual(self.run_rows()[0]["skip_reason"], "no_entry_day")

    def test_only_expiries_in_spot_calendar_and_selected_window(self):
        self.write_all()
        for name in ["2025-01-04", "2025-01-08", "2026-01-01", "not-a-date", DAYS[0]]:
            (self.options / name).mkdir()
        with self.spot.open("a") as fh:
            fh.write(f"{MOD.build_ts('2025-01-04', '09:45')},23025\n")
        self.args.end_date = "2026-12-31"
        self.assertEqual([r["expiry"] for r in self.run_rows()], [DAYS[-1]])

    def test_overlapping_cycle_is_still_traded(self):
        self.write_all()
        expiry2 = "2025-01-08"
        with self.spot.open("a") as fh:
            fh.write(f"{MOD.build_ts(expiry2, '09:45')},23025\n")
        for name in MOD.LEG_NAMES:
            self.write_leg(name, [(DAYS[1], "09:45", 10, 10), (expiry2, "15:15", 10, 10)], expiry2)
        self.args.end_date = expiry2
        self.args.holiday_fallback = False  # overlap accounting, not the entry shift
        rows = self.run_rows()
        self.assertEqual([r["status"] for r in rows], ["TRADED", "TRADED"])
        self.assertEqual(rows[1]["entry_date"], DAYS[1])
        path = self.root / "summary.md"
        MOD.write_summary(rows, path, self.args)
        self.assertIn("| Overlaps | 1 |", path.read_text())
        cagr, dd = MOD.performance(rows, self.args.capital)
        years = 8 / 365.25
        self.assertAlmostEqual(cagr, MOD.cagr_of(self.args.capital, sum(r["net_pnl"] for r in rows), years))
        self.assertAlmostEqual(dd, -sum(r["net_pnl"] for r in rows))

    def test_exit_costs_use_actual_date_across_stt_boundary(self):
        # Move the same five-session fixture across the April 2026 STT change.
        new_days = ["2026-03-27", "2026-03-30", "2026-03-31", "2026-04-01", "2026-04-02"]
        self.spot.write_text("timestamp,open\n" + "".join(
            f"{MOD.build_ts(day, '09:45')},23025\n" for day in new_days))
        expiry = new_days[-1]
        for name in MOD.LEG_NAMES:
            self.write_leg(name, [(new_days[0], "09:45", 10, 10), (expiry, "15:15", 10, 10)], expiry)
        self.args.start_date, self.args.end_date = expiry, expiry
        r = self.run_rows()[0]
        expected = sum(MOD.order_cost(r[f"{name}_{side}_fill"], r[f"{name}_qty"], sell, day)
                       for name in MOD.LEG_NAMES
                       for side, sell, day in [("entry", name == "sell", new_days[0]),
                                               ("exit", name != "sell", expiry)])
        self.assertAlmostEqual(r["costs"], expected)


if __name__ == "__main__":
    unittest.main()
