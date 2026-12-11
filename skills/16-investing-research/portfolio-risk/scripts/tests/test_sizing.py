"""Tests for sizing.py. Run: python -I tests/test_sizing.py"""
import re
import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sizing  # noqa: E402


class OptionsTest(unittest.TestCase):
    def test_medium_risk_gives_three_options_with_rising_ipo_share(self):
        self.assertEqual([o["ipo_pct"] for o in sizing.options("medium", 5)], [5, 10, 15])

    def test_low_risk_starts_with_no_ipo_sleeve(self):
        self.assertEqual([o["ipo_pct"] for o in sizing.options("low", 5)], [0, 3, 5])

    def test_high_risk_caps_ipo_sleeve_at_thirty_percent(self):
        self.assertEqual(max(o["ipo_pct"] for o in sizing.options("high", 5)), 30)

    def test_horizon_under_three_years_steps_risk_down_one_level(self):
        self.assertEqual(sizing.options("medium", 2), sizing.options("low", 5))
        self.assertEqual(sizing.options("high", 2.5), sizing.options("medium", 5))

    def test_low_risk_cannot_step_below_low(self):
        self.assertEqual(sizing.options("low", 2), sizing.options("low", 5))

    def test_horizon_under_one_year_has_no_ipo_sleeve_at_all(self):
        opts = sizing.options("high", 0.5)
        self.assertEqual(len(opts), 1)
        self.assertEqual(opts[0]["ipo_pct"], 0)

    def test_unknown_horizon_uses_the_stated_risk_level(self):
        self.assertEqual(sizing.options("medium", None), sizing.options("medium", 5))

    def test_unknown_risk_level_is_rejected(self):
        with self.assertRaises(ValueError):
            sizing.options("yolo", 5)

    def test_position_cap_never_exceeds_its_sleeve(self):
        for risk in ("low", "medium", "high"):
            for o in sizing.options(risk, 5):
                self.assertLessEqual(o["max_ipo_position_pct"], max(o["ipo_pct"], 0))


class AllocateTest(unittest.TestCase):
    def test_sleeve_is_split_equally_when_cap_does_not_bind(self):
        a = sizing.allocate("10000", ipo_pct=15, n_ipo=5, max_ipo_position_pct=3)
        self.assertEqual(a["ipo_position"], Decimal("300.00"))
        self.assertEqual(a["ipo_allocated"], Decimal("1500.00"))
        self.assertEqual(a["established"], Decimal("8500.00"))
        self.assertEqual(a["ipo_unfilled"], Decimal("0.00"))

    def test_cap_binds_and_unfilled_sleeve_goes_back_to_established(self):
        a = sizing.allocate("10000", ipo_pct=15, n_ipo=3, max_ipo_position_pct=3)
        self.assertEqual(a["ipo_position"], Decimal("300.00"))
        self.assertEqual(a["ipo_allocated"], Decimal("900.00"))
        self.assertEqual(a["ipo_unfilled"], Decimal("600.00"))
        self.assertEqual(a["established"], Decimal("9100.00"))
        self.assertTrue(any("cap" in w.lower() for w in a["warnings"]))

    def test_parts_always_sum_to_capital_with_odd_cents(self):
        a = sizing.allocate("10000.01", ipo_pct=10, n_ipo=3, max_ipo_position_pct=5)
        self.assertEqual(a["established"] + a["ipo_allocated"], Decimal("10000.01"))

    def test_zero_ipo_picks_puts_everything_in_established(self):
        a = sizing.allocate("5000", ipo_pct=10, n_ipo=0, max_ipo_position_pct=2.5)
        self.assertEqual(a["established"], Decimal("5000.00"))
        self.assertEqual(a["ipo_allocated"], Decimal("0.00"))
        self.assertEqual(a["ipo_position"], Decimal("0.00"))

    def test_one_ipo_position_going_to_zero_as_share_of_portfolio(self):
        a = sizing.allocate("10000", ipo_pct=15, n_ipo=5, max_ipo_position_pct=3)
        self.assertEqual(a["single_ipo_wipeout_pct"], Decimal("3.00"))

    def test_fixed_fee_round_trip_over_one_percent_warns(self):
        # 2000 * 10% / 4 = 50 per position; 2 trades x 1.00 = 2.00 = 4% of the position.
        a = sizing.allocate("2000", ipo_pct=10, n_ipo=4, max_ipo_position_pct=2.5, fee_fixed=1)
        self.assertEqual(a["round_trip_cost"], Decimal("2.00"))
        self.assertEqual(a["round_trip_cost_pct"], Decimal("4.00"))
        self.assertTrue(any("fee" in w.lower() for w in a["warnings"]))

    def test_fixed_fee_round_trip_under_one_percent_does_not_warn(self):
        a = sizing.allocate("10000", ipo_pct=15, n_ipo=5, max_ipo_position_pct=3, fee_fixed=1)
        self.assertEqual(a["round_trip_cost_pct"], Decimal("0.67"))
        self.assertFalse(any("fee" in w.lower() for w in a["warnings"]))

    def test_percentage_fee_counts_both_legs(self):
        a = sizing.allocate("10000", ipo_pct=15, n_ipo=5, max_ipo_position_pct=3, fee_pct=0.1)
        self.assertEqual(a["round_trip_cost_pct"], Decimal("0.20"))

    def test_position_below_broker_minimum_warns(self):
        a = sizing.allocate("1000", ipo_pct=5, n_ipo=5, max_ipo_position_pct=2, min_position=50)
        self.assertEqual(a["ipo_position"], Decimal("10.00"))
        self.assertTrue(any("minimum" in w.lower() for w in a["warnings"]))

    def test_rejects_non_positive_capital(self):
        with self.assertRaises(ValueError):
            sizing.allocate("0", ipo_pct=10, n_ipo=3, max_ipo_position_pct=3)

    def test_rejects_non_numeric_capital(self):
        with self.assertRaises(ValueError):
            sizing.allocate("ten grand", ipo_pct=10, n_ipo=3, max_ipo_position_pct=3)

    def test_rejects_percentage_outside_zero_to_hundred(self):
        with self.assertRaises(ValueError):
            sizing.allocate("1000", ipo_pct=120, n_ipo=3, max_ipo_position_pct=3)
        with self.assertRaises(ValueError):
            sizing.allocate("1000", ipo_pct=10, n_ipo=3, max_ipo_position_pct=-1)

    def test_rejects_negative_pick_count(self):
        with self.assertRaises(ValueError):
            sizing.allocate("1000", ipo_pct=10, n_ipo=-1, max_ipo_position_pct=3)


