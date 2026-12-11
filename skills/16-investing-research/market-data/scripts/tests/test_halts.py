"""Tests for halts.py. Run: python -I tests/test_halts.py"""
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import halts  # noqa: E402

RSS = """<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0" xmlns:ndaq="http://www.nasdaqtrader.com/"><channel><title>NASDAQTrader.com</title>
<item><title>CHAI</title><pubDate>Fri, 27 Nov 2026 05:00:00 GMT</pubDate>
<ndaq:HaltDate>11/27/2026</ndaq:HaltDate><ndaq:HaltTime>16:50:00.000</ndaq:HaltTime>
<ndaq:IssueSymbol>CHAI</ndaq:IssueSymbol><ndaq:IssueName>Core AI | Hldgs Cmn</ndaq:IssueName>
<ndaq:Market>NASDAQ</ndaq:Market><ndaq:ReasonCode>T12</ndaq:ReasonCode><ndaq:PauseThresholdPrice />
<ndaq:ResumptionDate /><ndaq:ResumptionQuoteTime /><ndaq:ResumptionTradeTime />
<description><![CDATA[<table><tr><td>ignored</td></tr></table>]]></description></item>
<item><title>TINY</title><ndaq:HaltDate>11/27/2026</ndaq:HaltDate><ndaq:HaltTime>09:45:10.000</ndaq:HaltTime>
<ndaq:IssueSymbol>TINY</ndaq:IssueSymbol><ndaq:IssueName>Tiny Holdings</ndaq:IssueName>
<ndaq:Market>NASDAQ</ndaq:Market><ndaq:ReasonCode>LUDP</ndaq:ReasonCode>
<ndaq:ResumptionDate>11/27/2026</ndaq:ResumptionDate><ndaq:ResumptionQuoteTime>09:45:10</ndaq:ResumptionQuoteTime>
<ndaq:ResumptionTradeTime>09:50:10</ndaq:ResumptionTradeTime></item>
<item><title>TINY</title><ndaq:HaltDate>11/27/2026</ndaq:HaltDate><ndaq:HaltTime>10:02:00.000</ndaq:HaltTime>
<ndaq:IssueSymbol>TINY</ndaq:IssueSymbol><ndaq:IssueName>Tiny Holdings</ndaq:IssueName>
<ndaq:Market>NASDAQ</ndaq:Market><ndaq:ReasonCode>LUDP</ndaq:ReasonCode></item>
</channel></rss>"""


class ParseTest(unittest.TestCase):
    def setUp(self):
        self.rows = halts.parse_halts(RSS)

    def test_every_item_becomes_a_row(self):
        self.assertEqual(len(self.rows), 3)

    def test_row_fields(self):
        row = self.rows[0]
        self.assertEqual((row["date"], row["time"], row["symbol"], row["code"]), ("2026-11-27", "16:50:00", "CHAI", "T12"))
        self.assertEqual(row["name"], "Core AI / Hldgs Cmn")
        self.assertIsNone(row["resumed"])

    def test_resumption_is_combined_into_one_field(self):
        self.assertEqual(self.rows[1]["resumed"], "2026-11-27 09:50:10")

    def test_document_with_entity_declarations_is_refused(self):
        with self.assertRaises(halts.FetchError):
            halts.parse_halts('<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "b">]><rss><item/></rss>')

    def test_feed_without_items_means_no_halts(self):
        # Market holidays return an empty or item-less feed.
        self.assertEqual(halts.parse_halts(""), [])
        self.assertEqual(halts.parse_halts("<rss><channel><title>x</title></channel></rss>"), [])


DATED_FEED = """﻿<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0" xmlns:ndaq="http://www.nasdaqtrader.com/"><channel><ndaq:numItems>1</ndaq:numItems>
<item><title>EXMP</title><ndaq:HaltDate>11/25/2026</ndaq:HaltDate><ndaq:HaltTime>19:50:00</ndaq:HaltTime>
<ndaq:IssueSymbol>EXMP</ndaq:IssueSymbol><ndaq:IssueName>Example Corp</ndaq:IssueName>
<ndaq:Mkt>Q</ndaq:Mkt><ndaq:ReasonCode>T12</ndaq:ReasonCode></item></channel></rss>"""


