"""Tests for lockup.py. Run: python -I tests/test_lockup.py"""
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lockup  # noqa: E402


class EasterTest(unittest.TestCase):
    def test_easter_sunday_for_known_years(self):
        self.assertEqual(lockup.easter(2025), date(2025, 4, 20))
        self.assertEqual(lockup.easter(2026), date(2026, 4, 5))
        self.assertEqual(lockup.easter(2027), date(2027, 3, 28))


class NyseHolidayTest(unittest.TestCase):
    def test_2026_holiday_list_matches_exchange_calendar(self):
        expected = [
            date(2026, 1, 1), date(2026, 1, 19), date(2026, 2, 16), date(2026, 4, 3),
            date(2026, 5, 25), date(2026, 6, 19), date(2026, 7, 3), date(2026, 9, 7),
            date(2026, 11, 26), date(2026, 12, 25),
        ]
        self.assertEqual(sorted(lockup.nyse_holidays(2026)), expected)

    def test_2025_holiday_list_matches_exchange_calendar(self):
        expected = [
            date(2025, 1, 1), date(2025, 1, 20), date(2025, 2, 17), date(2025, 4, 18),
            date(2025, 5, 26), date(2025, 6, 19), date(2025, 7, 4), date(2025, 9, 1),
            date(2025, 11, 27), date(2025, 12, 25),
        ]
        self.assertEqual(sorted(lockup.nyse_holidays(2025)), expected)

    def test_new_year_on_saturday_is_not_observed_on_the_friday_before(self):
        # 1 Jan 2022 was a Saturday; the exchange traded on Fri 31 Dec 2021.
        self.assertNotIn(date(2021, 12, 31), lockup.nyse_holidays(2021))
        self.assertNotIn(date(2021, 12, 31), lockup.nyse_holidays(2022))
        self.assertNotIn(date(2022, 1, 1), lockup.nyse_holidays(2022))

    def test_new_year_on_sunday_is_observed_on_monday(self):
        self.assertIn(date(2023, 1, 2), lockup.nyse_holidays(2023))

    def test_sunday_independence_day_moves_to_monday(self):
        self.assertIn(date(2027, 7, 5), lockup.nyse_holidays(2027))

    def test_saturday_christmas_moves_to_friday(self):
        self.assertIn(date(2027, 12, 24), lockup.nyse_holidays(2027))

    def test_saturday_juneteenth_moves_to_friday(self):
        self.assertIn(date(2027, 6, 18), lockup.nyse_holidays(2027))


class TradingDayTest(unittest.TestCase):
    def test_weekend_is_not_a_trading_day(self):
        self.assertFalse(lockup.is_trading_day(date(2026, 11, 28)))  # Saturday
        self.assertFalse(lockup.is_trading_day(date(2026, 11, 29)))  # Sunday

    def test_holiday_is_not_a_trading_day(self):
        self.assertFalse(lockup.is_trading_day(date(2026, 11, 26)))  # Thanksgiving

    def test_plain_weekday_is_a_trading_day(self):
        self.assertTrue(lockup.is_trading_day(date(2026, 11, 30)))  # Monday

    def test_next_trading_day_returns_same_day_when_market_is_open(self):
        self.assertEqual(lockup.next_trading_day(date(2026, 7, 6)), date(2026, 7, 6))

    def test_next_trading_day_skips_holiday_and_weekend(self):
        # Fri 3 Jul 2026 is the observed Independence Day closure.
        self.assertEqual(lockup.next_trading_day(date(2026, 7, 3)), date(2026, 7, 6))


class AddMonthsTest(unittest.TestCase):
    def test_add_six_months_keeps_day_of_month(self):
        self.assertEqual(lockup.add_months(date(2026, 3, 15), 6), date(2026, 9, 15))

    def test_add_months_clamps_to_month_end(self):
        self.assertEqual(lockup.add_months(date(2026, 8, 31), 6), date(2027, 2, 28))

    def test_add_months_crosses_year_boundary(self):
        self.assertEqual(lockup.add_months(date(2026, 11, 30), 3), date(2027, 2, 28))


