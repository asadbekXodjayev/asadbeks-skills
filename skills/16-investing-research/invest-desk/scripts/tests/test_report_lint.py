"""Tests for report_lint.py. Run: python -I tests/test_report_lint.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import report_lint  # noqa: E402

GOOD = """# IPO research: US listings, last 12 months and next 60 days

As of: 2026-11-29
Profile used: medium risk, 3-5 years, US market
Research, not financial advice. No guarantees: any pick can lose most of its value.
Legend: [S#] sourced fact · (est.) my estimate with its basis · (calc) arithmetic from stated inputs · (input) from your profile · n/a not found

## Base rates
- IPOs bought at the first close have lagged the market over three years on average [S1].

## Universe
Priced in the window: 210 deals [S2]; excluded 150 (calc) as blank-check or under the size floor.

## Shortlist comparison
Only 1 company passed the screen.

| # | Company | Ticker / exchange | IPO date and price | Price now | Business | Revenue growth | Profitability | Valuation vs peers | Lead underwriters | Lock-up expiry |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Example Corp | EXMP / Nasdaq | 2026-06-10 at $20.00 [S2] | $27.50 [S3] | Payroll software | +41% FY2025 [S4] | Operating margin -6% [S4] | 9.1x EV/sales vs peer median 8.0x (est., from [S3] [S4]) | Goldman Sachs, Morgan Stanley [S4] | 2026-12-08 (est., 180 days from [S4]) |

## Company notes
### 1. Example Corp (EXMP)
**Why interesting:** Revenue grew 41% in FY2025 [S4] with gross margin of 78% [S4].
**Bull case:** Margin keeps improving and the company reaches break-even in 2027 (est.).
**Bear case:** Growth slows and the multiple falls to the peer median, a drop of about 12% (est.).
**Biggest risk:** Lock-up expiry on 2026-12-08 (est.) releases 82% of shares [S4].
**Red flags:** Selling holders sold 15% of the offering [S4]; no going-concern language, Big Four auditor [S4].
**What would change my view:** Revenue growth under 30% for two quarters, or a CFO departure.

## Rejected
| Company | Failed on | Evidence |
|---|---|---|
| Tiny Holdings | Float and promotion | Public float $6M [S5]; volume 40x median on a press-release day [S3] |

## Allocation options
| Option | Established | IPO sleeve allocated | Pros | Cons |
|---|---|---|---|---|
| A cautious | 9,500.00 USD = 95.0% (calc) | 500.00 USD = 5.0% (calc) | Small damage if the pick fails | Little upside |

## Watchlist of key dates
| Date | Company | Event | Basis |
|---|---|---|---|
| 2026-12-08 (est.) | Example Corp | Lock-up expiry | 180 days from the prospectus date [S4] |
| TBD | Example Corp | Next earnings | Not announced |

## Data gaps
- Peer multiples use trailing sales because forward estimates were not available.

## Not checked
- Hong Kong listings.

## Sources
- [S1] Ritter, IPO long-run returns tables · published 2026-04-01 · retrieved 2026-11-29 · https://site.warrington.ufl.edu/ritter/ipo-data/
- [S2] Nasdaq IPO calendar · published n/a · retrieved 2026-11-29 · https://api.nasdaq.com/api/ipo/calendar?date=2026-06
- [S3] Nasdaq quote, EXMP · published n/a · retrieved 2026-11-28 · https://api.nasdaq.com/api/quote/EXMP/info?assetclass=stocks
- [S4] Example Corp 424B4 · filed 2026-06-11 · retrieved 2026-11-29 · https://www.sec.gov/Archives/edgar/data/1/000000000026000000/d424b4.htm
- [S5] Tiny Holdings 424B4 · filed 2026-03-02 · retrieved 2026-11-29 · https://www.sec.gov/Archives/edgar/data/2/000000000026000001/d424b4.htm
"""


def codes(text, level="FAIL", **kwargs):
    return [f.code for f in report_lint.lint(text, **kwargs) if f.level == level]


class GoodReportTest(unittest.TestCase):
    def test_complete_report_has_no_failures(self):
        self.assertEqual(codes(GOOD), [])

    def test_complete_report_has_no_warnings(self):
        self.assertEqual(codes(GOOD, level="WARN"), [])


class HeaderTest(unittest.TestCase):
    def test_missing_as_of_date_fails(self):
        self.assertIn("R1", codes(GOOD.replace("As of: 2026-11-29\n", "")))

    def test_malformed_as_of_date_fails(self):
        self.assertIn("R1", codes(GOOD.replace("As of: 2026-11-29", "As of: 29 Nov 2026")))

    def test_missing_disclaimer_fails(self):
        self.assertIn("R2", codes(GOOD.replace("Research, not financial advice. ", "")))

    def test_missing_legend_fails(self):
        text = "\n".join(ln for ln in GOOD.splitlines() if not ln.startswith("Legend:"))
        self.assertIn("R3", codes(text))


class SectionTest(unittest.TestCase):
    def test_missing_required_section_fails(self):
        text = GOOD.replace("## Not checked\n- Hong Kong listings.\n", "")
        self.assertIn("R4", codes(text))

    def test_card_kind_does_not_need_shortlist_or_allocation(self):
        start, end = GOOD.index("## Shortlist comparison"), GOOD.index("## Company notes")
        text = GOOD[:start] + GOOD[end:]
        start, end = text.index("## Allocation options"), text.index("## Watchlist of key dates")
        text = text[:start] + text[end:]
        self.assertEqual(codes(text, kind="card"), [])

    def test_full_report_needs_the_base_rates_section(self):
        start, end = GOOD.index("## Base rates"), GOOD.index("## Universe")
        self.assertIn("R4", codes(GOOD[:start] + GOOD[end:]))

    def test_card_needs_the_base_rates_section_too(self):
        start, end = GOOD.index("## Base rates"), GOOD.index("## Universe")
        self.assertIn("R4", codes(GOOD[:start] + GOOD[end:], kind="card"))

    def test_unknown_kind_is_rejected(self):
        with self.assertRaises(ValueError):
            report_lint.lint(GOOD, kind="poem")

    def test_empty_data_gaps_section_fails(self):
        text = GOOD.replace("- Peer multiples use trailing sales because forward estimates were not available.\n", "")
        self.assertIn("R14", codes(text))


class SourceTest(unittest.TestCase):
    def test_reference_to_undefined_source_fails(self):
        self.assertIn("R5", codes(GOOD.replace("$27.50 [S3]", "$27.50 [S9]")))

    def test_source_without_url_fails(self):
        text = GOOD.replace(" · https://site.warrington.ufl.edu/ritter/ipo-data/", "")
        self.assertIn("R5", codes(text))

    def test_source_without_retrieved_date_fails(self):
        text = GOOD.replace("published 2026-04-01 · retrieved 2026-11-29 · https://site", "published 2026-04-01 · https://site")
        self.assertIn("R10", codes(text))

    def test_source_retrieved_after_as_of_date_fails(self):
        text = GOOD.replace("EXMP · published n/a · retrieved 2026-11-28", "EXMP · published n/a · retrieved 2026-12-05")
        self.assertIn("R10", codes(text))

    def test_source_retrieved_long_before_as_of_date_warns(self):
        text = GOOD.replace("EXMP · published n/a · retrieved 2026-11-28", "EXMP · published n/a · retrieved 2026-10-01")
        self.assertEqual(codes(text), [])
        self.assertIn("R10", codes(text, level="WARN"))

    def test_source_url_that_is_only_a_pattern_warns(self):
        # A reader must be able to open the URL and find the number.
        for pattern in ("calendar?date=YYYY-MM", "chart/TICKER?range=2y", "companyfacts/CIK##########.json"):
            text = GOOD.replace("https://api.nasdaq.com/api/ipo/calendar?date=2026-06", "https://example.com/" + pattern)
            self.assertEqual(codes(text), [])
            self.assertIn("R5", codes(text, level="WARN"), pattern)

    def test_unused_source_warns(self):
        text = GOOD + "- [S6] Spare · published n/a · retrieved 2026-11-29 · https://example.com/x\n"
        self.assertIn("R5", codes(text, level="WARN"))


class NumberMarkerTest(unittest.TestCase):
    def test_table_number_without_source_or_label_fails(self):
        self.assertIn("R6", codes(GOOD.replace("| $27.50 [S3] |", "| $27.50 |")))

    def test_table_date_without_source_or_label_fails(self):
        self.assertIn("R6", codes(GOOD.replace("| 2026-12-08 (est.) | Example Corp", "| 2026-12-08 | Example Corp")))

    def test_rank_column_is_exempt(self):
        self.assertNotIn("R6", codes(GOOD.replace("| 1 | Example Corp", "| 12 | Example Corp")))

    def test_prose_number_without_source_or_label_fails(self):
        text = GOOD.replace("a drop of about 12% (est.).", "a drop of about 12%.")
        self.assertIn("R7", codes(text))

    def test_mark_after_a_semicolon_does_not_cover_the_number_before_it(self):
        text = GOOD.replace("Revenue grew 41% in FY2025 [S4] with gross margin of 78% [S4].",
                            "Revenue grew 41% in FY2025; gross margin was 78% [S4].")
        self.assertIn("R7", codes(text))

    def test_mark_in_the_next_sentence_does_not_cover_the_number_before_it(self):
        text = GOOD.replace("a drop of about 12% (est.).", "a drop of about 12%. Margins are thin (est.).")
        self.assertIn("R7", codes(text))

    def test_items_separated_by_middle_dots_are_checked_one_by_one(self):
        text = GOOD.replace("Selling holders sold 15% of the offering [S4]; no going-concern language, Big Four auditor [S4].",
                            "Insider selling: 15% of the offering · Auditor: clear [S4]")
        self.assertIn("R7", codes(text))

    def test_table_cell_is_checked_clause_by_clause(self):
        text = GOOD.replace("Public float $6M [S5]; volume 40x median on a press-release day [S3]",
                            "Public float $6M; volume 40x median on a press-release day [S3]")
        self.assertIn("R6", codes(text))

    def test_one_mark_covers_several_numbers_in_the_same_clause(self):
        text = GOOD.replace("Revenue grew 41% in FY2025 [S4] with gross margin of 78% [S4].",
                            "Revenue grew 41% in FY2025 with gross margin of 78% [S4].")
        self.assertNotIn("R7", codes(text))

    def test_change_my_view_line_may_state_thresholds_without_a_source(self):
        self.assertNotIn("R7", codes(GOOD))

    def test_small_count_in_prose_is_not_a_data_number(self):
        self.assertNotIn("R7", codes(GOOD.replace("Only 1 company passed", "Only 2 companies passed")))

    def test_failure_reports_the_line_number(self):
        text = GOOD.replace("| $27.50 [S3] |", "| $27.50 |")
        finding = next(f for f in report_lint.lint(text) if f.code == "R6")
        self.assertIn("$27.50", text.splitlines()[finding.line - 1])


def with_line(line):
    """GOOD with one extra line at the end of the Base rates section."""
    return GOOD.replace("\n## Universe", f"{line}\n\n## Universe", 1)


def with_section(body):
    """GOOD with an extra optional section before Universe."""
    return GOOD.replace("\n## Universe", f"\n## Backdrop\n{body}\n\n## Universe", 1)


class FalseAlarmTest(unittest.TestCase):
    def test_hyphenated_durations_are_not_data_numbers(self):
        self.assertNotIn("R7", codes(with_line("- The 10-year yield and the 180-day lock-up are context here.")))

    def test_index_names_are_not_data_numbers(self):
        self.assertNotIn("R7", codes(with_line("- The S&P 500 and the Nasdaq-100 are the benchmarks.")))

    def test_prospectus_line_references_are_not_data_numbers(self):
        self.assertNotIn("R7", codes(with_line("- Going concern: clear, read at L3203 and L7086.")))

    def test_abbreviation_does_not_end_a_clause(self):
        self.assertNotIn("R7", codes(with_line("- It trades at 9.1x vs. 8.0x for peers (est.).")))
        self.assertNotIn("R7", codes(with_line("- Example Corp. grew 41% [S4].")))

    def test_real_sentence_end_still_ends_a_clause(self):
        self.assertIn("R7", codes(with_line("- It trades at 9.1x sales. Peers are cheaper (est.).")))


class TableSourceTest(unittest.TestCase):
    TABLE = "| Series | Latest | Observation date |\n|---|---|---|\n| DGS10 | 4.85 | 2026-11-25 |"

    def test_status_and_identifier_columns_are_text(self):
        table = ("| Company | Status | CIK |\n|---|---|---|\n"
                 "| Tiny Holdings | no (revenue under $100M) | 2145089 |")
        self.assertNotIn("R6", codes(with_section(table)))

    def test_one_line_above_a_table_can_source_the_whole_table(self):
        self.assertNotIn("R6", codes(with_section("All figures in this table are from [S2].\n\n" + self.TABLE)))

    def test_table_without_that_line_still_needs_marks(self):
        self.assertIn("R6", codes(with_section(self.TABLE)))

    def test_line_above_must_say_this_table(self):
        self.assertIn("R6", codes(with_section("Rates fell last month [S2].\n\n" + self.TABLE)))

    def test_whole_table_mark_cannot_be_an_estimate(self):
        self.assertIn("R6", codes(with_section("All figures in this table are (est.).\n\n" + self.TABLE)))

    def test_shortlist_table_always_needs_a_mark_in_every_cell(self):
        text = GOOD.replace("Only 1 company passed the screen.", "Only 1 company passed the screen. All figures in this table are from [S2].")
        self.assertIn("R6", codes(text.replace("| $27.50 [S3] |", "| $27.50 |")))


class CompanyBlockTest(unittest.TestCase):
    def test_company_without_bear_case_fails(self):
        text = "\n".join(ln for ln in GOOD.splitlines() if not ln.startswith("**Bear case:**"))
        self.assertIn("R8", codes(text))

    def test_company_without_change_my_view_fails(self):
        text = "\n".join(ln for ln in GOOD.splitlines() if not ln.startswith("**What would change my view:**"))
        self.assertIn("R8", codes(text))

    def test_shortlist_row_without_company_notes_fails(self):
        start, end = GOOD.index("### 1. Example Corp"), GOOD.index("## Rejected")
        self.assertIn("R12", codes(GOOD[:start] + GOOD[end:]))


class HypeTest(unittest.TestCase):
    def test_guarantee_claim_fails(self):
        text = GOOD.replace("Margin keeps improving", "Guaranteed upside as margin keeps improving")
        self.assertIn("R9", codes(text))

    def test_negated_guarantee_is_allowed(self):
        self.assertNotIn("R9", codes(GOOD))

    def test_sure_thing_fails(self):
        text = GOOD.replace("Little upside", "Little upside, but a sure thing")
        self.assertIn("R9", codes(text))

    def test_risk_free_rate_is_a_finance_term_not_hype(self):
        text = GOOD.replace("- Hong Kong listings.", "- Hong Kong listings.\n- The risk-free rate assumption.")
        self.assertNotIn("R9", codes(text))

    def test_risk_free_claim_fails(self):
        text = GOOD.replace("Little upside", "Little upside, almost risk-free")
        self.assertIn("R9", codes(text))


class ShortlistSizeTest(unittest.TestCase):
    ROW = ("| 1 | Example Corp | EXMP / Nasdaq | 2026-06-10 at $20.00 [S2] | $27.50 [S3] | Payroll software | "
           "+41% FY2025 [S4] | Operating margin -6% [S4] | 9.1x EV/sales vs peer median 8.0x (est., from [S3] [S4]) | "
           "Goldman Sachs, Morgan Stanley [S4] | 2026-12-08 (est., 180 days from [S4]) |\n")

    def test_more_than_five_shortlisted_fails(self):
        self.assertIn(self.ROW, GOOD)
        self.assertIn("R11", codes(GOOD.replace(self.ROW, self.ROW * 6)))

    def test_short_shortlist_without_explanation_warns(self):
        text = GOOD.replace("Only 1 company passed the screen.\n", "")
        self.assertIn("R11", codes(text, level="WARN"))


def findings(text, code, **kwargs):
    return [f for f in report_lint.lint(text, **kwargs) if f.code == code and f.level == "FAIL"]


class WhereNumbersAreCheckedTest(unittest.TestCase):
    """No part of a report is a place where an unmarked number can hide."""

    def test_number_above_the_first_section_fails(self):
        text = GOOD.replace("Profile used: medium risk,", "Profile used: 10,000 USD, medium risk,")
        self.assertIn("R7", codes(text))

    def test_marked_number_above_the_first_section_passes(self):
        text = GOOD.replace("Profile used: medium risk, 3-5 years, US market",
                            "Profile used: 10,000 USD, medium risk, 3-5 years, US market (input)")
        self.assertEqual(codes(text), [])

    def test_number_in_the_title_fails(self):
        self.assertIn("R7", codes(GOOD.replace("next 60 days\n", "next 60 days, average gain 300%\n", 1)))

    def test_number_in_a_company_heading_fails(self):
        self.assertIn("R7", codes(GOOD.replace("### 1. Example Corp (EXMP)", "### 1. Example Corp (EXMP), up 300% since listing")))

    def test_heading_and_list_numbering_are_not_data_numbers(self):
        self.assertEqual(codes(GOOD.replace("### 1. Example Corp (EXMP)", "### 12. Example Corp (EXMP)")), [])
        self.assertNotIn("R7", codes(with_line("10. A tenth point without figures.")))
        self.assertNotIn("R7", codes(with_line("12) A twelfth point without figures.")))

    def test_number_in_a_table_header_fails(self):
        self.assertIn("R6", codes(GOOD.replace("| Price now |", "| Price now, was $20.00 |")))

    def test_table_line_without_a_header_is_checked(self):
        self.assertIn("R6", codes(with_section("| Revenue is $900M and rising |")))

    def test_rows_of_a_table_without_a_rule_line_are_all_checked(self):
        self.assertIn("R6", codes(with_section("| Example Corp | $900M |\n| Other Corp | n/a |")))

    def test_business_pros_and_cons_cells_are_checked(self):
        self.assertIn("R6", codes(GOOD.replace("| Payroll software |", "| Payroll software with 300% growth |")))
        self.assertIn("R6", codes(GOOD.replace("| Little upside |", "| Little upside: about 2% a year |")))
        self.assertIn("R6", codes(GOOD.replace("| Small damage if the pick fails |", "| Small damage: 500.00 USD at most |")))

    def test_name_columns_allow_digits_but_not_money_or_percentages(self):
        table = "| Company | Status | CIK |\n|---|---|---|\n| {name} | listed | 2145089 |"
        self.assertNotIn("R6", codes(with_section(table.format(name="Figure 8 Holdings 2026"))))
        self.assertIn("R6", codes(with_section(table.format(name="Example Corp, up 300%"))))
        self.assertIn("R6", codes(with_section(table.format(name="Example Corp ($900M sales)"))))

    def test_whole_table_line_must_name_a_source(self):
        table = "| Series | Latest |\n|---|---|\n| DGS10 | 4.85 |"
        self.assertIn("R6", codes(with_section("All figures in this table are (calc).\n\n" + table)))
        self.assertNotIn("R6", codes(with_section("All figures in this table are from [S2].\n\n" + table)))

    def test_header_of_a_table_sourced_whole_is_covered_too(self):
        table = "| Series | Latest | 12m change |\n|---|---|---|\n| DGS10 | 4.85 | 0.40 |"
        self.assertNotIn("R6", codes(with_section("All figures in this table are from [S2].\n\n" + table)))

    def test_data_gaps_may_count_things_but_not_state_money_or_percentages(self):
        self.assertEqual(codes(GOOD.replace("- Hong Kong listings.", "- Hong Kong listings.\n- Read 12 of 25 insider forms.")), [])
        self.assertIn("R7", codes(GOOD.replace("- Hong Kong listings.", "- Management says sales are $900M.")))
        self.assertIn("R7", codes(GOOD.replace("- Peer multiples use trailing sales", "- Growth of 300% is unconfirmed; peer multiples use trailing sales")))

    def test_only_source_lines_are_exempt_under_sources(self):
        self.assertIn("R7", codes(GOOD + "Revenue was $900M in the last year.\n"))

    def test_second_section_with_an_exempt_title_fails(self):
        text = GOOD.replace("## Rejected", "## Data gaps\n- Sales of $900M and growth of 300%.\n\n## Rejected")
        self.assertIn("R4", codes(text))

    def test_numbered_section_titles_are_recognised(self):
        text = GOOD
        for number, title in enumerate(("Base rates", "Universe", "Shortlist comparison", "Company notes", "Rejected",
                                        "Allocation options", "Watchlist of key dates", "Data gaps", "Not checked", "Sources"), 1):
            text = text.replace(f"## {title}", f"## {number}. {title}")
        self.assertEqual(codes(text), [])


class NumberShapeTest(unittest.TestCase):
    def test_other_ways_to_write_a_number_are_seen(self):
        for shape in ("USD 10m", "EUR 5", "5 USD", "600k shares", "2B users", "45bps", "45 bps", "10m shares",
                      "_27.50_", "*27.50*", "`27.50`", "5 percent", "7 pct", "3 percentage points", "144 million",
                      "144%", "１２％", "forty million shares", "three hundred percent", "1,5 %", "$5", "12/31/2025",
                      "2,469.0m"):
            self.assertIn("R7", codes(with_line(f"- The figure is {shape} here.")), shape)

    def test_names_that_contain_digits_are_not_data(self):
        for text in ("Rule 144 sales are allowed after six months", "Form 144 notices were filed", "Forms 3, 4 and 144 were read",
                     "The 144 filings were read", "Rule 144A buyers took part", "Rule 15c2-11 applies", "Item 1.05 of the 8-K was read",
                     "The 12m change and the 3m T-bill are in the table", "The top 10 holders are funds", "Since COVID-19 the market changed",
                     "Support is open 24/7", "The 10-K/A and the 20-F were read", "Step 12 of the checklist was done",
                     "It waited 25 trading days", "A 5-minute pause followed", "See Table 16 and Note 5.2",
                     "The 25th trading day ends the quiet period", "The 8-A12B was filed", "The S-1/A and the 424B4 were read"):
            self.assertNotIn("R7", codes(with_line(f"- {text}.")), text)

    def test_file_names_and_links_are_not_data(self):
        self.assertNotIn("R7", codes(with_line("- The card is saved as research/2026-11-29-exmp-card.md.")))
        self.assertNotIn("R7", codes(with_line("- See https://www.sec.gov/Archives/edgar/data/2145089/000119312526461203/d.htm for it.")))

    def test_a_rule_name_does_not_hide_the_number_after_it(self):
        self.assertIn("R7", codes(with_line("- Under Rule 144, 300% more shares can be sold.")))
        self.assertIn("R7", codes(with_line("- Item 5.02 and 300% growth were reported.")))
        self.assertIn("R7", codes(with_line("- Filed with the 8-K on 2026-11-24.")))


class MarkPositionTest(unittest.TestCase):
    """A mark covers the numbers before it in its clause, never the ones after it."""

    def test_number_after_the_last_mark_fails(self):
        self.assertIn("R7", codes(with_line("- Revenue grew 41% in FY2025 [S4] and should reach $900M next year.")))

    def test_citation_placed_before_the_number_fails_and_says_why(self):
        found = findings(with_line("- According to the prospectus [S4], revenue was $900M."), "R7")
        self.assertEqual(len(found), 1)
        self.assertIn("after", found[0].message)

    def test_number_inside_the_basis_of_an_estimate_is_covered(self):
        self.assertNotIn("R7", codes(with_line("- Fair value is about $30 (est., a 20% discount to peers at 10x sales).")))

    def test_calc_mark_may_name_its_inputs(self):
        self.assertNotIn("R7", codes(with_line("- The gap is 12% (calc, from [S3] and [S4]).")))

    def test_combined_source_marks_are_accepted_and_counted_as_used(self):
        text = GOOD.replace("| $27.50 [S3] |", "| $27.50 [S3, S4] |")
        self.assertEqual(codes(text), [])
        text = GOOD.replace("volume 40x median on a press-release day [S3]", "volume 40x median on a press-release day [S2-S3]")
        self.assertEqual(codes(text), [])
        self.assertEqual(codes(text, level="WARN"), [])

    def test_undefined_source_inside_a_combined_mark_fails(self):
        self.assertIn("R5", codes(GOOD.replace("| $27.50 [S3] |", "| $27.50 [S3, S9] |")))


class DeskRuleTest(unittest.TestCase):
    """The desk's own thresholds are not facts, estimates or sums: they carry (rule)."""

    def test_threshold_marked_as_a_rule_passes(self):
        self.assertNotIn("R7", codes(with_line("- Peers must have revenue within 10 times of the company's (rule).")))
        self.assertNotIn("R7", codes(with_line("- It fails the scale gate of $100M of sales (rule); it reported $40M [S4].")))

    def test_threshold_without_a_mark_still_fails(self):
        self.assertIn("R7", codes(with_line("- Peers must have revenue within 10 times of the company's.")))

    def test_rule_mark_may_carry_a_note(self):
        self.assertNotIn("R7", codes(with_line("- Bad year: established -20%, IPO sleeve -55% (rule, assumed shock).")))

    def test_columns_that_name_the_desks_tests_are_not_data(self):
        table = ("| Test | Result | Number and source |\n|---|---|---|\n"
                 "| 1 Growth above 30% | FAIL | +14.3% in the last year [S4] |\n"
                 "| Gate: deal of $25M or more | PASS | $560M [S2] |")
        self.assertNotIn("R6", codes(with_section(table)))

    def test_as_of_date_inside_the_text_is_not_a_data_number(self):
        self.assertNotIn("R7", codes(with_line("- Manipulation check: Example Corp (EXMP), as of 2026-11-29")))

    def test_other_dates_still_need_a_mark(self):
        self.assertIn("R7", codes(with_line("- The lock-up ends on 2026-12-08.")))


class OnePassTest(unittest.TestCase):
    """Every unmarked clause is reported at once, so one round of edits can clear a line."""

    def test_each_unmarked_clause_of_a_line_is_reported(self):
        found = findings(with_line("- Sales were $100M; margin was 78%; cash was $5M [S4]."), "R7")
        self.assertEqual(len(found), 2)
        self.assertIn("$100M", found[0].message + found[1].message)
        self.assertIn("78%", found[0].message + found[1].message)

    def test_each_unmarked_clause_of_a_table_cell_is_reported(self):
        text = GOOD.replace("Public float $6M [S5]; volume 40x median on a press-release day [S3]",
                            "Public float $6M; volume 40x median on a press-release day; halted on 2026-03-03 [S3]")
        self.assertEqual(len(findings(text, "R6")), 2)


class OddInputTest(unittest.TestCase):
    def test_empty_text_fails_without_crashing(self):
        self.assertIn("R1", codes(""))

    def test_text_without_sections_fails_without_crashing(self):
        self.assertIn("R4", codes("just one line with $5 in it"))

    def test_overlong_line_is_refused_not_scanned(self):
        text = with_line("- " + "word 12% [S1] " * 3000)
        self.assertIn("R7", codes(text))

    def test_unbalanced_brackets_do_not_crash(self):
        for line in ("- Value is $5 (est., from ((( [S1", "- [S1 [S2] $5 )))", "- ] $5 [", "| a | $5 (est. |"):
            report_lint.lint(with_line(line))


class ClauseSplitTest(unittest.TestCase):
    def test_semicolon_without_a_space_still_ends_a_clause(self):
        self.assertIn("R7", codes(with_line("- Revenue was $100M;margin was 78% [S4].")))

    def test_sentence_end_inside_emphasis_or_quotes_still_ends_a_clause(self):
        self.assertIn("R7", codes(with_line("- It reaches **$100M.** Margin is 78% [S4].")))
        self.assertIn("R7", codes(with_line("- The filing says “$100M.” Margin is 78% [S4].")))
        self.assertIn("R7", codes(with_line("- Sales were $100M (a record.) Margin is 78% [S4].")))

    def test_common_abbreviations_do_not_end_a_clause(self):
        for text in ("Revenue grew 41% in the U.S. and 30% abroad [S4].", "It priced on Nov. 20 at $17.00 [S2].",
                     "Example Inc. sold 15% of itself [S4].", "It raised $50M, i.e. the full amount [S4]."):
            self.assertNotIn("R7", codes(with_line("- " + text)), text)


class EmptyContentTest(unittest.TestCase):
    def test_label_without_text_fails(self):
        text = GOOD.replace("**Bear case:** Growth slows and the multiple falls to the peer median, a drop of about 12% (est.).",
                            "**Bear case:**")
        self.assertIn("R8", codes(text))

    def test_label_with_a_placeholder_fails(self):
        text = GOOD.replace("**Biggest risk:** Lock-up expiry on 2026-12-08 (est.) releases 82% of shares [S4].",
                            "**Biggest risk:** TBD")
        self.assertIn("R8", codes(text))

    def test_empty_shortlist_must_say_that_nothing_passed(self):
        start, end = GOOD.index("### 1. Example Corp"), GOOD.index("## Rejected")
        empty = (GOOD[:start] + GOOD[end:]).replace(ShortlistSizeTest.ROW, "").replace("Only 1 company passed the screen.\n", "")
        self.assertIn("R11", codes(empty))
        self.assertNotIn("R11", codes(empty.replace("## Shortlist comparison\n", "## Shortlist comparison\nNo company passed the screen.\n")))


class MoreHypeTest(unittest.TestCase):
    def test_more_promise_wordings_fail(self):
        for wording in ("a can't-miss listing", "you cant miss this one", "it will surely double", "there is zero risk here",
                        "a zero-risk entry", "returns carry a guaranty", "this is 100 % safe", "it should 10x from here",
                        "the price is bound to rise", "a riskless trade", "it is going to skyrocket", "a surefire winner"):
            text = GOOD.replace("Little upside", f"Little upside, {wording}")
            self.assertIn("R9", codes(text), wording)

    def test_honest_wordings_are_not_flagged(self):
        for wording in ("Nothing here is guaranteed.", "There is no assurance or guarantee of a return.",
                        "A gain is far from guaranteed.", "The notes are guaranteed by the parent company.",
                        "The return is measured over the risk-free return.", "The parent is the guarantor of the loan.",
                        "This is not a sure thing.", "Returns are never guaranteed.", "The loan guarantee ends next year."):
            text = GOOD.replace("- Hong Kong listings.", f"- Hong Kong listings.\n- {wording}")
            self.assertNotIn("R9", codes(text), wording)

    def test_denial_in_one_clause_does_not_excuse_a_promise_in_the_next(self):
        text = GOOD.replace("Little upside", "This is not advice and gains are guaranteed")
        self.assertIn("R9", codes(text))


class ReferenceWordTest(unittest.TestCase):
    """A word that is also the name of a reference ("notes", "release", "exhibits") must not hide a number."""

    def test_verbs_and_nouns_that_look_like_reference_names_do_not_hide_numbers(self):
        for line in ("The lock-up expiry will release 82% of shares.", "The lock-up will release 41.5 million shares.",
                     "The prospectus notes 78% gross margin.", "The company exhibits 41% annual growth.",
                     "It ranks in the top 10% of software IPOs by first-day return.",
                     "Notes 78% of sales came from one customer.", "The test shows 12% growth.",
                     "The table lists 300% upside."):
            self.assertIn("R7", codes(with_line("- " + line)), line)

    def test_a_reference_name_followed_by_a_quantity_hides_nothing(self):
        for line in ("Under Rule 144, 300% more shares can be sold.", "Item 5.02 and 300% growth were reported.",
                     "See Note 5 million shares were issued.", "Form 4 shows 5 million shares sold."):
            self.assertIn("R7", codes(with_line("- " + line)), line)

    def test_real_reference_names_still_hide_their_own_number(self):
        for line in ("Item 5.02 of the 8-K was read.", "Rule 144 sales begin later.", "See Table 16 and Note 5.2.",
                     "Notes 3 and 4 explain it.", "ITEM 1.05 was cited.", "Forms 3, 4 and 144 were read.",
                     "The top 10 holders are funds.", "Step 12 was done."):
            self.assertNotIn("R7", codes(with_line("- " + line)), line)


class LookAlikeMarkTest(unittest.TestCase):
    """Words in brackets that only resemble a mark must not cover the numbers before them."""

    def test_brackets_that_only_look_like_marks_do_not_cover_a_clause(self):
        for line in ("Revenue grew 41% with a 21% margin (Rule of 40 score: 62).", "Gross margin fell to 61% (input costs rose 30%).",
                     "On 2026-11-20 trading was halted at 10:32 (EST).", "The figure is 41% (est here.",
                     "The figure is 41% (calculated from memory).", "The figure is 41% (ruled out later).",
                     "The figure is 41% (Calc, from [S9)", "The figure is 41% (est., from ((( [S1"):
            self.assertIn("R7", codes(with_line("- " + line)), line)

    def test_honest_marks_still_cover_their_clause(self):
        for line in ("The gap is 12% (calc).", "The gap is 12% (calc, from [S3] and [S4]).",
                     "The gap is 12% (calc. from [S3] and [S4]).", "The gap is 12% (calc: 41 less 29).",
                     "The sleeve is 5% (input).", "The shock is -20% (rule).", "The shock is -20% (rule, assumed).",
                     "The price is $30 (est.).", "The price is $30 (est., 20% below peers at 10x sales)."):
            self.assertNotIn("R7", codes(with_line("- " + line)), line)


class MoreNumberShapesTest(unittest.TestCase):
    def test_more_ways_to_write_a_quantity_are_seen(self):
        for line in ("It trades at 9 times trailing sales.", "The lock-up ends on December 8.", "It listed on Nov. 3.",
                     "About 2/3 of revenue came from one customer.", "Net loss was $(5) million.",
                     "It raised RM45 million.", "There are 82m lock-up shares.", "Growth was eighteen percent.",
                     "Growth was nineteen percent.", "Growth was twenty-five percent.", "Growth was thirty five percent.",
                     "It has two hundred thousand holders.", "On 8 December it priced.", "Margin was 3 bps."):
            self.assertIn("R7", codes(with_line("- " + line)), line)

    def test_months_written_with_m_are_not_millions(self):
        for line in ("The 12m change and the 3m T-bill are in the table.", "Its 12m lock-up ends first.",
                     "The 6m average is higher.", "The 12m return was weak (calc)."):
            self.assertNotIn("R7", codes(with_line("- " + line)), line)

    def test_counts_and_names_are_still_not_data(self):
        for line in ("Only 3 peers were found.", "May was a busy month.", "It may add 2 more.", "The 4 candidates are listed.",
                     "Eight of them were cut.", "Q3 and FY2025 results were read.", "The 8-K was filed."):
            self.assertNotIn("R7", codes(with_line("- " + line)), line)


class ClauseBoundaryTest(unittest.TestCase):
    """A clause must not be cut inside a name, an initial, a page reference or a mark."""

    def test_honest_lines_with_dots_inside_names_and_marks_pass(self):
        for line in ("Raised $560M in an IPO led by J.P. Morgan and Goldman Sachs [S4].", "Raised $560M [S4, p. 45].",
                     "Raised $560M [S3; S4].", "The gap is 12% (calc. from [S3] and [S4]).",
                     "It was halted at 10:32 a.m. ET on 2026-11-20 [S3].", "Sales were $900M, excl. one-offs [S4].",
                     "Raised $560M, incl. the option [S4].", "It was led by Smith Barney Co. and Jones & Co. [S4].",
                     "Revenue is $900M (calc, from [S3]; see p. 7)."):
            self.assertNotIn("R7", codes(with_line("- " + line)), line)

    def test_sentence_after_an_abbreviation_that_ends_a_sentence_is_its_own_clause(self):
        self.assertIn("R7", codes(with_line("- Revenue was $900M in the U.S. Its gross margin is 78% [S4].")))
        self.assertIn("R7", codes(with_line("- Sales were $900M outside the U.K. The margin is 78% [S4].")))
        self.assertNotIn("R7", codes(with_line("- Sales were 78% in the U.S. Treasury market [S4].")))


class LabelYearTest(unittest.TestCase):
    def test_years_in_headings_and_table_headers_are_labels(self):
        self.assertNotIn("R6", codes(with_section("| Metric | 2024 | 2025 |\n|---|---|---|\n| Revenue | $900M [S4] | $1,000M [S4] |")))
        self.assertNotIn("R7", codes(GOOD.replace("next 60 days\n", "next 60 days, November 2026\n", 1)))
        self.assertNotIn("R7", codes(GOOD.replace("### 1. Example Corp (EXMP)", "### 1. Example Corp (EXMP), FY2025")))

    def test_other_numbers_in_headings_and_headers_still_need_a_mark(self):
        self.assertIn("R6", codes(with_section("| Metric | 2025 up 41% |\n|---|---|\n| Revenue | $900M [S4] |")))
        self.assertIn("R7", codes(GOOD.replace("next 60 days\n", "next 60 days, 2026 gain 300%\n", 1)))
        self.assertIn("R6", codes(with_section("| Price (2026-11-27) |\n|---|\n| $5 [S3] |")))

    def test_years_in_body_text_still_need_a_mark(self):
        self.assertIn("R7", codes(with_line("- The company was founded in 1998.")))


class HypeBothWaysTest(unittest.TestCase):
    def test_honest_sentences_with_trigger_words_pass(self):
        for text in ("The tradable float will roughly double when the lock-up ends.", "The underwriters must buy the whole offering.",
                     "You cannot lose more than the amount invested.", "Revenue will double the share count's pace (est.).",
                     "The notes are guaranteed by the parent.", "There is no risk of delisting in the filing."):
            body = text.replace("pace (est.)", "pace")
            self.assertNotIn("R9", codes(with_line("- " + body)), text)

    def test_promises_that_slip_past_a_negation_nearby_fail(self):
        for text in ("No doubt it is a sure thing.", "It offers a guaranteed minimum return.",
                     "There is no risk in buying this stock.", "No wonder it is a must-buy.",
                     "Without question this stock will double.", "It is a must buy for everyone."):
            self.assertIn("R9", codes(with_line("- " + text)), text)

    def test_hype_after_the_source_lines_is_still_caught(self):
        text = GOOD.rstrip("\n") + "\nThis stock is a sure thing and cannot lose.\n"
        self.assertIn("R9", codes(text))

    def test_source_lines_themselves_are_not_scanned_for_hype(self):
        text = GOOD.replace("Example Corp 424B4 · filed", "Example Corp guarantee agreement 424B4 · filed")
        self.assertNotIn("R9", codes(text))


class TableHoleTest(unittest.TestCase):
    def test_row_without_a_leading_pipe_is_still_a_table_row(self):
        self.assertIn("R6", codes(GOOD.replace("## Rejected\n", "## Rejected\nExample Corp | $27.50 | Payroll | 41% [S4]\n")))

    def test_table_without_any_outer_pipes_is_checked_cell_by_cell(self):
        text = with_section("Series | Latest\n---|---\nDGS10 | 4.85\n")
        self.assertIn("R6", codes(text))
        self.assertNotIn("R6", codes(with_section("All figures in this table are from [S2].\n\nSeries | Latest\n---|---\nDGS10 | 4.85\n")))

    def test_second_as_of_line_is_checked_like_any_other_line(self):
        self.assertIn("R7", codes(GOOD.replace("As of: 2026-11-29\n", "As of: 2026-11-29\nAs of: revenue grew 300%\n")))

    def test_two_tables_stacked_under_one_source_line_are_not_both_exempt(self):
        body = ("All figures in this table are from [S2].\n| A | B |\n|---|---|\n| x | 2 |\n"
                "| C | D |\n|---|---|\n| y | $900M |\n")
        self.assertIn("R6", codes(with_section(body)))

    def test_candidate_and_rejected_titles_keep_the_per_cell_rule(self):
        for title in ("Rejected candidates", "Rejected", "Shortlist", "Screen results"):
            text = with_section("All figures in this table are from [S2].\n\n| Company | Evidence |\n|---|---|\n| X | $900M |\n"
                                ).replace("## Backdrop", f"## {title}")
            self.assertIn("R6", codes(text), title)

    def test_horizontal_rule_is_not_a_table(self):
        self.assertNotIn("R6", codes(with_line("---")))


class SourceListTest(unittest.TestCase):
    def test_short_range_form_names_every_source_in_it(self):
        text = GOOD.replace("[S3]", "[S2-4]", 1)
        self.assertEqual([f.message for f in report_lint.lint(text) if f.code == "R5" and f.level == "FAIL"], [])
        self.assertIn("R5", codes(GOOD.replace("[S3]", "[S2-9]", 1)))    # S6 to S9 are not defined

    def test_report_with_no_source_at_all_fails(self):
        import re
        text = re.sub(r"(?m)^- \[S\d+\].*\n", "", GOOD)
        text = re.sub(r"\[S\d+\]", "(est.)", text)
        self.assertIn("R5", codes(text))

    def test_no_company_passed_above_a_filled_shortlist_is_a_contradiction(self):
        self.assertIn("R11", codes(GOOD.replace("Only 1 company passed the screen.", "No company passed the screen.")))


class ShortlistMatchTest(unittest.TestCase):
    def test_company_block_must_belong_to_a_shortlisted_row(self):
        self.assertIn("R12", codes(GOOD.replace("### 1. Example Corp (EXMP)", "### 1. Other Corp (OTHR)")))

    def test_block_found_by_ticker_or_by_company_name(self):
        self.assertNotIn("R12", codes(GOOD.replace("### 1. Example Corp (EXMP)", "### 1. Example Corporation")))
        self.assertNotIn("R12", codes(GOOD.replace("### 1. Example Corp (EXMP)", "### 1. EXMP")))


class SlowInputTest(unittest.TestCase):
    def test_huge_token_in_a_cell_is_refused_quickly(self):
        import time
        text = GOOD.replace("| Payroll software |", "| " + "x" * 80000 + " |")
        start = time.monotonic()
        self.assertIn("R6", codes(text))
        self.assertLess(time.monotonic() - start, 5)

    def test_many_unclosed_estimate_marks_are_scanned_quickly(self):
        import time
        text = with_line("- " + "(est. 5% " * 2000)
        start = time.monotonic()
        report_lint.lint(text)
        self.assertLess(time.monotonic() - start, 5)

    def test_long_line_of_normal_text_is_scanned_quickly(self):
        import time
        text = with_line("- " + "Revenue grew 41% [S4]; " * 800)
        start = time.monotonic()
        report_lint.lint(text)
        self.assertLess(time.monotonic() - start, 5)


class CommandLineTest(unittest.TestCase):
    def test_exit_code_is_zero_for_a_clean_report(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.md"
            path.write_text(GOOD, encoding="utf-8")
            self.assertEqual(report_lint.main([str(path)]), 0)

    def test_exit_code_is_one_when_a_rule_fails(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.md"
            path.write_text(GOOD.replace("| $27.50 [S3] |", "| $27.50 |"), encoding="utf-8")
            self.assertEqual(report_lint.main([str(path)]), 1)

    def test_missing_file_gives_exit_code_two(self):
        self.assertEqual(report_lint.main(["does-not-exist-anywhere.md"]), 2)


if __name__ == "__main__":
    unittest.main()