class DatedFeedTest(unittest.TestCase):
    def test_market_code_of_the_dated_feed_is_read(self):
        self.assertEqual(halts.parse_halts(DATED_FEED)[0]["market"], "Nasdaq")

    def test_feed_that_starts_with_a_byte_order_mark_is_parsed(self):
        self.assertEqual(halts.parse_halts(DATED_FEED)[0]["code"], "T12")

    def test_unknown_market_code_is_shown_as_it_is(self):
        self.assertEqual(halts.parse_halts(DATED_FEED.replace("<ndaq:Mkt>Q<", "<ndaq:Mkt>X<"))[0]["market"], "X")


class FeedCheckTest(unittest.TestCase):
    """A page that is not the feed must be refused before it is cached as 'no halts'."""

    def test_block_page_is_refused(self):
        with self.assertRaises(halts.FetchError):
            halts.check_feed(b"<html><body>Access Denied</body></html>")

    def test_empty_body_is_refused(self):
        with self.assertRaises(halts.FetchError):
            halts.check_feed(b"")

    def test_feed_without_items_is_accepted(self):
        halts.check_feed('﻿<?xml version="1.0"?><rss version="2.0"><channel><title>x</title></channel></rss>'.encode())


class FinalityTest(unittest.TestCase):
    """A day's feed read before the US evening ended can miss later halts, so it is not kept."""

    def setUp(self):
        from datetime import datetime, timezone
        self.at = lambda *parts: datetime(*parts, tzinfo=timezone.utc)

    def test_day_is_not_final_during_its_own_us_evening(self):
        self.assertFalse(halts.is_final(date(2026, 11, 25), self.at(2026, 11, 25, 20, 0)))
        self.assertFalse(halts.is_final(date(2026, 11, 25), self.at(2026, 11, 26, 5, 59)))

    def test_day_is_final_from_six_utc_the_next_morning(self):
        self.assertTrue(halts.is_final(date(2026, 11, 25), self.at(2026, 11, 26, 6, 0)))

    def test_open_day_gets_a_short_provisional_cache(self):
        self.assertEqual(halts.cache_plan(date(2026, 11, 25), self.at(2026, 11, 25, 19, 30)), (600, "open"))

    def test_finished_day_gets_a_long_cache_under_a_separate_tag(self):
        ttl, tag = halts.cache_plan(date(2026, 11, 20), self.at(2026, 11, 25, 19, 30))
        self.assertGreaterEqual(ttl, 7 * 24 * 3600)
        self.assertTrue(tag.startswith("closed"))
        self.assertNotEqual(tag, "closed")      # copies saved before resumptions were checked must not be served


class SettledDayTest(unittest.TestCase):
    """The feed adds a halt's resumption later: a page whose halts have not all resumed is not final."""

    def test_day_with_an_unresumed_halt_is_not_settled(self):
        self.assertFalse(halts.day_is_settled(halts.parse_halts(RSS)))      # CHAI's T12 has no resumption yet

    def test_day_whose_halts_all_resumed_is_settled(self):
        rows = [row for row in halts.parse_halts(RSS) if row["resumed"]]
        self.assertEqual(len(rows), 1)
        self.assertTrue(halts.day_is_settled(rows))

    def test_administrative_rows_need_no_resumption(self):
        rows = [row for row in halts.parse_halts(RSS.replace("T12", "R2")) if row["symbol"] == "CHAI"]
        self.assertEqual((len(rows), rows[0]["code"], rows[0]["resumed"]), (1, "R2", None))
        self.assertTrue(halts.day_is_settled(rows))

    def test_day_without_any_halt_is_settled(self):
        self.assertTrue(halts.day_is_settled([]))

    def test_copy_lifetime_is_long_only_for_a_settled_or_old_day(self):
        today = date(2026, 11, 29)
        unsettled = halts.parse_halts(RSS)
        settled = [row for row in unsettled if row["resumed"]]
        self.assertEqual(halts.copy_lifetime(date(2026, 11, 20), today, settled), halts.CLOSED_TTL)
        self.assertEqual(halts.copy_lifetime(date(2026, 11, 20), today, unsettled), halts.UNSETTLED_TTL)
        long_ago = today - timedelta(days=halts.SETTLE_DAYS + 1)
        self.assertEqual(halts.copy_lifetime(long_ago, today, unsettled), halts.CLOSED_TTL)

    def test_unsettled_copies_live_for_minutes_not_days(self):
        self.assertLessEqual(halts.UNSETTLED_TTL, 3600)
        self.assertGreaterEqual(halts.UNSETTLED_TTL, 300)


