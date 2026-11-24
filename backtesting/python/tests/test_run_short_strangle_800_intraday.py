"""Run: python backtesting/python/tests/test_run_short_strangle_800_intraday.py"""
from __future__ import annotations

import csv
import importlib.util
import logging
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
MODULE_PATH = (Path(__file__).resolve().parents[1] / "short-strangle-800"
               / "run_short_strangle_800_intraday_2020_2026.py")
SPEC = importlib.util.spec_from_file_location("run_short_strangle_800_intraday", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
MOD = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MOD
SPEC.loader.exec_module(MOD)
DAY = "2025-01-02"
ENTRY = MOD.build_ts(DAY, "09:45")
EXIT = MOD.build_ts(DAY, "15:15")


def contract(bars):
    """bars: (hhmm, open, high, close), deliberately allow unsorted input."""
    rows = {}
    for hhmm, opening, high, close in bars:
        ts = MOD.build_ts(DAY, hhmm)
        rows[ts] = MOD.PriceRow(ts, opening, high, close)
    return MOD.ContractData(Path("synthetic.csv"), rows)


class LegTests(unittest.TestCase):
    def resolve(self, bars, **kwargs):
        return MOD.resolve_leg(contract(bars), 10, ENTRY, EXIT, **kwargs)

    def test_intrabar_stop_fills_at_stop_and_not_pre_trigger_open(self):
        leg = self.resolve([("10:00", 12, 25, 22), ("09:45", 10, 11, 10)])
        self.assertEqual((leg["exit_quote"], leg["exit_reason"]), (20, "sl"))
        self.assertEqual(leg["exit_ts"], MOD.build_ts(DAY, "10:00"))
        self.assertEqual(leg["gross"], (9.5 - 20.5) * 75)

    def test_gap_stop_fills_at_open(self):
        leg = self.resolve([("09:45", 10, 11, 10), ("10:00", 23, 30, 25)])
        self.assertEqual((leg["exit_quote"], leg["exit_reason"]), (23, "gap_sl"))

    def test_no_stop_exits_at_1515_open(self):
        leg = self.resolve([("09:45", 10, 11, 10), ("15:15", 6, 8, 7)])
        self.assertEqual((leg["exit_quote"], leg["exit_reason"]), (6, "day_close"))
        self.assertEqual(leg["exit_ts"], EXIT)

    def test_exit_minute_and_later_spikes_cannot_trigger_stop(self):
        for opening in (5, 30):
            with self.subTest(opening=opening):
                leg = self.resolve([("09:45", 10, 11, 10),
                                    ("15:15", opening, 100, 90), ("15:16", 100, 200, 150)])
                self.assertEqual(leg["exit_reason"], "day_close")
                self.assertEqual(leg["exit_quote"], opening)

    def test_entry_bar_is_scanned_but_earlier_bar_is_not(self):
        leg = self.resolve([("09:44", 50, 100, 60), ("09:45", 10, 20, 15)])
        self.assertEqual((leg["exit_ts"], leg["exit_reason"]), (ENTRY, "sl"))

    def test_missing_exit_uses_last_close_not_open_or_next_bar(self):
        leg = self.resolve([("09:45", 10, 11, 10), ("15:14", 8, 9, 7),
                            ("15:16", 40, 50, 45)])
        self.assertEqual((leg["exit_quote"], leg["exit_reason"]), (7, "last_bar_before_exit"))
        self.assertEqual(leg["exit_ts"], EXIT)

    def test_missing_exit_does_not_use_previous_day(self):
        data = contract([])
        ts = "2025-01-01T15:14:00+05:30"
        data.rows_by_timestamp[ts] = MOD.PriceRow(ts, 3, 4, 2)
        leg = MOD.resolve_leg(data, 10, ENTRY, EXIT)
        self.assertEqual((leg["exit_quote"], leg["exit_reason"]), (10, "missing_exit_bar"))

    def test_slippage_direction_and_sell_floor(self):
        leg = self.resolve([("15:15", 6, 8, 7)], slippage=0.5, qty=150)
        self.assertEqual((leg["entry_fill"], leg["exit_fill"]), (9.5, 6.5))
        self.assertEqual(leg["gross"], 450)
        tiny = MOD.resolve_leg(contract([]), 0.1, ENTRY, EXIT, slippage=0.5)
        self.assertEqual((tiny["entry_fill"], tiny["exit_fill"]), (0.05, 0.6))


class EntryTests(unittest.TestCase):
    def test_exact_entry_uses_open(self):
        data = contract([("09:44", 9, 10, 8), ("09:45", 10, 14, 13)])
        self.assertEqual(MOD.pick_entry(data, ENTRY), (10, 0, ""))

    def test_stale_entry_uses_latest_earlier_close(self):
        data = contract([("09:46", 99, 100, 99), ("09:40", 8, 10, 9),
                         ("09:44", 10, 12, 11)])
        self.assertEqual(MOD.pick_entry(data, ENTRY), (11, 1, ""))

    def test_never_uses_after_entry_pre_session_or_previous_day(self):
        data = contract([("09:14", 5, 6, 5), ("09:46", 9, 10, 9)])
        ts = "2025-01-01T15:00:00+05:30"
        data.rows_by_timestamp[ts] = MOD.PriceRow(ts, 5, 6, 5)
        self.assertEqual(MOD.pick_entry(data, ENTRY)[2], "missing_entry_candle")

    def test_empty_missing_and_zero_are_specific(self):
        for data, reason in [(None, "missing_contract_file"),
                             (contract([]), "missing_entry_candle"),
                             (contract([("09:45", 0, 1, 1)]), "zero_price"),
                             (contract([("09:44", 1, 1, 0)]), "zero_price")]:
            with self.subTest(reason=reason):
                self.assertEqual(MOD.pick_entry(data, ENTRY)[2], reason)


class ReferenceTests(unittest.TestCase):
    def test_lot_sizes_at_every_boundary(self):
        cases = [("2020-01-02", 75), ("2021-10-06", 75), ("2021-10-07", 50),
                 ("2024-04-25", 50), ("2024-04-26", 25), ("2024-11-21", 25),
                 ("2024-11-22", 75), ("2025-12-30", 75), ("2025-12-31", 65),
                 ("2026-01-06", 65)]
        for expiry, size in cases:
            self.assertEqual(MOD.lot_size(expiry), size)

    def test_rounding_including_halfway(self):
        for price, expected in [(23024, 23000), (23025, 23050), (23074, 23050), (23075, 23100)]:
            self.assertEqual(MOD.round_to_50(price), expected)

    def test_statutory_costs_and_stt_eras(self):
        for day, rate in [("2023-03-31", .0005), ("2023-04-01", .000625),
                          ("2024-10-01", .001), ("2026-04-01", .0015)]:
            self.assertEqual(MOD.stt_sell_rate(day), rate)
            turnover = 10 * 75
            common = 20 + turnover * (.0003503 + .000001)
            gst = .18 * common
            self.assertAlmostEqual(MOD.order_cost(10, 75, True, day), common + gst + turnover * rate)
            self.assertAlmostEqual(MOD.order_cost(10, 75, False, day), common + gst + turnover * .00003)

    def test_drawdown_includes_start_and_cagr_handles_wipeout(self):
        self.assertEqual(MOD.max_drawdown([-100, 50, -100])[0], 150)
        self.assertEqual(MOD.cagr_of(100, -200, 2), -100)
        self.assertAlmostEqual(MOD.cagr_of(100, 21, 2), 10)


class BacktestTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.spot = self.root / "spot.csv"
        self.spot.write_text("timestamp,open,high,low,close,volume\n"
                             f"{ENTRY},23025,24000,22000,23900,100\n", encoding="utf-8")
        self.options = self.root / "Options"
        (self.options / DAY).mkdir(parents=True)
        self.args = MOD.parse_args(["--spot-file", str(self.spot), "--options-dir", str(self.options),
                                    "--offset", "500", "--lots", "2", "--label", "test"])
        self.logger = logging.getLogger("test_short_strangle")

    def write_leg(self, side, bars):
        strike = 23550 if side == "CE" else 22550
        path = self.options / DAY / f"NIFTY_{strike}_{side}_{MOD.expiry_suffix(DAY)}.csv"
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["timestamp", "open", "high", "low", "close", "volume", "oi"])
            for hhmm, opening, high, close in bars:
                writer.writerow([MOD.build_ts(DAY, hhmm), opening, high, 0, close, 100, 1000])

    def run_rows(self):
        return MOD.run_backtest(self.args, self.logger)

    def test_independent_stops_strikes_sizing_costs_and_reports(self):
        self.write_leg("CE", [("09:45", 10, 11, 10), ("10:00", 12, 22, 20)])
        self.write_leg("PE", [("09:44", 11, 12, 10), ("15:15", 4, 100, 90)])
        rows = self.run_rows()
        row = rows[0]
        self.assertEqual((row["status"], row["atm"], row["ce_strike"], row["pe_strike"]),
                         ("TRADED", 23050, 23550, 22550))
        self.assertEqual((row["lot_size"], row["qty"], row["dte_trading"], row["dte_calendar"]), (75, 150, 0, 0))
        self.assertEqual((row["ce_exit_reason"], row["pe_exit_reason"], row["pe_stale_entry"]), ("sl", "day_close", 1))
        self.assertEqual(row["gross_pnl"], -900)
        expected = sum(MOD.order_cost(fill, 150, sell, DAY)
                       for fill, sell in [(9.5, True), (20.5, False), (9.5, True), (4.5, False)])
        self.assertAlmostEqual(row["costs"], expected)
        self.assertAlmostEqual(row["net_pnl"], -900 - expected)
        self.assertEqual(row["net_pnl"], row["cumulative_net"])
        output = self.root / "daywise.csv"
        summary = self.root / "summary.md"
        MOD.write_daywise_csv(rows, output)
        MOD.write_summary(rows, summary, self.args)
        with output.open(newline="") as fh:
            self.assertEqual(next(csv.DictReader(fh))["ce_exit_reason"], "sl")
        for text in ["## Rules", "## Overall", "## By year", "## By weekday", "## By dte_trading",
                     "## Top 10 worst days", "## Skip reason counts"]:
            self.assertIn(text, summary.read_text())

    def test_missing_strike_file_skips_whole_day(self):
        self.write_leg("CE", [("09:45", 10, 11, 10)])
        row = self.run_rows()[0]
        self.assertEqual((row["status"], row["skip_reason"]), ("SKIPPED", "missing_contract_file"))
        self.assertEqual((row["gross_pnl"], row["costs"], row["net_pnl"]), (0, 0, 0))
        MOD.write_summary([row], self.root / "summary.md", self.args)

    def test_header_only_contract_skips(self):
        self.write_leg("CE", [])
        self.write_leg("PE", [("09:45", 10, 11, 10)])
        self.assertEqual(self.run_rows()[0]["skip_reason"], "missing_entry_candle")

    def test_trading_dte_uses_full_spot_calendar_and_weekdays_only(self):
        # Move the expiry beyond the selected run window; Monday remains in DTE.
        (self.options / DAY).rename(self.options / "2025-01-06")
        with self.spot.open("a", encoding="utf-8") as fh:
            for day in ["2025-01-03", "2025-01-04", "2025-01-06"]:
                fh.write(f"{MOD.build_ts(day, '09:45')},23025,23025,23025,23025,100\n")
        self.args.end_date = DAY
        row = self.run_rows()[0]
        self.assertEqual((row["expiry"], row["dte_trading"], row["dte_calendar"]), ("2025-01-06", 2, 4))
        self.args.end_date = "2025-01-06"
        self.assertEqual([r["date"] for r in self.run_rows()], [DAY, "2025-01-03", "2025-01-06"])

    def test_missing_spot_entry_is_recorded(self):
        self.spot.write_text("timestamp,open\n" + MOD.build_ts(DAY, "09:40") + ",23000\n")
        self.assertEqual(self.run_rows()[0]["skip_reason"], "missing_spot_entry")


if __name__ == "__main__":
    unittest.main()