class StressTest(unittest.TestCase):
    def test_loss_in_money_and_percent_for_one_scenario(self):
        rows = sizing.stress(Decimal("8500"), Decimal("1500"), scenarios=[("test", -25, -60)])
        self.assertEqual(rows[0]["loss"], Decimal("3025.00"))
        self.assertEqual(rows[0]["loss_pct"], Decimal("30.25"))

    def test_default_scenarios_are_ordered_mild_to_severe(self):
        rows = sizing.stress(Decimal("8500"), Decimal("1500"))
        self.assertGreaterEqual(len(rows), 2)
        self.assertLess(rows[0]["loss"], rows[-1]["loss"])

    def test_rejects_positive_shock(self):
        with self.assertRaises(ValueError):
            sizing.stress(Decimal("8500"), Decimal("1500"), scenarios=[("boom", 10, -60)])


class RenderTest(unittest.TestCase):
    def test_table_marks_every_money_figure_as_calculated(self):
        text = sizing.render("10000", "medium", 4, n_ipo=5)
        rows = [ln for ln in text.splitlines() if ln.startswith("| A") or ln.startswith("| B")]
        self.assertTrue(rows)
        self.assertIn("(calc)", text)
        self.assertIn("heuristic", text.lower())

    def test_render_reports_the_stepped_down_risk_level(self):
        text = sizing.render("10000", "high", 2, n_ipo=5)
        self.assertIn("medium", text.lower())

    def test_every_output_line_with_money_or_percent_carries_a_marker(self):
        # The report lint rejects unmarked numbers, so pasted output must already be marked.
        text = sizing.render("3000", "high", 2, n_ipo=2, fee_fixed=2, min_position=100)
        checked = 0
        for line in text.splitlines():
            if line.startswith(("|---", "| Option")):
                continue
            if re.search(r"\d[\d,]*\.\d+|\d\s?%", line):
                checked += 1
                self.assertRegex(line, r"\(calc\)|\(input\)", line)
        self.assertGreater(checked, 5)

    def test_small_position_warning_does_not_suggest_a_larger_sleeve(self):
        a = sizing.allocate("1000", ipo_pct=5, n_ipo=5, max_ipo_position_pct=2, min_position=50)
        self.assertTrue(a["warnings"])
        self.assertFalse(any("larger sleeve" in w for w in a["warnings"]))

    def test_custom_split_with_a_horizon_under_one_year_says_the_grid_would_have_no_ipo_sleeve(self):
        text = sizing.render("10000", None, 0.5, n_ipo=2, custom=(20, 5, 8))
        self.assertIn("under 1 year", text)
        self.assertIn("no IPO sleeve", text)

    def test_custom_split_with_a_horizon_under_three_years_says_the_grid_would_step_down(self):
        self.assertIn("under 3 years", sizing.render("10000", None, 2, n_ipo=2, custom=(20, 5, 8)))

    def test_custom_split_with_a_long_horizon_has_no_horizon_note(self):
        text = sizing.render("10000", None, 5, n_ipo=2, custom=(20, 5, 8))
        self.assertNotIn("under 1 year", text)
        self.assertNotIn("under 3 years", text)

    def test_whole_year_horizon_is_printed_without_decimals(self):
        text = sizing.render("10000", "high", 2.0, n_ipo=5)
        self.assertIn("horizon of 2 years", text)

    def test_custom_split_rejects_a_negative_horizon(self):
        with self.assertRaises(ValueError):
            sizing.render("10000", None, -4, n_ipo=2, custom=(20, 5, 8))

    def test_custom_split_rejects_percentages_outside_zero_to_hundred(self):
        for custom in ((20, 5, 150), (120, 5, 8), (20, -5, 8), (20, 5, -1), (20, 101, 8)):
            with self.assertRaises(ValueError, msg=custom):
                sizing.render("10000", None, 4, n_ipo=2, custom=custom)

    def test_inputs_line_shows_the_amount_that_was_allocated(self):
        # Fractions of a cent are dropped before the split; the line must show the same amount.
        text = sizing.render("10000.559", "medium", 4, n_ipo=3)
        self.assertIn("capital 10,000.55 USD", text)

    def test_assumed_shocks_are_marked_as_the_desks_own_rule(self):
        header = next(ln for ln in sizing.render("10000", "medium", 4, n_ipo=3).splitlines() if ln.startswith("| Option | Bad year"))
        for cell in header.strip("|").split("|")[1:]:
            self.assertIn("(rule)", cell)