class EmptyWindowTest(unittest.TestCase):
    def test_a_window_without_a_weekday_is_a_plain_error(self):
        with self.assertRaises(ValueError):
            halts.require_days([])
        halts.require_days([date(2026, 11, 27)])

    def test_zero_or_one_day_back_from_a_weekend_has_no_weekday_to_read(self):
        sunday = date(2026, 11, 29)
        self.assertEqual(halts.weekdays(sunday, 0), [])
        self.assertEqual(halts.weekdays(sunday, 1), [])          # Saturday and Sunday
        self.assertEqual(halts.weekdays(sunday, 2), [date(2026, 11, 27)])


class CodeTest(unittest.TestCase):
    def test_regulatory_codes_are_classed_as_regulatory(self):
        for code in ("T12", "H10", "H11", "H4", "H9"):
            self.assertEqual(halts.classify(code), "regulatory")

    def test_volatility_pauses_are_classed_as_volatility(self):
        for code in ("LUDP", "LUDS", "M", "T5", "T7"):
            self.assertEqual(halts.classify(code), "volatility")

    def test_news_codes_are_classed_as_news(self):
        for code in ("T1", "T2", "T3"):
            self.assertEqual(halts.classify(code), "news")

    def test_unknown_code_is_classed_as_other(self):
        self.assertEqual(halts.classify("ZZ9"), "other")
        self.assertEqual(halts.meaning("ZZ9"), "not in the code list")

    def test_meaning_of_the_information_request_halt(self):
        self.assertIn("Additional Information Requested", halts.meaning("T12"))


class SummaryTest(unittest.TestCase):
    def setUp(self):
        self.rows = halts.parse_halts(RSS)

    def test_counts_by_class_for_one_symbol(self):
        s = halts.summarize(self.rows, "tiny")
        self.assertEqual((s["total"], s["by_class"]), (2, {"volatility": 2}))
        self.assertEqual(s["max_volatility_pauses_in_a_day"], 2)
        self.assertFalse(s["regulatory"])

    def test_regulatory_halt_is_listed_for_the_symbol(self):
        s = halts.summarize(self.rows, "CHAI")
        self.assertEqual([r["code"] for r in s["regulatory"]], ["T12"])

    def test_symbol_without_halts(self):
        self.assertEqual(halts.summarize(self.rows, "NONE")["total"], 0)


class DateTest(unittest.TestCase):
    def test_feed_url_uses_month_day_year(self):
        self.assertTrue(halts.feed_url(date(2026, 11, 20)).endswith("haltdate=11202026"))

    def test_weekdays_in_a_window_skip_weekends(self):
        days = halts.weekdays(date(2026, 11, 29), 7)   # Sunday, looking back a week
        self.assertEqual(days[0], date(2026, 11, 23))
        self.assertEqual(days[-1], date(2026, 11, 27))
        self.assertEqual(len(days), 5)

    def test_window_is_bounded(self):
        with self.assertRaises(ValueError):
            halts.weekdays(date(2026, 11, 29), 500)

    def test_days_since_a_listing_date(self):
        self.assertEqual(halts.days_since(date(2026, 11, 29), "2026-11-13"), 16)

    def test_listing_up_to_a_year_ago_is_within_reach(self):
        # The desk follows companies listed in the last 12 months, from their first trading day.
        self.assertEqual(halts.days_since(date(2026, 11, 29), "2026-03-06"), 268)
        self.assertEqual(halts.days_since(date(2026, 11, 29), "2025-11-29"), 365)

    def test_finished_day_is_kept_for_as_long_as_the_window_reaches(self):
        from datetime import datetime, timezone
        ttl, _ = halts.cache_plan(date(2026, 3, 6), datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc))
        self.assertGreaterEqual(ttl, halts.MAX_DAYS * 24 * 3600)

    def test_long_window_says_how_long_the_first_run_takes(self):
        self.assertEqual(halts.wait_note(20), "")
        note = halts.wait_note(190)
        self.assertIn("190", note)
        self.assertIn("again", note)

    def test_listing_date_in_the_future_or_too_far_back_is_rejected(self):
        with self.assertRaises(ValueError):
            halts.days_since(date(2026, 11, 29), "2026-12-05")
        with self.assertRaises(ValueError):
            halts.days_since(date(2026, 11, 29), "2024-01-01")
        with self.assertRaises(ValueError):
            halts.days_since(date(2026, 11, 29), "13/11/2026")

    def test_summary_says_how_much_of_the_feed_was_read(self):
        rows = halts.parse_halts(RSS)
        note = halts.feed_note(rows, days_read=10, days_failed=1)
        self.assertIn("3 halts across all symbols", note)
        self.assertIn("10 day", note)
        self.assertIn("1 day", note)


if __name__ == "__main__":
    unittest.main()
