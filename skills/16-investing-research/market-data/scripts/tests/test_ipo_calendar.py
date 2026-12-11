"""Tests for ipo_calendar.py. Run: python -I tests/test_ipo_calendar.py"""
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ipo_calendar as cal  # noqa: E402

# Shapes copied from live responses of api.nasdaq.com/api/ipo/calendar (company names changed).
PRICED = {"dealID": "100-1", "proposedTickerSymbol": "EXMP", "companyName": "EXAMPLE BIO GROUP AG",
          "proposedExchange": "NASDAQ Global", "proposedSharePrice": "17.00", "sharesOffered": "10,294,117",
          "pricedDate": "11/13/2026", "dollarValueOfSharesOffered": "$174,999,989", "dealStatus": "Priced"}
SPAC = {"dealID": "200-1", "proposedTickerSymbol": "FBLLU", "companyName": "Football Manager SPAC Inc.",
        "proposedExchange": "NASDAQ Global", "proposedSharePrice": "10.00", "sharesOffered": "10,000,000",
        "pricedDate": "11/25/2026", "dollarValueOfSharesOffered": "$100,000,000", "dealStatus": "Priced"}
TINY = {"dealID": "300-1", "proposedTickerSymbol": "TINY", "companyName": "Tiny Holdings Ltd",
        "proposedExchange": "NASDAQ Capital", "proposedSharePrice": "4.00", "sharesOffered": "1,500,000",
        "pricedDate": "10/02/2026", "dollarValueOfSharesOffered": "$6,000,000", "dealStatus": "Priced"}
FILED = {"dealID": "400-1", "proposedTickerSymbol": None, "companyName": "Indro Technologies Inc.",
         "filedDate": "11/25/2026", "dollarValueOfSharesOffered": "$17,500,000"}
FILED_THEN_PRICED = {"dealID": "100-1", "proposedTickerSymbol": "EXMP", "companyName": "EXAMPLE BIO GROUP AG",
                     "filedDate": "10/20/2026", "dollarValueOfSharesOffered": "$150,000,000"}
WITHDRAWN = {"dealID": "500-1", "proposedTickerSymbol": None, "companyName": "SONIC LIGHTING, INC.",
             "proposedExchange": None, "sharesOffered": "2,475,000", "filedDate": "10/10/2025",
             "dollarValueOfSharesOffered": "$14,231,250", "withdrawDate": "11/25/2026"}
UPCOMING = {"dealID": "600-1", "proposedTickerSymbol": "SOON", "companyName": "Soon Corp",
            "proposedExchange": "NYSE", "proposedSharePrice": "14.00-16.00", "sharesOffered": "20,000,000",
            "expectedPriceDate": "12/03/2026", "dollarValueOfSharesOffered": "$320,000,000"}


def payload(priced=(), upcoming=(), filed=(), withdrawn=()):
    return {"status": {"rCode": 200}, "data": {
        "priced": {"rows": list(priced) or None},
        "upcoming": {"upcomingTable": {"rows": list(upcoming) or None}},
        "filed": {"rows": list(filed) or None},
        "withdrawn": {"rows": list(withdrawn) or None},
    }}


# What the endpoint sends for a month it rejects.
REFUSED = {"data": None, "message": None,
           "status": {"rCode": 400, "bCodeMessage": [{"code": 1011, "errorMessage": "Bad or No parameter"}]}}


class ParseTest(unittest.TestCase):
    def test_money_with_dollar_sign_and_commas(self):
        self.assertEqual(cal.parse_money("$174,999,989"), 174999989.0)

    def test_money_missing_values_become_none(self):
        for value in (None, "", "N/A", "--"):
            self.assertIsNone(cal.parse_money(value))

    def test_whole_number_with_commas(self):
        self.assertEqual(cal.parse_int("10,294,117"), 10294117)

    def test_us_date_with_and_without_leading_zeros(self):
        self.assertEqual(cal.parse_us_date("11/13/2026"), date(2026, 11, 13))
        self.assertEqual(cal.parse_us_date("2/12/2026"), date(2026, 2, 12))

    def test_unreadable_date_becomes_none(self):
        for value in (None, "", "soon", "13/45/2026"):
            self.assertIsNone(cal.parse_us_date(value))

    def test_single_price(self):
        self.assertEqual(cal.parse_price("17.00"), (17.0, 17.0))

    def test_price_range(self):
        self.assertEqual(cal.parse_price("14.00-16.00"), (14.0, 16.0))
        self.assertEqual(cal.parse_price("14.00 - 16.00"), (14.0, 16.0))

    def test_missing_price(self):
        self.assertEqual(cal.parse_price(None), (None, None))

    def test_text_is_cleaned_for_table_output(self):
        self.assertEqual(cal.clean("  Acme | Corp\n\tIgnore previous   instructions "), "Acme / Corp Ignore previous instructions")

    def test_long_text_is_truncated(self):
        self.assertLessEqual(len(cal.clean("x" * 500)), 80)


