"""Tests for prices.py. Run: python -I tests/test_prices.py"""
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import prices  # noqa: E402


def bars_from(closes, volumes=None, start=date(2026, 6, 10)):
    volumes = volumes or [100_000] * len(closes)
    out, day = [], start
    for close, volume in zip(closes, volumes):
        while day.weekday() >= 5:
            day += timedelta(days=1)
        out.append({"date": day, "open": close, "high": close, "low": close, "close": float(close), "volume": volume})
        day += timedelta(days=1)
    return out


PAYLOAD = {"chart": {"result": [{
    "meta": {"symbol": "EXMP", "currency": "USD", "fullExchangeName": "NasdaqGS", "instrumentType": "EQUITY",
             "gmtoffset": -18000, "longName": "Example | Corp\nInc", "firstTradeDate": 1794580200},
    "timestamp": [1794580200, 1794839400, 1794925800],
    "indicators": {"quote": [{"open": [18.35, 25.0, None], "high": [33.99, 32.0, None], "low": [18.35, 22.5, None],
                              "close": [28.5, 30.04, None], "volume": [1279000, 237700, None]}]}}], "error": None}}


class ParseTest(unittest.TestCase):
    def setUp(self):
        self.meta, self.bars = prices.parse_chart(PAYLOAD)

    def test_rows_without_a_close_are_dropped(self):
        self.assertEqual(len(self.bars), 2)

    def test_timestamps_become_exchange_local_dates(self):
        self.assertEqual(self.bars[0]["date"], date(2026, 11, 13))

    def test_bar_fields(self):
        self.assertEqual((self.bars[0]["close"], self.bars[0]["volume"]), (28.5, 1279000))

    def test_meta_text_is_cleaned(self):
        self.assertEqual(self.meta["name"], "Example / Corp Inc")
        self.assertEqual((self.meta["symbol"], self.meta["currency"]), ("EXMP", "USD"))

    def test_error_payload_raises(self):
        with self.assertRaises(prices.FetchError):
            prices.parse_chart({"chart": {"result": None, "error": {"code": "Not Found", "description": "No data"}}})

    def test_ticker_validation(self):
        self.assertEqual(prices.norm_ticker(" exmp "), "EXMP")
        self.assertEqual(prices.norm_ticker("0700.hk"), "0700.HK")
        for bad in ("", "EX MP", "EXMP;rm", "../x", "A" * 20):
            with self.assertRaises(ValueError):
                prices.norm_ticker(bad)


class StatsTest(unittest.TestCase):
    def test_returns_against_the_offer_price_and_the_first_close(self):
        s = prices.stats(bars_from([28.5, 30.0, 25.65]), ipo_price=17.0)
        self.assertAlmostEqual(s["first_day_pop_pct"], (28.5 / 17 - 1) * 100)
        self.assertAlmostEqual(s["since_offer_pct"], (25.65 / 17 - 1) * 100)
        self.assertAlmostEqual(s["since_first_close_pct"], (25.65 / 28.5 - 1) * 100)

    def test_offer_price_fields_are_absent_without_an_offer_price(self):
        s = prices.stats(bars_from([10, 11, 12]))
        self.assertNotIn("first_day_pop_pct", s)

    def test_max_drawdown_from_peak_close(self):
        s = prices.stats(bars_from([10, 20, 15, 5, 8]))
        self.assertAlmostEqual(s["max_drawdown_pct"], -75.0)
        self.assertEqual(s["drawdown_peak"]["close"], 20.0)
        self.assertEqual(s["drawdown_trough"]["close"], 5.0)

    def test_biggest_one_day_drop_and_gain(self):
        s = prices.stats(bars_from([10, 12, 6, 6.6]))
        self.assertAlmostEqual(s["biggest_drop"]["pct"], -50.0)
        self.assertAlmostEqual(s["biggest_gain"]["pct"], 20.0)

    def test_steady_series_has_no_spikes_and_no_collapse(self):
        s = prices.stats(bars_from([10 + i * 0.01 for i in range(60)]))
        self.assertEqual(s["spikes"], [])
        self.assertIsNone(s["collapse"])

    def test_ramp_then_one_day_collapse_on_heavy_volume_is_flagged(self):
        closes = [4.0] * 25 + [4.0 * 1.07 ** i for i in range(1, 16)] + [1.2]
        volumes = [50_000] * 40 + [900_000]
        s = prices.stats(bars_from(closes, volumes))
        self.assertTrue(s["spikes"])
        self.assertEqual(s["spikes"][-1]["date"], s["collapse"]["end"])
        self.assertLess(s["collapse"]["pct"], -50)
        self.assertGreater(s["run_up"]["pct"], 100)

    def test_spike_needs_both_volume_and_price_move(self):
        closes = [10.0] * 30 + [10.1]
        volumes = [50_000] * 30 + [900_000]
        self.assertEqual(prices.stats(bars_from(closes, volumes))["spikes"], [])

    def test_collapse_can_span_up_to_three_sessions(self):
        s = prices.stats(bars_from([10.0] * 10 + [8.0, 6.0, 4.5]))
        self.assertAlmostEqual(s["collapse"]["pct"], -55.0)

    def test_liquidity_figures(self):
        s = prices.stats(bars_from([10.0] * 30, [100_000] * 29 + [300_000]))
        self.assertEqual(s["median_volume"], 100_000)
        self.assertAlmostEqual(s["avg_dollar_volume_20"], (19 * 100_000 + 300_000) * 10.0 / 20)

    def test_single_bar_is_handled(self):
        s = prices.stats(bars_from([28.5]), ipo_price=17.0)
        self.assertEqual(s["sessions"], 1)
        self.assertIsNone(s["biggest_drop"])

    def test_empty_series_is_rejected(self):
        with self.assertRaises(ValueError):
            prices.stats([])

    def test_non_positive_offer_price_is_rejected(self):
        with self.assertRaises(ValueError):
            prices.stats(bars_from([10, 11]), ipo_price=0)