class KeyDatesTest(unittest.TestCase):
    def test_180_day_lockup_runs_through_day_180(self):
        k = lockup.key_dates(date(2026, 6, 10))
        self.assertEqual(k["lockup_period_end"], date(2026, 12, 7))

    def test_first_sale_day_is_the_trading_day_after_the_period_ends(self):
        k = lockup.key_dates(date(2026, 6, 10))
        self.assertEqual(k["lockup_first_sale_day"], date(2026, 12, 8))

    def test_first_sale_day_skips_a_holiday_weekend(self):
        # 4 Jan 2026 + 180 days = Fri 3 Jul 2026 (market closed), so first sale Mon 6 Jul.
        k = lockup.key_dates(date(2026, 1, 4))
        self.assertEqual(k["lockup_period_end"], date(2026, 7, 3))
        self.assertEqual(k["lockup_first_sale_day"], date(2026, 7, 6))

    def test_custom_lockup_length(self):
        k = lockup.key_dates(date(2026, 6, 10), lock_days=90)
        self.assertEqual(k["lockup_period_end"], date(2026, 9, 8))

    def test_month_based_lockup_for_hong_kong_style_terms(self):
        k = lockup.key_dates(date(2026, 3, 15), lock_months=6)
        self.assertEqual(k["lockup_period_end"], date(2026, 9, 15))

    def test_quiet_period_dates_for_each_requested_length(self):
        k = lockup.key_dates(date(2026, 6, 10), quiet_days=(10, 25))
        # 10 days after 10 Jun = 20 Jun (Sat); research can appear from the next session.
        self.assertEqual(k["quiet"][10]["period_end"], date(2026, 6, 20))
        self.assertEqual(k["quiet"][10]["first_research_day"], date(2026, 6, 22))
        # 25 days after 10 Jun = 5 Jul (Sun); next session is Mon 6 Jul.
        self.assertEqual(k["quiet"][25]["period_end"], date(2026, 7, 5))
        self.assertEqual(k["quiet"][25]["first_research_day"], date(2026, 7, 6))

    def test_days_until_first_sale_day_counts_from_today(self):
        k = lockup.key_dates(date(2026, 6, 10), today=date(2026, 11, 29))
        self.assertEqual(k["days_to_first_sale_day"], 9)

    def test_days_until_is_negative_once_the_lockup_has_passed(self):
        k = lockup.key_dates(date(2026, 1, 4), today=date(2026, 11, 29))
        self.assertLess(k["days_to_first_sale_day"], 0)

    def test_rejects_both_days_and_months(self):
        with self.assertRaises(ValueError):
            lockup.key_dates(date(2026, 6, 10), lock_days=180, lock_months=6)

    def test_rejects_non_positive_lockup_length(self):
        with self.assertRaises(ValueError):
            lockup.key_dates(date(2026, 6, 10), lock_days=0)

    def test_anchor_year_outside_the_calendar_this_script_models_is_rejected(self):
        # A year like 9999 or 0206 is a typing slip; without the check it ends in an overflow.
        for anchor in (date(9999, 6, 10), date(206, 11, 12), date(1989, 12, 31)):
            with self.assertRaises(ValueError):
                lockup.key_dates(anchor, lock_days=180)
            with self.assertRaises(ValueError):
                lockup.key_dates(anchor, lock_months=120)

    def test_reference_date_outside_that_range_is_rejected_too(self):
        with self.assertRaises(ValueError):
            lockup.key_dates(date(2026, 6, 10), today=date(9999, 1, 1))


class CommandLineTest(unittest.TestCase):
    def run_main(self, *args):
        import contextlib
        import io
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            code = lockup.main(list(args))
        return code, err.getvalue()

    def test_far_future_anchor_is_a_plain_error(self):
        code, err = self.run_main("--anchor", "9999-06-10", "--days", "3650")
        self.assertEqual(code, 2)
        self.assertNotIn("Traceback", err)

    def test_quiet_list_that_is_not_numbers_is_a_plain_error(self):
        code, _ = self.run_main("--anchor", "2026-06-10", "--quiet", "ten")
        self.assertEqual(code, 2)

    def test_unexpected_failure_is_one_line_and_exit_code_3(self):
        original = lockup.key_dates
        lockup.key_dates = lambda *args, **kwargs: 1 / 0
        try:
            code, err = self.run_main("--anchor", "2026-06-10")
        finally:
            lockup.key_dates = original
        self.assertEqual(code, 3)
        self.assertNotIn("Traceback", err)


class ParseDateTest(unittest.TestCase):
    def test_parses_iso_date(self):
        self.assertEqual(lockup.parse_date("2026-06-10"), date(2026, 6, 10))

    def test_rejects_ambiguous_slash_date(self):
        with self.assertRaises(ValueError):
            lockup.parse_date("06/10/2026")


if __name__ == "__main__":
    unittest.main()