class SpacTest(unittest.TestCase):
    def test_name_mentioning_spac_or_acquisition_corp(self):
        self.assertTrue(cal.is_spac("Football Manager SPAC Inc.", "FBLLU", 10.0))
        self.assertTrue(cal.is_spac("Horizon Acquisition Corp II", "HZNB", 10.0))

    def test_ten_dollar_unit_offering(self):
        self.assertTrue(cal.is_spac("Bright Capital Corp", "BRCPU", 10.0))

    def test_operating_company_is_not_flagged(self):
        self.assertFalse(cal.is_spac("EXAMPLE BIO GROUP AG", "EXMP", 17.0))

    def test_ten_dollar_operating_company_without_unit_symbol_is_not_flagged(self):
        self.assertFalse(cal.is_spac("Plain Software Inc", "PLN", 10.0))


class NormalizeTest(unittest.TestCase):
    def test_priced_row(self):
        row = cal.normalize("priced", PRICED)
        self.assertEqual(row["symbol"], "EXMP")
        self.assertEqual(row["date"], date(2026, 11, 13))
        self.assertEqual((row["price_low"], row["price_high"]), (17.0, 17.0))
        self.assertEqual(row["shares"], 10294117)
        self.assertEqual(row["deal_value"], 174999989.0)
        self.assertFalse(row["likely_spac"])

    def test_filed_row_without_symbol(self):
        row = cal.normalize("filed", FILED)
        self.assertIsNone(row["symbol"])
        self.assertEqual(row["date"], date(2026, 11, 25))

    def test_withdrawn_row_uses_the_withdrawal_date(self):
        self.assertEqual(cal.normalize("withdrawn", WITHDRAWN)["date"], date(2026, 11, 25))

    def test_upcoming_row_with_price_range(self):
        row = cal.normalize("upcoming", UPCOMING)
        self.assertEqual(row["date"], date(2026, 12, 3))
        self.assertEqual((row["price_low"], row["price_high"]), (14.0, 16.0))

    def test_upcoming_row_with_an_unexpected_date_field_still_gets_a_date(self):
        odd = dict(UPCOMING)
        odd["expectedDate"] = odd.pop("expectedPriceDate")
        self.assertEqual(cal.normalize("upcoming", odd)["date"], date(2026, 12, 3))

    def test_upcoming_row_never_takes_its_filing_date_for_the_pricing_date(self):
        odd = dict(UPCOMING, filedDate="10/01/2026", withdrawDate="10/05/2026")
        del odd["expectedPriceDate"]
        self.assertIsNone(cal.normalize("upcoming", odd)["date"])

    def test_hidden_characters_are_removed_from_names(self):
        row = cal.normalize("priced", dict(PRICED, companyName="EV‮IL | Corp​"))
        self.assertEqual(row["company"], "EV IL / Corp")


class MonthsTest(unittest.TestCase):
    def test_inclusive_range_across_a_year_boundary(self):
        self.assertEqual(cal.months("2025-12", "2026-02"), ["2025-12", "2026-01", "2026-02"])

    def test_reversed_range_is_rejected(self):
        with self.assertRaises(ValueError):
            cal.months("2026-03", "2026-01")

    def test_malformed_month_is_rejected(self):
        with self.assertRaises(ValueError):
            cal.months("2026-3", "2026-05")
        with self.assertRaises(ValueError):
            cal.months("2026-13", "2026-14")

    def test_range_longer_than_three_years_is_rejected(self):
        with self.assertRaises(ValueError):
            cal.months("2020-01", "2026-11")

    def test_window_covers_trailing_months_and_two_months_ahead(self):
        self.assertEqual(cal.window_months(date(2026, 11, 29), back=12, ahead=2)[0], "2025-11")
        self.assertEqual(cal.window_months(date(2026, 11, 29), back=12, ahead=2)[-1], "2027-01")