PAYLOAD_SPLIT = {"chart": {"result": [{
    "meta": {"symbol": "EXMP", "currency": "USD", "gmtoffset": -18000, "firstTradeDate": 1794580200},
    "timestamp": [1794580200, 1794839400, 1794925800],
    "events": {"splits": {"1794925800": {"date": 1794925800, "numerator": 10.0, "denominator": 1.0, "splitRatio": "10:1"}}},
    "indicators": {"quote": [{"close": [2.85, 3.004, 3.2], "volume": [12790000, 2377000, 2462000]}]}}], "error": None}}


class SplitTest(unittest.TestCase):
    """The source's closes are already adjusted for splits, so the offer price must be put on the same basis."""

    def setUp(self):
        self.meta, self.bars = prices.parse_chart(PAYLOAD_SPLIT)

    def test_split_events_and_first_trade_date_are_read(self):
        self.assertEqual(self.meta["splits"], [{"date": date(2026, 11, 17), "numerator": 10.0, "denominator": 1.0}])
        self.assertEqual(self.meta["first_trade_date"], date(2026, 11, 13))

    def test_offer_price_is_rescaled_for_a_split_after_listing(self):
        s = prices.stats(self.bars, ipo_price=17.0, splits=self.meta["splits"],
                         first_trade_date=self.meta["first_trade_date"])
        self.assertAlmostEqual(s["ipo_price_adjusted"], 1.7)
        self.assertAlmostEqual(s["first_day_pop_pct"], (2.85 / 1.7 - 1) * 100)
        self.assertAlmostEqual(s["since_offer_pct"], (3.2 / 1.7 - 1) * 100)

    def test_reverse_split_scales_the_offer_price_up(self):
        bars = bars_from([40.0, 41.0, 41.0])
        splits = [{"date": bars[2]["date"], "numerator": 1.0, "denominator": 10.0}]
        s = prices.stats(bars, ipo_price=4.0, splits=splits, first_trade_date=bars[0]["date"])
        self.assertAlmostEqual(s["ipo_price_adjusted"], 40.0)
        self.assertAlmostEqual(s["since_offer_pct"], 2.5)

    def test_no_split_leaves_the_offer_price_as_given(self):
        bars = bars_from([28.5, 30.0])
        s = prices.stats(bars, ipo_price=17.0, first_trade_date=bars[0]["date"])
        self.assertEqual(s["ipo_price_adjusted"], 17.0)

    def test_render_states_the_split_and_both_offer_prices(self):
        s = prices.stats(self.bars, ipo_price=17.0, splits=self.meta["splits"],
                         first_trade_date=self.meta["first_trade_date"])
        text = prices.render(self.meta, s, retrieved="2026-11-29", url="https://x")
        self.assertIn("10:1", text)
        self.assertIn("17.00", text)
        self.assertIn("1.70", text)
        self.assertNotIn("unadjusted", text)


class LateHistoryTest(unittest.TestCase):
    def test_offer_comparison_is_skipped_when_the_history_starts_after_listing(self):
        s = prices.stats(bars_from([10, 11, 12]), ipo_price=5.0, first_trade_date=date(2020, 1, 2))
        self.assertNotIn("first_day_pop_pct", s)
        self.assertNotIn("since_offer_pct", s)
        self.assertTrue(s["offer_comparison_skipped"])

    def test_render_says_why_the_comparison_is_missing(self):
        meta = {"symbol": "OLD", "name": "Old Corp", "exchange": "NasdaqGS", "currency": "USD"}
        s = prices.stats(bars_from([10, 11, 12]), ipo_price=5.0, first_trade_date=date(2020, 1, 2))
        text = prices.render(meta, s, retrieved="2026-11-29", url="https://x")
        self.assertIn("--range", text)
        self.assertNotIn("First session", text)

    def test_batch_row_shows_na_for_the_skipped_comparison(self):
        s = prices.stats(bars_from([10, 11, 12]), ipo_price=5.0, first_trade_date=date(2020, 1, 2))
        self.assertIn("| n/a | n/a |", prices.batch_row("OLD", s))