LINT_DIR = Path(__file__).resolve().parents[3] / "invest-desk" / "scripts"
REPORT = """# Allocation check

As of: 2026-11-29
Research, not financial advice. No guarantees.
Legend: [S#] sourced fact · (est.) estimate · (calc) arithmetic · (input) from your profile · (rule) desk threshold

## Universe
No rows in this check [S1].

## Allocation options
{body}

## Data gaps
- None for this check.

## Not checked
- Nothing else was in scope.

## Sources
- [S1] Test fixture · published n/a · retrieved 2026-11-29 · https://example.com/fixture
"""


@unittest.skipUnless((LINT_DIR / "report_lint.py").is_file(), "the invest-desk report lint is not installed")
class PastedOutputTest(unittest.TestCase):
    """The tables are pasted into reports as printed, so they must pass the report lint as printed."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(LINT_DIR))
        import report_lint
        cls.lint = staticmethod(report_lint.lint)

    def assert_clean(self, body):
        found = [f for f in self.lint(REPORT.format(body=body), kind="scan") if f.level == "FAIL"]
        self.assertEqual([f"{f.code} line {f.line}: {f.message}" for f in found], [])

    def test_default_grid_output_passes(self):
        for risk in ("low", "medium", "high"):
            self.assert_clean(sizing.render("10000", risk, 4, n_ipo=3))

    def test_output_with_every_warning_passes(self):
        self.assert_clean(sizing.render("3000", "high", 2, n_ipo=2, fee_fixed=2, fee_pct=0.5, min_position=500))
        self.assert_clean(sizing.render("900", "medium", 5, n_ipo=6, fee_fixed=1, min_position=50))

    def test_custom_split_and_no_sleeve_outputs_pass(self):
        self.assert_clean(sizing.render("10000", None, 0.5, n_ipo=2, custom=(20, 5, 8)))
        self.assert_clean(sizing.render("10000", "low", 0.5, n_ipo=0))
        self.assert_clean(sizing.render("0.50", "medium", 5, n_ipo=5))


class RoundingTest(unittest.TestCase):
    def test_shares_of_the_portfolio_always_add_up_to_one_hundred(self):
        for capital in ("10000", "9999.99", "3333.33", "1234.56", "777"):
            for picks in (1, 3, 7):
                for sleeve, cap in ((5, 2), (15, 3), (30, 5), (5.75, 5.75)):
                    a = sizing.allocate(capital, sleeve, picks, cap)
                    self.assertEqual(a["established_pct"] + a["ipo_allocated_pct"], Decimal("100.0"),
                                     (capital, picks, sleeve, cap))

    def test_sleeve_too_small_to_split_says_so(self):
        a = sizing.allocate("0.50", ipo_pct=5, n_ipo=5, max_ipo_position_pct=5)
        self.assertEqual(a["ipo_positions"], 0)
        self.assertTrue(any("too small" in w for w in a["warnings"]))

    def test_absurdly_large_capital_is_rejected(self):
        with self.assertRaises(ValueError):
            sizing.allocate("1e15", 5, 3, 2)


class CommandLineTest(unittest.TestCase):
    def test_unexpected_failure_is_one_line_and_exit_code_3(self):
        import contextlib
        import io
        original = sizing.render
        sizing.render = lambda *args, **kwargs: 1 / 0
        try:
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                code = sizing.main(["--capital", "1000", "--risk", "low", "--ipo-picks", "1"])
        finally:
            sizing.render = original
        self.assertEqual(code, 3)
        self.assertNotIn("Traceback", err.getvalue())


if __name__ == "__main__":
    unittest.main()