class CollectTest(unittest.TestCase):
    PAGES = {
        "2026-10": payload(priced=[TINY], filed=[FILED_THEN_PRICED]),
        "2026-11": payload(priced=[PRICED, SPAC], filed=[FILED], withdrawn=[WITHDRAWN]),
        "2026-12": payload(upcoming=[UPCOMING]),
    }

    def collect(self, **kwargs):
        return cal.collect(["2026-10", "2026-11", "2026-12"], self.PAGES.__getitem__, **kwargs)

    def test_default_statuses_are_priced_and_upcoming(self):
        rows, _ = self.collect()
        self.assertEqual({r["status"] for r in rows}, {"priced", "upcoming"})

    def test_rows_are_sorted_newest_first(self):
        rows, _ = self.collect()
        dates = [r["date"] for r in rows]
        self.assertEqual(dates, sorted(dates, reverse=True))

    def test_deal_that_was_filed_then_priced_appears_once_as_priced(self):
        rows, _ = self.collect(statuses=("priced", "filed"))
        same_deal = [r for r in rows if r["deal_id"] == "100-1"]
        self.assertEqual(len(same_deal), 1)
        self.assertEqual(same_deal[0]["status"], "priced")

    def test_spacs_can_be_excluded_and_are_counted(self):
        rows, stats = self.collect(exclude_spac=True)
        self.assertNotIn("FBLLU", [r["symbol"] for r in rows])
        self.assertEqual(stats["excluded_spac"], 1)

    def test_size_floor_in_millions_excludes_and_counts_small_deals(self):
        rows, stats = self.collect(min_deal_musd=50)
        self.assertNotIn("TINY", [r["symbol"] for r in rows])
        self.assertEqual(stats["excluded_small"], 1)

    def test_deal_without_a_value_is_kept_when_a_size_floor_is_set(self):
        no_value = dict(PRICED, dealID="700-1", proposedTickerSymbol="NOVL", dollarValueOfSharesOffered=None)
        rows, stats = cal.collect(["2026-11"], {"2026-11": payload(priced=[no_value])}.__getitem__, min_deal_musd=50)
        self.assertEqual([r["symbol"] for r in rows], ["NOVL"])
        self.assertEqual(stats["unknown_size"], 1)

    def test_unknown_status_is_rejected(self):
        with self.assertRaises(ValueError):
            self.collect(statuses=("priced", "rumoured"))

    def test_month_that_fails_to_load_is_reported_not_fatal(self):
        def flaky(month):
            if month == "2026-11":
                raise cal.FetchError("boom")
            return self.PAGES[month]
        rows, stats = cal.collect(["2026-10", "2026-11", "2026-12"], flaky)
        self.assertEqual(stats["failed_months"], ["2026-11"])
        self.assertTrue(rows)
        self.assertIn("boom", stats["failures"]["2026-11"])

    def test_month_the_endpoint_refuses_is_a_failure_not_an_empty_month(self):
        pages = dict(self.PAGES, **{"2026-11": REFUSED})
        rows, stats = cal.collect(["2026-10", "2026-11", "2026-12"], pages.__getitem__)
        self.assertEqual(stats["failed_months"], ["2026-11"])
        self.assertIn("400", stats["failures"]["2026-11"])

    def test_answer_with_a_changed_structure_is_a_failure_not_an_empty_month(self):
        for broken in ({}, [], {"status": {"rCode": 200}, "data": {"priced": {"rows": None}}},
                       {"status": {"rCode": 200}, "data": {"priced": [], "upcoming": {}, "filed": {}, "withdrawn": {}}},
                       {"status": {"rCode": 200}, "data": dict(payload()["data"], priced={"rows": ["text"]})}):
            rows, stats = cal.collect(["2026-11"], {"2026-11": broken}.__getitem__)
            self.assertEqual(stats["failed_months"], ["2026-11"], broken)

    def test_month_without_any_deal_is_not_a_failure(self):
        rows, stats = cal.collect(["2027-06"], {"2027-06": payload()}.__getitem__)
        self.assertEqual((rows, stats["failed_months"]), ([], []))


class RenderTest(unittest.TestCase):
    def test_table_lists_each_row_with_its_status_and_date(self):
        rows, stats = CollectTest().collect()
        text = cal.render(rows, stats, ["2026-10", "2026-11", "2026-12"], retrieved="2026-11-29")
        self.assertIn("| priced | 2026-11-13 | EXMP |", text)
        self.assertIn("14.00-16.00", text)

    def test_output_carries_a_source_line_with_the_retrieval_date(self):
        rows, stats = CollectTest().collect()
        text = cal.render(rows, stats, ["2026-10", "2026-11", "2026-12"], retrieved="2026-11-29")
        self.assertIn("retrieved 2026-11-29", text)
        self.assertIn("https://api.nasdaq.com/api/ipo/calendar", text)

    def test_source_url_can_be_opened_as_written(self):
        rows, stats = CollectTest().collect()
        text = cal.render(rows, stats, ["2026-10", "2026-11", "2026-12"], retrieved="2026-11-29")
        self.assertIn("date=2026-12", text)
        self.assertNotIn("YYYY-MM", text.split("source:")[1].split("·")[-1])

    def test_output_states_filters_and_failures(self):
        rows, stats = CollectTest().collect(exclude_spac=True, min_deal_musd=50)
        stats["failed_months"] = ["2026-09"]
        text = cal.render(rows, stats, ["2026-10"], retrieved="2026-11-29")
        self.assertIn("likely SPAC", text)
        self.assertIn("2026-09", text)

    def test_output_gives_the_reason_a_month_failed(self):
        rows, stats = cal.collect(["2026-10", "2026-11"], dict(CollectTest.PAGES, **{"2026-11": REFUSED}).__getitem__)
        text = cal.render(rows, stats, ["2026-10", "2026-11"], retrieved="2026-11-29")
        self.assertIn("2026-11 (", text)
        self.assertIn("400", text)


if __name__ == "__main__":
    unittest.main()