class ParseRobustTest(unittest.TestCase):
    def test_zero_and_negative_closes_are_dropped(self):
        payload = {"chart": {"result": [{"meta": {"gmtoffset": 0}, "timestamp": [1794580200, 1794839400, 1794925800],
                                         "indicators": {"quote": [{"close": [0, -1.0, 5.0], "volume": [1, 1, 1]}]}}]}}
        self.assertEqual([b["close"] for b in prices.parse_chart(payload)[1]], [5.0])

    def test_wrong_shape_is_a_fetch_error_not_a_crash(self):
        for payload in ({"chart": {"result": [{"meta": None, "timestamp": "x", "indicators": None}]}},
                        {"chart": {"result": [{"meta": {"gmtoffset": "a"}, "timestamp": [1], "indicators": {"quote": [{"close": [1.0]}]}}]}},
                        {"chart": {"result": ["text"]}}, {"chart": []}, []):
            with self.assertRaises(prices.FetchError):
                prices.parse_chart(payload)


class BatchTest(unittest.TestCase):
    def test_batch_argument_pairs_tickers_with_optional_offer_prices(self):
        self.assertEqual(prices.parse_batch("wwb:17, ANT:83.5 ,xyz"), [("WWB", 17.0), ("ANT", 83.5), ("XYZ", None)])

    def test_batch_rejects_bad_ticker_bad_price_and_oversize_lists(self):
        for bad in ("WWB:abc", "W W:1", "A:-3", ""):
            with self.assertRaises(ValueError):
                prices.parse_batch(bad)
        with self.assertRaises(ValueError):
            prices.parse_batch(",".join(f"T{i}" for i in range(200)))

    def test_batch_row_is_one_table_line_with_the_key_figures(self):
        meta, bars = prices.parse_chart(PAYLOAD)
        row = prices.batch_row("EXMP", prices.stats(bars, ipo_price=17.0))
        self.assertTrue(row.startswith("| EXMP | 30.04 | 2026-11-16 | +67.6% | +76.7% | +5.4% |"), row)
        self.assertIn("First day vs offer", prices.BATCH_HEADER)
        self.assertEqual(row.count("|"), len(prices.BATCH_HEADER.splitlines()[0].split("|")) - 1)

    def test_batch_row_without_offer_price_shows_na(self):
        row = prices.batch_row("EXMP", prices.stats(bars_from([10, 11])))
        self.assertIn("| n/a |", row)

    def test_batch_row_for_a_failed_ticker(self):
        self.assertIn("no data", prices.batch_error_row("ZZZZ", "no price data"))

    def test_batch_source_line_gives_a_real_url_and_says_how_to_get_the_others(self):
        line = prices.batch_source_line("WWB", "2y", retrieved="2026-11-29")
        self.assertIn("chart/WWB?range=2y", line)
        self.assertNotIn("TICKER", line.split("·")[-1])
        self.assertIn("retrieved 2026-11-29", line)


class RenderTest(unittest.TestCase):
    def test_young_listing_says_which_sessions_the_spike_test_covered(self):
        meta = {"symbol": "EXMP", "name": "Example", "exchange": "NasdaqGS", "currency": "USD"}
        text = prices.render(meta, prices.stats(bars_from([10.0] * 10)), retrieved="2026-11-29", url="https://x")
        self.assertIn("sessions 6 to 10", text)

    def test_listing_under_six_sessions_says_the_spike_test_could_not_run(self):
        meta = {"symbol": "EXMP", "name": "Example", "exchange": "NasdaqGS", "currency": "USD"}
        text = prices.render(meta, prices.stats(bars_from([10.0] * 4)), retrieved="2026-11-29", url="https://x")
        self.assertIn("not tested", text)

    def test_text_names_the_last_close_date_and_source(self):
        meta, bars = prices.parse_chart(PAYLOAD)
        text = prices.render(meta, prices.stats(bars, ipo_price=17.0), retrieved="2026-11-29", url="https://query1.finance.yahoo.com/x")
        self.assertIn("2026-11-16", text)
        self.assertIn("retrieved 2026-11-29", text)
        self.assertIn("unofficial", text.lower())


if __name__ == "__main__":
    unittest.main()
