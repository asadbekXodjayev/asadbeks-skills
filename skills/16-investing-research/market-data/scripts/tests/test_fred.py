"""Tests for fred.py. Run: python -I tests/test_fred.py"""
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fred  # noqa: E402

CSV = """observation_date,DGS10
2025-11-26,4.00
2026-08-26,4.90
2026-10-26,5.10
2026-11-23,5.20
2026-11-24,.
2026-11-25,
2026-11-26,5.30
"""


class ParseTest(unittest.TestCase):
    def setUp(self):
        self.rows = fred.parse_csv(CSV)

    def test_missing_observations_are_skipped(self):
        self.assertEqual(len(self.rows), 5)

    def test_rows_are_dates_and_numbers(self):
        self.assertEqual(self.rows[-1], (date(2026, 11, 26), 5.30))

    def test_html_instead_of_csv_raises(self):
        with self.assertRaises(fred.FetchError):
            fred.parse_csv("<!DOCTYPE html><html><body>blocked</body></html>")

    def test_broken_csv_raises_a_fetch_error_not_a_parser_error(self):
        with self.assertRaises(fred.FetchError):
            fred.parse_csv("observation_date,X\n2026-01-01," + "1" * 200000)

    def test_values_that_are_not_finite_numbers_are_skipped(self):
        rows = fred.parse_csv("observation_date,X\n2026-01-01,nan\n2026-01-02,inf\n2026-01-03,5\n")
        self.assertEqual(rows, [(date(2026, 1, 3), 5.0)])

    def test_default_window_reaches_past_a_year_for_series_that_lag(self):
        # A monthly series can be two months behind; its 12-month comparison still needs a year before that.
        since = date.fromisoformat(fred.default_since(date(2026, 11, 29)))
        self.assertGreaterEqual((date(2026, 11, 29) - since).days, 365 + 60 + fred.TOLERANCE_DAYS + 31)

    def test_failure_row_is_table_safe(self):
        row = fred.failure_row("DGS10", "bad | text‮ here")
        self.assertEqual(row.count("|"), 9)
        self.assertNotIn("‮", row)

    def test_page_or_empty_table_is_refused_before_it_can_be_cached(self):
        for body in (b"<!DOCTYPE html><html><body>blocked</body></html>", b"observation_date,X\n", b"", "observation_date,X\n2026-01-01,.\n"):
            with self.assertRaises(fred.FetchError, msg=body):
                fred.check_csv(body)
        fred.check_csv(CSV.encode("utf-8"))

    def test_series_id_validation(self):
        self.assertEqual(fred.norm_series(" dgs10 "), "DGS10")
        for bad in ("", "DGS 10", "DGS10&x=1", "A" * 40):
            with self.assertRaises(ValueError):
                fred.norm_series(bad)


class SummaryTest(unittest.TestCase):
    def setUp(self):
        self.summary = fred.summarize(fred.parse_csv(CSV))

    def test_latest_value_and_date(self):
        self.assertEqual((self.summary["latest"], self.summary["date"]), (5.30, date(2026, 11, 26)))

    def test_earlier_values_use_the_last_observation_on_or_before_the_target_date(self):
        self.assertEqual(self.summary["ago"]["1m"], 5.10)
        self.assertEqual(self.summary["ago"]["3m"], 4.90)
        self.assertEqual(self.summary["ago"]["12m"], 4.00)

    def test_missing_history_gives_none(self):
        short = fred.summarize(fred.parse_csv("observation_date,X\n2026-11-26,1.0\n"))
        self.assertIsNone(short["ago"]["12m"])

    def test_empty_series_is_rejected(self):
        with self.assertRaises(ValueError):
            fred.summarize([])


class RenderTest(unittest.TestCase):
    def test_rate_series_shows_change_in_percentage_points(self):
        row = fred.render_row("DGS10", fred.summarize(fred.parse_csv(CSV)))
        self.assertIn("+1.30 pp", row)

    def test_volatility_index_shows_change_in_points_not_percentage_points(self):
        rows = [(date(2025, 11, 26), 17.19), (date(2026, 11, 26), 26.80)]
        row = fred.render_row("VIXCLS", fred.summarize(rows))
        self.assertIn("+9.61 pts", row)
        self.assertNotIn(" pp", row)

    def test_index_series_shows_percent_change(self):
        rows = [(date(2025, 11, 26), 20000.0), (date(2026, 11, 26), 23000.0)]
        self.assertIn("+15.0%", fred.render_row("NASDAQCOM", fred.summarize(rows)))

    def test_preset_contains_rates_volatility_and_credit(self):
        for series in ("DGS10", "VIXCLS", "BAMLH0A0HYM2"):
            self.assertIn(series, fred.PRESETS["ipo-window"])

    def test_every_preset_series_has_a_plain_label(self):
        for series in fred.PRESETS["ipo-window"]:
            self.assertIn(series, fred.LABELS)


if __name__ == "__main__":
    unittest.main()
