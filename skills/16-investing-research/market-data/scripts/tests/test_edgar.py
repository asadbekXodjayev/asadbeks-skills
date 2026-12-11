"""Tests for edgar.py (pure parsing; network calls are exercised live). Run: python -I tests/test_edgar.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import edgar  # noqa: E402

HTML = """<html><head><title>424B4</title><style>p{color:red}</style></head><body>
<script>var hidden = 1;</script>
<P ALIGN="center"><B><A NAME="toc"></A>TABLE OF CONTENTS</B></P>
<table><tr><td>Risk Factors</td><td>14</td></tr><tr><td>Use of Proceeds</td><td>91</td></tr></table>
<P ALIGN="center"><B><A NAME="r1"></A>RISK FACTORS </B></P>
<p>Our auditor has expressed substantial doubt about our ability to continue as a going
concern.</p>
<P><B>USE OF PROCEEDS </B></P>
<p>We estimate net proceeds of approximately $155.6&nbsp;million. We will not receive any proceeds from
shares sold by the selling shareholders&#8230;</p>
<table><tr><th>Name</th><th>Shares</th></tr><tr><td>Fund A</td><td>1,000</td></tr></table>
<P><B>Shares Eligible for Future Sale</B></P>
<p>Our directors have agreed to a lock-up for a period of 180 days after the date of this prospectus.</p>
<P><B>UNDERWRITING</B></P>
</body></html>"""

FORM_INDEX = """Description:           Daily Index of EDGAR Dissemination Feed by Form Type
Last Data Received:    Nov 25, 2026

Form Type   Company Name                                                  CIK         Date Filed  File Name
---------------------------------------------------------------------------------------------------------
1-A              TV Channels Network Inc.                                      1952670     20261125    edgar/data/1952670/0001952670-26-000026.txt
424B4            Example Bio Group AG                                          2145089     20261125    edgar/data/2145089/0001193125-26-461203.txt
EFFECT           Azora Therapeutics, Inc. (DE)                                 1513525     20261124    edgar/data/1513525/9999999995-26-003617.txt
F-1/A            Soon Holdings Ltd                                             2047148     20261125    edgar/data/2047148/0001193125-26-470000.txt
S-1              Listed Already Corp                                           320193      20261125    edgar/data/320193/0000320193-26-000111.txt
S-1              Soon Holdings Ltd                                             2047148     20261101    edgar/data/2047148/0001193125-26-440000.txt
SCHEDULE 13D     Example Bio Group AG                                          2145089     20261125    edgar/data/2145089/0000947871-26-001045.txt
RW               Gone Away, Inc.                                               1999999     20261125    edgar/data/1999999/0001999999-26-000002.txt
S-1/A            Nearly There Corp                                             1888888     20261120    edgar/data/1888888/0001193125-26-465000.txt
EFFECT           Nearly There Corp                                             1888888     20261124    edgar/data/1888888/9999999995-26-003620.txt
8-A12B           Some Listed Notes Corp                                        1777777     20261124    edgar/data/1777777/0001777777-26-000009.txt
S-1              Coin Basket ETF Trust                                         1666666     20261124    edgar/data/1666666/0001666666-26-000003.txt
S-1              Spirit Europa Acquisition Corp                                1555555     20261124    edgar/data/1555555/0001555555-26-000004.txt
"""

SUBMISSIONS = {"cik": "2145089", "name": "EXAMPLE BIO GROUP AG", "tickers": ["EXMP"], "exchanges": ["Nasdaq"],
               "sicDescription": "Biological Products", "filings": {"recent": {
                   "accessionNumber": ["0000947871-26-001039", "0001193125-26-461203", "0001193125-26-452536", "0001193125-26-430315"],
                   "filingDate": ["2026-11-18", "2026-11-16", "2026-11-09", "2026-10-23"],
                   "form": ["4", "424B4", "F-1/A", "F-1"],
                   "primaryDocument": ["xslF345X06/ownership.xml", "d111653d424b4.htm", "d111653df1a.htm", "d111653df1.htm"],
                   "primaryDocDescription": ["", "424B4", "F-1/A", "F-1"],
                   "size": [22401, 8698747, 10329008, 10742339]}}}

TICKERS = {"0": {"cik_str": 320193, "ticker": "AAPL", "title": "Apple Inc."},
           "1": {"cik_str": 2145089, "ticker": "EXMP", "title": "EXAMPLE BIO GROUP AG"},
           "2": {"cik_str": 1806540, "ticker": "LYCA", "title": "Lycia Therapeutics, Inc."}}

SEARCH_ONE = """<?xml version="1.0" encoding="ISO-8859-1" ?><feed xmlns="http://www.w3.org/2005/Atom">
<company-info><assigned-sic-desc>PHARMACEUTICAL PREPARATIONS</assigned-sic-desc><cik>0001806540</cik>
<conformed-name>Lycia Therapeutics, Inc.</conformed-name><state-of-incorporation>DE</state-of-incorporation></company-info>
<entry><title>424B4</title></entry></feed>"""

SEARCH_MANY = """<?xml version="1.0" encoding="ISO-8859-1" ?><feed xmlns="http://www.w3.org/2005/Atom">
<entry><content type="text/xml"><company-info><cik>0001350658</cik><name>Aspen 120 LLC</name><state>NV</state></company-info></content></entry>
<entry><content type="text/xml"><company-info><cik>0001111111</cik><name>Aspen Neuroscience, Inc.</name><state>CA</state></company-info></content></entry>
</feed>"""

FACTS = {"cik": 1, "entityName": "Example Corp", "facts": {
    "us-gaap": {
        "Revenues": {"units": {"USD": [
            {"start": "2019-01-01", "end": "2019-12-31", "val": 5, "fy": 2019, "fp": "FY", "form": "S-1", "filed": "2020-03-01"}]}},
        "RevenueFromContractWithCustomerExcludingAssessedTax": {"units": {"USD": [
            {"start": "2023-01-01", "end": "2023-12-31", "val": 100, "fy": 2024, "fp": "FY", "form": "S-1", "filed": "2025-03-01"},
            {"start": "2024-01-01", "end": "2024-12-31", "val": 141, "fy": 2024, "fp": "FY", "form": "S-1", "filed": "2025-03-01"},
            {"start": "2024-01-01", "end": "2024-12-31", "val": 141, "fy": 2025, "fp": "Q1", "form": "10-Q", "filed": "2025-05-10"},
            {"start": "2024-01-01", "end": "2024-03-31", "val": 30, "fy": 2025, "fp": "Q1", "form": "10-Q", "filed": "2025-05-10"},
            {"start": "2025-01-01", "end": "2025-03-31", "val": 45, "fy": 2025, "fp": "Q1", "form": "10-Q", "filed": "2025-05-10"}]}},
        "NetIncomeLoss": {"units": {"USD": [
            {"start": "2023-01-01", "end": "2023-12-31", "val": -40, "fy": 2024, "fp": "FY", "form": "S-1", "filed": "2025-03-01"},
            {"start": "2024-01-01", "end": "2024-12-31", "val": -20, "fy": 2024, "fp": "FY", "form": "S-1", "filed": "2025-03-01"}]}},
        "CashAndCashEquivalentsAtCarryingValue": {"units": {"USD": [
            {"end": "2024-12-31", "val": 300, "fy": 2024, "fp": "FY", "form": "S-1", "filed": "2025-03-01"},
            {"end": "2025-03-31", "val": 280, "fy": 2025, "fp": "Q1", "form": "10-Q", "filed": "2025-05-10"}]}}},
    "dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": [
        {"end": "2025-04-30", "val": 50000000, "fy": 2025, "fp": "Q1", "form": "10-Q", "filed": "2025-05-10"}]}}}}}

FORM4 = """<?xml version="1.0"?><ownershipDocument><documentType>4</documentType>
<periodOfReport>2026-11-16</periodOfReport>
<issuer><issuerCik>0002145089</issuerCik><issuerName>Example Bio Group AG</issuerName><issuerTradingSymbol>EXMP</issuerTradingSymbol></issuer>
<reportingOwner><reportingOwnerId><rptOwnerCik>0001361712</rptOwnerCik><rptOwnerName>Fund A | L.P.</rptOwnerName></reportingOwnerId>
<reportingOwnerRelationship><isDirector>1</isDirector><isOfficer>0</isOfficer><isTenPercentOwner>1</isTenPercentOwner></reportingOwnerRelationship></reportingOwner>
<nonDerivativeTable>
<nonDerivativeTransaction><securityTitle><value>Common Shares</value></securityTitle>
<transactionDate><value>2026-11-16</value></transactionDate>
<transactionCoding><transactionFormType>4</transactionFormType><transactionCode>P</transactionCode></transactionCoding>
<transactionAmounts><transactionShares><value>100000</value></transactionShares>
<transactionPricePerShare><value>17.00</value></transactionPricePerShare>
<transactionAcquiredDisposedCode><value>A</value></transactionAcquiredDisposedCode></transactionAmounts>
<postTransactionAmounts><sharesOwnedFollowingTransaction><value>5100000</value></sharesOwnedFollowingTransaction></postTransactionAmounts>
</nonDerivativeTransaction>
<nonDerivativeTransaction><securityTitle><value>Common Shares</value></securityTitle>
<transactionDate><value>2026-11-17</value></transactionDate>
<transactionCoding><transactionCode>S</transactionCode></transactionCoding>
<transactionAmounts><transactionShares><value>2000</value></transactionShares>
<transactionPricePerShare><value>25.50</value></transactionPricePerShare>
<transactionAcquiredDisposedCode><value>D</value></transactionAcquiredDisposedCode></transactionAmounts>
<postTransactionAmounts><sharesOwnedFollowingTransaction><value>5098000</value></sharesOwnedFollowingTransaction></postTransactionAmounts>
</nonDerivativeTransaction>
</nonDerivativeTable></ownershipDocument>"""


class HtmlToTextTest(unittest.TestCase):
    def setUp(self):
        self.lines = edgar.html_to_text(HTML)

    def test_script_style_and_title_are_dropped(self):
        joined = "\n".join(self.lines)
        self.assertNotIn("hidden", joined)
        self.assertNotIn("color:red", joined)

    def test_headings_become_their_own_lines(self):
        self.assertIn("RISK FACTORS", self.lines)
        self.assertIn("USE OF PROCEEDS", self.lines)

    def test_paragraph_broken_across_source_lines_is_joined(self):
        self.assertIn("Our auditor has expressed substantial doubt about our ability to continue as a going concern.",
                      self.lines)

    def test_entities_are_decoded_and_nbsp_becomes_a_space(self):
        self.assertTrue(any("$155.6 million" in line for line in self.lines))

    def test_table_cells_are_joined_with_a_separator(self):
        self.assertIn("Name | Shares", self.lines)
        self.assertIn("Fund A | 1,000", self.lines)

    def test_very_long_paragraph_is_wrapped(self):
        lines = edgar.html_to_text("<p>" + "word " * 400 + "</p>")
        self.assertGreater(len(lines), 1)
        self.assertTrue(all(len(line) <= edgar.WRAP for line in lines))

    def test_unclosed_style_block_does_not_swallow_the_rest(self):
        lines = edgar.html_to_text("<body><style>p{color:red}<p>Visible text one</p><p>Visible text two</p></body>")
        self.assertIn("Visible text two", " ".join(lines))

    def test_unclosed_head_does_not_swallow_the_rest(self):
        lines = edgar.html_to_text("<html><head><title>T</title><p>First paragraph</p><p>Second paragraph</p>")
        self.assertIn("Second paragraph", " ".join(lines))

    def test_preformatted_text_keeps_its_lines(self):
        lines = edgar.html_to_text("<body><pre>Line one\nLine two\n   Line three</pre></body>")
        self.assertEqual(lines, ["Line one", "Line two", "Line three"])

    def test_plain_text_filing_keeps_its_lines(self):
        lines = edgar.html_to_text("RISK FACTORS\nOur auditor has doubts.\n\nUSE OF PROCEEDS\n")
        self.assertEqual(lines, ["RISK FACTORS", "Our auditor has doubts.", "USE OF PROCEEDS"])

    def test_inline_xbrl_header_is_dropped(self):
        lines = edgar.html_to_text("<body><ix:header><ix:hidden>secret-fact</ix:hidden></ix:header><p>Visible</p></body>")
        self.assertEqual(lines, ["Visible"])

    def test_unclosed_title_does_not_swallow_the_rest(self):
        lines = edgar.html_to_text("<html><head><title>T<body><p>First paragraph</p><p>Second paragraph</p></body>")
        self.assertEqual(lines, ["First paragraph", "Second paragraph"])

    def test_soft_hyphen_and_zero_width_characters_do_not_split_words(self):
        # Filing agents put soft hyphens inside long words; a split word would hide it from the wording scan.
        lines = edgar.html_to_text("<p>substan­tial doubt about our abil​ity to continue as a go⁠ing concern</p>")
        self.assertEqual(lines, ["substantial doubt about our ability to continue as a going concern"])

    def test_footnote_mark_does_not_merge_into_the_number_before_it(self):
        lines = edgar.html_to_text("<p>Revenue of $12.5<sup>1</sup> million and 40<sub>2</sub> units</p>")
        self.assertEqual(lines, ["Revenue of $12.5 ^1 million and 40 2 units"])

    def test_latin_ligatures_are_spelled_out(self):
        self.assertEqual(edgar.html_to_text("<p>signiﬁcant deﬁciency</p>"), ["significant deficiency"])


class DocumentTest(unittest.TestCase):
    def test_utf8_document_is_decoded_as_utf8(self):
        self.assertEqual(edgar.decode_document("management’s €5".encode("utf-8")), "management’s €5")

    def test_older_windows_encoded_document_keeps_its_apostrophes(self):
        self.assertEqual(edgar.decode_document("management’s discussion".encode("cp1252")), "management’s discussion")

    def test_document_without_readable_text_is_refused(self):
        # An empty text file in the cache would later read as "no red-flag wording found".
        for raw in (b"", b"<html><head><title>x</title></head><body>   </body></html>", b"\x00\x01\x02"):
            with self.assertRaises(edgar.FetchError):
                edgar.prospectus_lines(raw)

    def test_data_file_keeps_the_name_of_each_value(self):
        # A Schedule 13G is filed as XML: bare values ("13.5") would not say what they measure.
        raw = (b'<?xml version="1.0"?><edgarSubmission xmlns="http://www.sec.gov/edgar/schedule13g"><formData>'
               b"<reportingPerson><reportingPersonName>FMR LLC</reportingPersonName>"
               b"<classPercent>13.5</classPercent><note> </note></reportingPerson></formData></edgarSubmission>")
        self.assertEqual(edgar.prospectus_lines(raw), ["reportingPerson > reportingPersonName: FMR LLC",
                                                       "reportingPerson > classPercent: 13.5"])

    def test_web_page_that_declares_itself_xml_is_still_read_as_a_page(self):
        raw = b"<?xml version='1.0' encoding='ASCII'?><html xmlns='http://www.w3.org/1999/xhtml'><body><p>RISK FACTORS</p></body></html>"
        self.assertEqual(edgar.prospectus_lines(raw), ["RISK FACTORS"])

    def test_data_file_that_cannot_be_parsed_falls_back_to_plain_text(self):
        raw = b'<?xml version="1.0"?><doc><name>FMR LLC</name><broken></doc>'
        self.assertIn("FMR LLC", " ".join(edgar.prospectus_lines(raw)))

    def test_data_file_values_are_made_table_safe(self):
        raw = b'<?xml version="1.0"?><doc><owner><name>Fund | A\xe2\x80\xae</name></owner></doc>'
        self.assertEqual(edgar.prospectus_lines(raw), ["owner > name: Fund / A"])

    def test_document_with_text_gives_lines(self):
        self.assertEqual(edgar.prospectus_lines(b"<p>RISK FACTORS</p><p>We lose money.</p>"), ["RISK FACTORS", "We lose money."])


class SectionTest(unittest.TestCase):
    def setUp(self):
        self.lines = edgar.html_to_text(HTML)
        self.found = edgar.find_sections(self.lines)

    def test_body_heading_is_located_by_line_number(self):
        line_no = self.found["Risk factors"][0]
        self.assertEqual(self.lines[line_no - 1], "RISK FACTORS")

    def test_contents_table_row_is_not_mistaken_for_the_heading(self):
        self.assertEqual(len(self.found["Risk factors"]), 1)

    def test_heading_match_ignores_case(self):
        self.assertIn("Shares eligible for future sale", self.found)

    def test_missing_section_is_absent(self):
        self.assertNotIn("Dilution", self.found)

    def test_heading_split_across_two_lines_is_still_found(self):
        found = edgar.find_sections(["MANAGEMENT’S DISCUSSION AND ANALYSIS OF FINANCIAL CONDITION",
                                     "AND RESULTS OF OPERATIONS"])
        self.assertEqual(found["MD&A"], [1])

    def test_holders_heading_is_found_in_singular_and_plural(self):
        # One holder (a parent company selling in a split-off) gives a singular title.
        for title in ("PRINCIPAL STOCKHOLDER", "Principal Stockholders", "Principal Shareholder", "PRINCIPAL AND SELLING STOCKHOLDERS",
                      "Selling Stockholder", "Selling Shareholders"):
            self.assertEqual(edgar.find_sections([title]).get("Principal and selling holders"), [1], title)

    def test_heading_is_found_whatever_mark_stands_for_the_apostrophe(self):
        for mark in ("'", "’", "‘", "`", "´", "�", ""):
            found = edgar.find_sections([f"Management{mark}s Discussion and Analysis of Financial Condition "
                                         "and Results of Operations"])
            self.assertEqual(found.get("MD&A"), [1], repr(mark))


class FlagTest(unittest.TestCase):
    def setUp(self):
        self.lines = edgar.html_to_text(HTML)
        self.flags = {group: (count, hits) for group, count, hits in edgar.scan_flags(self.lines)}

    def test_going_concern_language_is_found_with_its_line(self):
        count, hits = self.flags["Going concern"]
        self.assertEqual(count, 1)
        self.assertIn("substantial doubt", self.lines[hits[0][0] - 1])

    def test_selling_holder_language_is_found(self):
        self.assertGreaterEqual(self.flags["Selling holders"][0], 1)

    def test_lockup_language_is_found(self):
        self.assertGreaterEqual(self.flags["Lock-up terms"][0], 1)

    def test_group_without_hits_is_reported_as_zero(self):
        self.assertEqual(self.flags["Variable interest entity / offshore structure"][0], 0)

    def test_hits_per_group_are_capped_but_the_count_is_not(self):
        lines = ["material weakness in internal control"] * 20
        flags = {g: (c, h) for g, c, h in edgar.scan_flags(lines, max_hits=3)}
        self.assertEqual(flags["Controls and restatements"][0], 20)
        self.assertEqual(len(flags["Controls and restatements"][1]), 3)

    def test_amended_and_restated_documents_are_not_restatements(self):
        counts = {g: c for g, c, h in edgar.scan_flags(["our Amended and Restated 2025 Equity Incentive Plan",
                                                        "we restated our financial statements"])}
        self.assertEqual(counts["Controls and restatements"], 1)

    def test_amendment_and_restatement_of_articles_is_not_a_restatement(self):
        counts = {g: c for g, c, h in edgar.scan_flags(["the amendment and restatement of our articles of association"])}
        self.assertEqual(counts["Controls and restatements"], 0)

    def test_strongest_wording_is_listed_first(self):
        lines = ["Going Concern", "prepared on a going concern basis",
                 "there is substantial doubt about our ability to continue"]
        hits = next(h for g, c, h in edgar.scan_flags(lines, max_hits=1) if g == "Going concern")
        self.assertEqual(hits[0][0], 3)

    def test_auditor_is_named_from_the_experts_paragraph_and_the_signature(self):
        lines = ["have been audited by Ernst & Young AG, independent registered public accounting firm",
                 "/s/ Ernst & Young AG", "/s/ Jane Doe", "the statements were audited by the predecessor"]
        count = next(c for g, c, h in edgar.scan_flags(lines) if g == "Auditor named")
        self.assertEqual(count, 2)

    def test_registration_rights_after_180_days_are_not_lockup_terms(self):
        lines = ["At any time after 180 days following the effective date, such holders are entitled to registration rights"]
        self.assertEqual(next(c for g, c, h in edgar.scan_flags(lines) if g == "Lock-up terms"), 0)

    def test_lockup_line_with_the_day_count_is_listed_first(self):
        lines = ["see the lock-up agreements described below", "lock-up agreements for a period of 180 days after the date"]
        hits = next(h for g, c, h in edgar.scan_flags(lines, max_hits=1) if g == "Lock-up terms")
        self.assertEqual(hits[0][0], 2)

    def test_demand_proceeds_and_mechanics_groups_exist(self):
        groups = [g for g, c, h in edgar.scan_flags(["x"])]
        for name in ("Demand signals", "Use of proceeds", "Offering mechanics"):
            self.assertIn(name, groups)

    def test_snippets_are_length_capped(self):
        flags = edgar.scan_flags(["going concern " + "x" * 2000])
        snippet = next(h for g, c, h in flags if g == "Going concern")[0][1]
        self.assertLessEqual(len(snippet), edgar.SNIPPET)


class FilingRowsTest(unittest.TestCase):
    def setUp(self):
        self.rows = edgar.filing_rows(SUBMISSIONS)

    def test_rows_carry_form_date_and_archive_url(self):
        row = next(r for r in self.rows if r["form"] == "424B4")
        self.assertEqual(row["date"], "2026-11-16")
        self.assertEqual(row["url"], "https://www.sec.gov/Archives/edgar/data/2145089/000119312526461203/d111653d424b4.htm")

    def test_ownership_form_links_to_the_raw_xml_not_the_styled_view(self):
        row = next(r for r in self.rows if r["form"] == "4")
        self.assertEqual(row["url"], "https://www.sec.gov/Archives/edgar/data/2145089/000094787126001039/ownership.xml")

    def test_forms_filter_and_since_filter(self):
        only = edgar.filter_rows(self.rows, forms={"F-1", "F-1/A"}, since="2026-11-01")
        self.assertEqual([r["form"] for r in only], ["F-1/A"])

    def test_final_prospectus_is_preferred_over_the_registration_statement(self):
        self.assertEqual(edgar.pick_prospectus(self.rows)["form"], "424B4")

    def test_latest_amendment_is_used_before_pricing(self):
        before = [r for r in self.rows if r["form"] != "424B4"]
        picked = edgar.pick_prospectus(before)
        self.assertEqual((picked["form"], picked["date"]), ("F-1/A", "2026-11-09"))

    def test_no_prospectus_gives_none(self):
        self.assertIsNone(edgar.pick_prospectus([r for r in self.rows if r["form"] == "4"]))

    def test_form_and_date_fields_are_made_table_safe(self):
        hostile = dict(SUBMISSIONS, filings={"recent": {
            "accessionNumber": ["0001193125-26-461203"], "filingDate": ["2026-11-16|x‮"],
            "form": ["424B4 | **bold** ​"], "primaryDocument": ["d.htm"]}})
        row = edgar.filing_rows(hostile)[0]
        self.assertEqual(row["date"], "2026-11-16")
        self.assertEqual(row["form"], "424B4 / **bold**")

    def test_response_that_is_not_an_object_is_refused(self):
        for broken in ([], "text", {"cik": "2145089", "filings": []}, {"cik": "2145089"},
                       {"cik": "2145089", "filings": {"recent": {}}}, {"message": "Forbidden"}):
            with self.assertRaises(edgar.FetchError):
                edgar.filing_rows(broken)

    def test_lists_of_unequal_length_are_refused(self):
        broken = dict(SUBMISSIONS, filings={"recent": {
            "form": ["S-1", "S-1/A"], "accessionNumber": ["0001193125-26-461203"],
            "filingDate": ["2026-11-16"], "primaryDocument": ["d.htm"]}})
        with self.assertRaises(edgar.FetchError):
            edgar.filing_rows(broken)


class CikTest(unittest.TestCase):
    def test_digits_with_or_without_padding(self):
        self.assertEqual(edgar.norm_cik("0002145089"), 2145089)
        self.assertEqual(edgar.norm_cik(2145089), 2145089)

    def test_non_numeric_or_overlong_cik_is_rejected(self):
        for bad in ("EXMP", "12345678901", "-5", "", "12 34"):
            with self.assertRaises(ValueError):
                edgar.norm_cik(bad)


class FormIndexTest(unittest.TestCase):
    def setUp(self):
        self.rows = edgar.parse_form_index(FORM_INDEX)

    def test_every_data_line_is_parsed(self):
        self.assertEqual(len(self.rows), 13)

    def test_exchange_registration_alone_does_not_make_a_company_an_ipo_candidate(self):
        # ETF share classes and listed notes file 8-A12B too.
        self.assertNotIn(1777777, [p["cik"] for p in edgar.pipeline(self.rows, listed_ciks=set())])

    def test_pipeline_hints_at_funds_and_spacs_by_name(self):
        pipeline = {p["cik"]: p for p in edgar.pipeline(self.rows, listed_ciks=set())}
        self.assertEqual(pipeline[1666666]["kind"], "fund or trust")
        self.assertEqual(pipeline[1555555]["kind"], "SPAC")
        self.assertEqual(pipeline[2047148]["kind"], "")

    def test_fields_of_a_simple_row(self):
        row = next(r for r in self.rows if r["form"] == "424B4")
        self.assertEqual((row["company"], row["cik"], row["date"]), ("Example Bio Group AG", 2145089, "2026-11-25"))
        self.assertEqual(row["url"], "https://www.sec.gov/Archives/edgar/data/2145089/0001193125-26-461203.txt")

    def test_form_type_containing_a_space(self):
        self.assertIn("SCHEDULE 13D", [r["form"] for r in self.rows])

    def test_form_field_is_made_table_safe(self):
        line = "S-1|x            Odd Corp                                                      1234567     20261124    edgar/data/1234567/0001234567-26-000001.txt"
        self.assertEqual(edgar.parse_form_index(line)[0]["form"], "S-1/x")

    def test_company_name_with_commas_and_brackets(self):
        self.assertIn("Azora Therapeutics, Inc. (DE)", [r["company"] for r in self.rows])

    def test_pipeline_groups_by_company_and_names_the_stage(self):
        pipeline = {p["cik"]: p for p in edgar.pipeline(self.rows, listed_ciks={320193})}
        self.assertEqual(pipeline[2145089]["stage"], "priced")
        self.assertEqual(pipeline[2047148]["stage"], "amending")
        self.assertEqual(pipeline[1999999]["stage"], "withdrawn")
        self.assertEqual(pipeline[1888888]["stage"], "effective")

    def test_effectiveness_notice_alone_does_not_make_a_company_an_ipo_candidate(self):
        # Funds and shelf registrations receive EFFECT notices too.
        self.assertNotIn(1513525, [p["cik"] for p in edgar.pipeline(self.rows, listed_ciks=set())])

    def test_pipeline_marks_registrants_that_are_already_listed(self):
        pipeline = {p["cik"]: p for p in edgar.pipeline(self.rows, listed_ciks={320193})}
        self.assertTrue(pipeline[320193]["already_listed"])
        self.assertFalse(pipeline[2047148]["already_listed"])

    def test_pipeline_ignores_forms_outside_the_ipo_trail(self):
        self.assertNotIn(1952670, [p["cik"] for p in edgar.pipeline(self.rows, listed_ciks=set())])


class LookupTest(unittest.TestCase):
    def test_exact_ticker_match_comes_first(self):
        self.assertEqual(edgar.match_tickers(TICKERS, "exmp")[0]["cik"], 2145089)

    def test_name_fragment_matches_title(self):
        self.assertEqual([m["ticker"] for m in edgar.match_tickers(TICKERS, "lycia")], ["LYCA"])

    def test_no_match_gives_empty_list(self):
        self.assertEqual(edgar.match_tickers(TICKERS, "zzzz"), [])

    def test_ticker_text_is_made_table_safe(self):
        hostile = {"0": {"cik_str": 1, "ticker": "EV|IL‮", "title": "Evil Corp"}}
        self.assertEqual(edgar.match_tickers(hostile, "evil")[0]["ticker"], "EV/IL")

    def test_ticker_file_with_a_wrong_structure_is_refused(self):
        for broken in ([1, 2], {}, {"0": {"ticker": "X"}}, {"0": "text"},
                       {"0": {"cik_str": "abc", "ticker": "X", "title": "x"}}):
            with self.assertRaises(edgar.FetchError):
                edgar.match_tickers(broken, "x")
            with self.assertRaises(edgar.FetchError):
                edgar.ticker_map(broken)

    def test_ticker_map_gives_the_company_number_per_ticker(self):
        self.assertEqual(edgar.ticker_map(TICKERS)["LYCA"], 1806540)

    def test_single_company_search_result(self):
        self.assertEqual(edgar.parse_company_search(SEARCH_ONE),
                         [{"cik": 1806540, "name": "Lycia Therapeutics, Inc.", "state": "DE"}])

    def test_multiple_company_search_results(self):
        found = edgar.parse_company_search(SEARCH_MANY)
        self.assertEqual([c["cik"] for c in found], [1350658, 1111111])
        self.assertEqual(found[1]["name"], "Aspen Neuroscience, Inc.")

    def test_document_with_entity_declarations_is_refused(self):
        with self.assertRaises(edgar.FetchError):
            edgar.parse_company_search('<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "b">]><feed/>')


class FactsTest(unittest.TestCase):
    def setUp(self):
        self.summary = edgar.summarize_facts(FACTS)
        self.revenue = self.summary["metrics"]["Revenue"]

    def test_most_recent_revenue_tag_is_chosen(self):
        self.assertEqual(self.revenue["tag"], "RevenueFromContractWithCustomerExcludingAssessedTax")

    def test_annual_rows_are_deduplicated_and_ordered(self):
        self.assertEqual([(r["end"], r["val"]) for r in self.revenue["annual"]],
                         [("2023-12-31", 100), ("2024-12-31", 141)])

    def test_annual_growth_is_computed_from_consecutive_years(self):
        self.assertAlmostEqual(self.revenue["yoy_annual_pct"], 41.0)

    def test_quarter_growth_compares_with_the_same_quarter_a_year_earlier(self):
        self.assertAlmostEqual(self.revenue["yoy_quarter_pct"], 50.0)

    def test_each_value_cites_the_latest_filing_that_reported_the_period(self):
        # A later filing can restate a period, so the newest report of it is the one to cite.
        self.assertEqual((self.revenue["annual"][-1]["form"], self.revenue["annual"][-1]["filed"]), ("10-Q", "2025-05-10"))
        self.assertEqual((self.revenue["annual"][0]["form"], self.revenue["annual"][0]["filed"]), ("S-1", "2025-03-01"))

    def test_growth_is_not_computed_from_a_negative_base(self):
        self.assertIsNone(self.summary["metrics"]["Net income"]["yoy_annual_pct"])

    def test_annual_growth_is_not_computed_across_a_gap_of_years(self):
        gap = {"entityName": "X", "facts": {"us-gaap": {"Revenues": {"units": {"USD": [
            {"start": "2021-01-01", "end": "2021-12-31", "val": 100e6, "form": "10-K", "filed": "2022-03-01"},
            {"start": "2024-01-01", "end": "2024-12-31", "val": 400e6, "form": "10-K", "filed": "2025-03-01"}]}}}}}
        self.assertIsNone(edgar.summarize_facts(gap)["metrics"]["Revenue"]["yoy_annual_pct"])

    def test_facts_with_a_wrong_structure_are_refused(self):
        def revenue(rows):
            return {"entityName": "X", "facts": {"us-gaap": {"Revenues": {"units": {"USD": rows}}}}}
        for broken in ([], "text", {"entityName": "X"}, {"message": "Forbidden"}, revenue(["text"]),
                       revenue([{"start": "x", "end": "2024-12-31", "val": 1}]),
                       revenue([{"start": "2024-01-01", "end": "2024-12-31", "val": "a lot"},
                                {"start": "2023-01-01", "end": "2023-12-31", "val": 5}])):
            with self.assertRaises(edgar.FetchError):
                edgar.summarize_facts(broken)

    def test_annual_growth_allows_a_53_week_year(self):
        weeks = {"entityName": "X", "facts": {"us-gaap": {"Revenues": {"units": {"USD": [
            {"start": "2024-04-27", "end": "2025-04-25", "val": 100e6, "form": "10-K", "filed": "2025-06-01"},
            {"start": "2025-04-26", "end": "2026-05-01", "val": 120e6, "form": "10-K", "filed": "2026-06-01"}]}}}}}
        self.assertAlmostEqual(edgar.summarize_facts(weeks)["metrics"]["Revenue"]["yoy_annual_pct"], 20.0)

    def test_growth_is_not_computed_when_a_positive_figure_turns_negative(self):
        flow = {"entityName": "X", "facts": {"us-gaap": {"NetCashProvidedByUsedInOperatingActivities": {"units": {"USD": [
            {"start": "2023-01-01", "end": "2023-12-31", "val": 140, "form": "10-K", "filed": "2024-03-01"},
            {"start": "2024-01-01", "end": "2024-12-31", "val": -197, "form": "10-K", "filed": "2025-03-01"}]}}}}}
        self.assertIsNone(edgar.summarize_facts(flow)["metrics"]["Operating cash flow"]["yoy_annual_pct"])

    def test_point_in_time_values_keep_the_latest(self):
        self.assertEqual(self.summary["metrics"]["Cash"]["latest"]["val"], 280)
        self.assertEqual(self.summary["metrics"]["Shares outstanding"]["latest"]["val"], 50000000)

    def test_metric_without_data_is_absent(self):
        self.assertNotIn("Gross profit", self.summary["metrics"])

    def test_company_with_only_fee_data_reports_the_registered_offering_amount(self):
        # Before the first periodic report the API holds filing-fee data only.
        fee_only = {"entityName": "Fresh IPO AG", "facts": {"ffd": {"TtlOfferingAmt": {"units": {"USD": [
            {"end": "2026-10-23", "val": 150000000, "form": "F-1", "filed": "2026-10-23"},
            {"end": "2026-11-09", "val": 201250000, "form": "F-1/A", "filed": "2026-11-09"},
            {"end": "2026-11-13", "val": 116234560.8, "form": "S-8", "filed": "2026-11-13"}]}}}}}
        summary = edgar.summarize_facts(fee_only)
        self.assertEqual(summary["metrics"], {})
        self.assertEqual(summary["registered_offering"]["val"], 201250000)

    def test_registered_offering_is_absent_without_fee_data(self):
        self.assertIsNone(self.summary["registered_offering"])


class SearchTest(unittest.TestCase):
    PAYLOAD = {"hits": {"total": {"value": 20, "relation": "eq"}, "hits": [
        {"_id": "0001193125-26-422334:project_alchemy_-_424b4.htm",
         "_source": {"display_names": ["Amaero Inc.  (AMRO)  (CIK 0002141616)"], "form": "424B4",
                     "file_date": "2026-10-15", "ciks": ["0002141616"]}},
        {"_id": "not an id", "_source": {"display_names": ["Odd | Name"], "form": "S-1",
                                         "file_date": "2026-10-16", "ciks": []}}]}}

    def test_rows_carry_date_form_company_and_document_url(self):
        total, rows = edgar.parse_search(self.PAYLOAD)
        self.assertEqual(total, 20)
        self.assertEqual(rows[0], {
            "date": "2026-10-15", "form": "424B4", "company": "Amaero Inc. (AMRO) (CIK 0002141616)", "cik": 2141616,
            "url": "https://www.sec.gov/Archives/edgar/data/2141616/000119312526422334/project_alchemy_-_424b4.htm"})

    def test_hit_without_a_usable_id_or_cik_has_no_url_and_a_cleaned_name(self):
        _, rows = edgar.parse_search(self.PAYLOAD)
        self.assertIsNone(rows[1]["url"])
        self.assertEqual(rows[1]["company"], "Odd / Name")

    def test_empty_result(self):
        self.assertEqual(edgar.parse_search({"hits": {"total": {"value": 0}, "hits": []}}), (0, []))

    def test_search_response_with_a_wrong_structure_is_refused(self):
        for broken in ("text", [1], {}, {"message": "Forbidden"}, {"hits": {"hits": []}},
                       {"hits": {"total": {"value": 1}, "hits": ["x"]}}, {"hits": {"total": {"value": "many"}, "hits": []}}):
            with self.assertRaises(edgar.FetchError):
                edgar.parse_search(broken)

    def test_search_url_quotes_the_phrase_and_carries_the_filters(self):
        url = edgar.search_url("substantial doubt", forms="424B4", since="2026-10-01", until="2026-11-29")
        self.assertEqual(url, "https://efts.sec.gov/LATEST/search-index?q=%22substantial%20doubt%22&forms=424B4"
                              "&dateRange=custom&startdt=2026-10-01&enddt=2026-11-29")

    def test_search_inputs_are_validated(self):
        for phrase in ("", "x" * 200, 'say "hi"', "a&b=c"):
            with self.assertRaises(ValueError):
                edgar.search_url(phrase, forms="424B4", since="2026-10-01", until="2026-11-29")
        with self.assertRaises(ValueError):
            edgar.search_url("going concern", forms="424B4;rm", since="2026-10-01", until="2026-11-29")
        with self.assertRaises(ValueError):
            edgar.search_url("going concern", forms="424B4", since="01/10/2026", until="2026-11-29")


class QuarterTest(unittest.TestCase):
    """A 92-day window can touch three calendar quarters; none may be skipped."""

    def test_every_quarter_in_the_window_is_listed(self):
        from datetime import date
        self.assertEqual(edgar.quarters_between(date(2026, 3, 31), date(2026, 7, 1)), [(2026, 1), (2026, 2), (2026, 3)])

    def test_window_across_a_year_end(self):
        from datetime import date
        self.assertEqual(edgar.quarters_between(date(2025, 12, 15), date(2026, 1, 10)), [(2025, 4), (2026, 1)])

    def test_window_inside_one_quarter(self):
        from datetime import date
        self.assertEqual(edgar.quarters_between(date(2026, 11, 1), date(2026, 11, 29)), [(2026, 4)])

    def test_daily_indexes_inside_the_window_are_picked_from_a_listing(self):
        from datetime import date
        listing = {"directory": {"item": [{"name": "form.20261120.idx"}, {"name": "form.20261125.idx"},
                                          {"name": "company.20261125.idx"}, {"name": "form.20261201.idx"},
                                          {"name": "form.20261125.idx.gz"}]}}
        self.assertEqual(edgar.daily_index_names(listing, date(2026, 11, 21), date(2026, 11, 29)),
                         [("20261125", "form.20261125.idx")])

    def test_listing_with_a_wrong_structure_is_refused(self):
        from datetime import date
        for broken in ([], {}, {"directory": {}}, {"directory": "x"}, {"directory": {"item": ["x"]}}):
            with self.assertRaises(edgar.FetchError):
                edgar.daily_index_names(broken, date(2026, 11, 21), date(2026, 11, 29))


class FootnoteMarkTest(unittest.TestCase):
    """A footnote mark glued to a number must not become part of it ("$12.5" + "1" must not read "$12.51")."""

    def test_raised_marks_in_any_markup_are_kept_apart(self):
        for markup in ('<span style="vertical-align:super">1</span>', '<span style="vertical-align: 4pt">1</span>',
                       '<font style="position:relative;top:-3.5pt">1</font>',
                       '<span style="top:-0.4em; position:relative">1</span>', "<sup>1</sup>", "<SUP>1</SUP>"):
            self.assertEqual(edgar.html_to_text(f"<p>$12.5{markup} million</p>"), ["$12.5 ^1 million"], markup)

    def test_internal_footnote_links_are_kept_apart(self):
        self.assertEqual(edgar.html_to_text('<p>$12.5<a href="#fn1">1</a> million</p>'), ["$12.5 1 million"])

    def test_ordinary_inline_markup_does_not_split_a_number_or_a_word(self):
        for markup, expected in (("12<span>,</span>500", "12,500"), ("<font color=\"red\">12</font>.5", "12.5"),
                                 ('Risk <a href="https://example.com/x">Factors</a>', "Risk Factors"),
                                 ('<a name="x"></a>RISK FACTORS', "RISK FACTORS"),
                                 ('<span style="font-weight:bold">RISK</span>FACTORS', "RISKFACTORS")):
            self.assertEqual(edgar.html_to_text(f"<p>{markup}</p>"), [expected], markup)

    def test_nested_inline_tags_close_in_order(self):
        text = edgar.html_to_text('<p>1<span style="vertical-align:super"><span>2</span></span>3 end</p>')
        self.assertEqual(text, ["1 ^2 3 end"])

    def test_unclosed_raised_span_does_not_break_the_next_paragraph(self):
        text = edgar.html_to_text('<p>$5<span style="vertical-align:super">1 million</p><p>next</p>')
        self.assertEqual(text, ["$5 ^1 million", "next"])


class HiddenCharacterEntityTest(unittest.TestCase):
    def test_soft_hyphen_and_zero_width_entities_do_not_split_words(self):
        text = edgar.html_to_text("<p>sub&shy;stantial doubt about go&#8203;ing concern &zwnj;now</p>")
        self.assertEqual(text, ["substantial doubt about going concern now"])


class SilentLossTest(unittest.TestCase):
    """Markup that swallows the rest of a document must be refused, not saved as a short document."""

    @staticmethod
    def document(inject="", at=100, count=2000):
        parts = [f"<p>Paragraph number {i} has some words in it about risk.</p>" for i in range(count)]
        parts.insert(at, inject)
        return ("<html><body>" + "".join(parts) + "</body></html>").encode("utf-8")

    def test_whole_document_is_read(self):
        self.assertEqual(len(edgar.prospectus_lines(self.document())), 2000)

    def test_markup_that_swallows_the_rest_of_the_document_is_refused(self):
        for inject in ("<!-- note ", '<p style="color:red>', "<div class='x", "<![CDATA[ x"):
            with self.assertRaises(edgar.FetchError, msg=inject):
                edgar.prospectus_lines(self.document(inject))

    def test_hidden_blocks_and_styles_do_not_count_as_lost_text(self):
        header = "<ix:header>" + "hidden fact value " * 3000 + "</ix:header>"
        style = "<style>" + "p { color: red } " * 3000 + "</style>"
        body = "".join(f"<p>Paragraph number {i} has some words in it about risk.</p>" for i in range(2000))
        raw = f"<html><head>{style}</head><body>{header}{body}</body></html>".encode("utf-8")
        self.assertEqual(len(edgar.prospectus_lines(raw)), 2000)

    def test_small_document_is_not_judged_by_the_share_of_text_read(self):
        edgar.prospectus_lines(b"<html><body><p>One short paragraph.<!-- note <p>Another one.</p></body></html>")

    def test_error_says_how_much_was_lost(self):
        with self.assertRaises(edgar.FetchError) as caught:
            edgar.prospectus_lines(self.document("<!-- note "))
        self.assertIn("words", str(caught.exception))


class WrappedPhraseTest(unittest.TestCase):
    """The wording scan runs on lines wrapped at a fixed width: a phrase can sit across two of them."""

    @staticmethod
    def counts(lines):
        return {group: count for group, count, _ in edgar.scan_flags(lines)}

    def test_phrase_wrapped_over_two_lines_is_found_once(self):
        lines = ["we will not", "receive any proceeds from this offering", "other text"]
        self.assertEqual(self.counts(lines)["Selling holders"], 1)

    def test_wrapped_wording_is_found_in_other_groups_too(self):
        self.assertEqual(self.counts(["there is a material", "weakness in our controls"])["Controls and restatements"], 1)
        self.assertEqual(self.counts(["the accounting firm was", "dismissed last year"])["Auditor changes"], 1)

    def test_phrase_inside_the_second_line_is_not_counted_twice(self):
        lines = ["first line of text", "substantial doubt about our ability", "last line"]
        self.assertEqual(self.counts(lines)["Going concern"], 1)

    def test_snippet_shows_the_phrase_even_far_into_a_long_line(self):
        long_line = "word " * 120 + "there is substantial doubt about continuing"
        hit = next(hits for group, _, hits in edgar.scan_flags([long_line]) if group == "Going concern")[0]
        self.assertIn("substantial doubt", hit[1])
        self.assertLessEqual(len(hit[1]), edgar.SNIPPET)

    def test_snippet_of_a_wrapped_phrase_shows_both_halves(self):
        hit = next(hits for group, _, hits in edgar.scan_flags(["we will not", "receive any proceeds"])
                   if group == "Selling holders")[0]
        self.assertIn("will not receive any proceeds", hit[1])


class DataFileValueTest(unittest.TestCase):
    def test_long_value_in_a_data_file_is_wrapped_not_cut(self):
        value = " ".join(f"word{i}" for i in range(200))
        raw = f'<?xml version="1.0"?><doc><item><text>{value}</text></item></doc>'.encode("utf-8")
        lines = edgar.prospectus_lines(raw)
        self.assertGreater(len(lines), 1)
        self.assertTrue(all(len(line) <= edgar.WRAP for line in lines))
        self.assertIn("word199", " ".join(lines))


class PeriodLengthTest(unittest.TestCase):
    """A quarter of 98 days is not comparable with one of 91: the extra week inflates the growth."""

    @staticmethod
    def metric(rows):
        facts = {"entityName": "X", "facts": {"us-gaap": {"Revenues": {"units": {"USD": rows}}}}}
        return edgar.summarize_facts(facts)["metrics"]["Revenue"]

    @staticmethod
    def quarter(start, end, value):
        return {"start": start, "end": end, "val": value, "form": "10-Q", "filed": "2026-09-01"}

    def test_quarter_with_an_extra_week_gets_no_growth_figure(self):
        metric = self.metric([self.quarter("2025-04-26", "2025-07-25", 723e6), self.quarter("2026-04-25", "2026-07-31", 843e6)])
        self.assertIsNone(metric["yoy_quarter_pct"])
        self.assertIn("98", metric["yoy_quarter_note"])
        self.assertIn("91", metric["yoy_quarter_note"])

    def test_same_length_quarters_keep_their_growth_and_have_no_note(self):
        metric = self.metric([self.quarter("2025-04-01", "2025-06-30", 100e6), self.quarter("2026-04-01", "2026-06-30", 130e6)])
        self.assertAlmostEqual(metric["yoy_quarter_pct"], 30.0)
        self.assertEqual(metric["yoy_quarter_note"], "")

    def test_year_of_53_weeks_keeps_its_growth_and_says_so(self):
        metric = self.metric([
            {"start": "2024-04-27", "end": "2025-04-25", "val": 100e6, "form": "10-K", "filed": "2025-06-01"},
            {"start": "2025-04-26", "end": "2026-05-01", "val": 120e6, "form": "10-K", "filed": "2026-06-01"}])
        self.assertAlmostEqual(metric["yoy_annual_pct"], 20.0)
        self.assertIn("371", metric["yoy_annual_note"])
        self.assertIn("364", metric["yoy_annual_note"])

    def test_screen_row_carries_both_period_notes(self):
        rows = [{"start": "2024-04-27", "end": "2025-04-25", "val": 100e6, "form": "10-K", "filed": "2025-06-01"},
                {"start": "2025-04-26", "end": "2026-05-01", "val": 120e6, "form": "10-K", "filed": "2026-06-01"},
                self.quarter("2025-04-26", "2025-07-25", 723e6), self.quarter("2026-04-25", "2026-07-31", 843e6)]
        facts = {"entityName": "X", "facts": {"us-gaap": {"Revenues": {"units": {"USD": rows}}}}}
        row = edgar.screen_row("X", 1, "Software", edgar.summarize_facts(facts))
        self.assertIn("371 vs 364 days", row)
        self.assertIn("98 vs 91 days", row)
        self.assertNotIn("+16", row)

    def test_note_names_the_tag_each_figure_was_taken_from(self):
        note = edgar.tags_note(edgar.summarize_facts(FACTS))
        self.assertIn("Revenue: RevenueFromContractWithCustomerExcludingAssessedTax", note)
        self.assertIn("Net income: NetIncomeLoss", note)

    def test_form_and_date_of_a_figure_are_table_safe(self):
        self.assertEqual(edgar.cite({"form": "10-K | x‮", "filed": "2026-01-01​"}), "10-K / x filed 2026-01-01")
        self.assertEqual(edgar.cite({}), "n/a filed n/a")


class IssuerFilterTest(unittest.TestCase):
    """Forms filed under a company's number can be about other issuers (the company as an owner of their shares)."""

    def test_issuer_company_number_is_read(self):
        self.assertEqual(edgar.parse_form4(FORM4)["issuer_cik"], 2145089)

    def test_missing_or_odd_issuer_number_is_none(self):
        self.assertIsNone(edgar.parse_form4(FORM4.replace("0002145089", "abc"))["issuer_cik"])
        self.assertIsNone(edgar.parse_form4(FORM4.replace("<issuerCik>0002145089</issuerCik>", ""))["issuer_cik"])

    def test_forms_for_other_issuers_are_set_aside(self):
        own = edgar.parse_form4(FORM4)
        other = edgar.parse_form4(FORM4.replace("0002145089", "0001067983"))
        unknown = dict(own, issuer_cik=None)
        mine, theirs = edgar.split_by_issuer([own, other, unknown], 2145089)
        self.assertEqual((len(mine), len(theirs)), (2, 1))
        self.assertEqual(theirs[0]["issuer_cik"], 1067983)


class DateOptionTest(unittest.TestCase):
    def test_real_dates_only(self):
        edgar.check_date("2026-02-28", "--since")
        for bad in ("2026-31-01", "2026-02-30", "2026-1-1", "yesterday", ""):
            with self.assertRaises(ValueError, msg=bad):
                edgar.check_date(bad, "--since")

    def test_command_line_refuses_an_impossible_date_before_any_request(self):
        import contextlib
        import io
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(edgar.main(["filings", "2145089", "--since", "2026-31-01"]), 2)
        self.assertIn("--since", err.getvalue())


class HistoryNoteTest(unittest.TestCase):
    ROWS = [{"date": "2026-11-18"}, {"date": "2020-09-18"}]

    def test_nothing_to_say_when_the_whole_history_is_loaded(self):
        self.assertEqual(edgar.history_note(self.ROWS, older_exist=False, since=None), "")

    def test_older_filings_that_were_not_loaded_are_named(self):
        note = edgar.history_note(self.ROWS, older_exist=True, since=None)
        self.assertIn("2020-09-18", note)
        self.assertIn("not loaded", note)

    def test_note_when_the_requested_start_is_before_the_oldest_loaded_filing(self):
        self.assertIn("2020-09-18", edgar.history_note(self.ROWS, older_exist=True, since="2015-01-01"))

    def test_no_note_when_the_requested_start_is_inside_the_loaded_history(self):
        self.assertEqual(edgar.history_note(self.ROWS, older_exist=True, since="2024-01-01"), "")


class AccessionTest(unittest.TestCase):
    def test_dashed_plain_and_url_forms_give_the_same_number(self):
        for given in ("0001628280-26-075612", "000162828026075612", " 0001628280-26-075612 ",
                      "https://www.sec.gov/Archives/edgar/data/2062583/000162828026075612/mmed-20261124.htm"):
            self.assertEqual(edgar.norm_accession(given), "000162828026075612", given)

    def test_anything_else_is_rejected(self):
        for bad in ("", "12345", "0001628280-26-07561", "../../etc/passwd", "0001628280-26-075612; rm -rf"):
            with self.assertRaises(ValueError):
                edgar.norm_accession(bad)


class FilingDocumentsTest(unittest.TestCase):
    LISTING = {"directory": {"item": [
        {"name": "0001628280-26-075612-index-headers.html", "size": ""},
        {"name": "0001628280-26-075612-index.html", "size": ""},
        {"name": "0001628280-26-075612.txt", "size": ""},
        {"name": "0001628280-26-075612-xbrl.zip", "size": "25110"},
        {"name": "exhibit991-fy27q2earningsr.htm", "size": "250180"},
        {"name": "FilingSummary.xml", "size": "1660"},
        {"name": "mmed-20261124.htm", "size": "34310"},
        {"name": "mmed-20261124_lab.xml", "size": "23596"},
        {"name": "R1.htm", "size": "900"},
        {"name": "bad|name<script>.htm", "size": "5"},
        {"name": "../escape.htm", "size": "5"}]}}

    def test_readable_documents_are_listed_without_index_and_data_files(self):
        self.assertEqual(edgar.filing_documents(self.LISTING),
                         [("exhibit991-fy27q2earningsr.htm", 250180), ("mmed-20261124.htm", 34310)])

    def test_listing_with_a_wrong_structure_is_refused(self):
        for broken in ([], {}, {"directory": {"item": ["x"]}}):
            with self.assertRaises(edgar.FetchError):
                edgar.filing_documents(broken)


class DocumentNoteTest(unittest.TestCase):
    """What kind of document was saved as text: a reader must not take an 8-K for a draft prospectus."""

    def test_final_prospectus_needs_no_note(self):
        self.assertEqual(edgar.document_note("424B4"), "")
        self.assertEqual(edgar.document_note("424B1"), "")

    def test_registration_statement_is_not_final(self):
        for form in ("S-1", "S-1/A", "F-1", "F-1/A", "DRS", "DRS/A"):
            self.assertTrue(edgar.document_note(form).startswith("NOT FINAL"), form)

    def test_other_filings_are_named_for_what_they_are(self):
        for form in ("8-K", "10-Q", "10-K", "6-K", "20-F"):
            note = edgar.document_note(form)
            self.assertNotIn("NOT FINAL", note)
            self.assertIn(form, note)
            self.assertIn("not a prospectus", note)

    def test_supplement_is_flagged_as_possibly_a_later_offer(self):
        note = edgar.document_note("424B3")
        self.assertNotIn("NOT FINAL", note)
        self.assertIn("later", note)


class CoverageNoteTest(unittest.TestCase):
    def test_partial_reading_of_ownership_forms_is_stated(self):
        note = edgar.coverage_note(read=15, total=42)
        self.assertIn("15 of 42", note)
        self.assertIn("--details", note)

    def test_partial_reading_names_the_real_limit(self):
        self.assertIn(f"max {edgar.MAX_DETAILS}", edgar.coverage_note(read=15, total=42))
        self.assertGreaterEqual(edgar.MAX_DETAILS, 100)

    def test_full_reading_says_all_were_read(self):
        self.assertIn("all 12", edgar.coverage_note(read=12, total=12))

    def test_rows_left_out_of_a_filing_list_are_counted(self):
        self.assertIn("23 more", edgar.more_rows_note(shown=40, matching=63))
        self.assertEqual(edgar.more_rows_note(shown=40, matching=40), "")


class ScreenRowTest(unittest.TestCase):
    def test_row_shows_latest_year_revenue_growth_and_profit_with_the_filing(self):
        import copy
        millions = copy.deepcopy(FACTS)   # the shared fixture uses small numbers; scale money to millions
        for concept in millions["facts"]["us-gaap"].values():
            for item in concept["units"]["USD"]:
                item["val"] *= 1_000_000
        row = edgar.screen_row("EXMP", 2145089, "Prepackaged Software", edgar.summarize_facts(millions))
        self.assertTrue(row.startswith("| EXMP | 2145089 | Prepackaged Software | 141.0m USD (year to 2024-12-31) | +41.0% | +50.0% |"))
        self.assertIn("-20.0m USD", row)
        self.assertIn("10-Q filed 2025-05-10", row)

    def test_profit_from_another_year_is_not_shown_beside_this_years_revenue(self):
        mixed = {"entityName": "X", "facts": {"us-gaap": {
            "Revenues": {"units": {"USD": [
                {"start": "2024-01-01", "end": "2024-12-31", "val": 400e6, "form": "10-K", "filed": "2025-03-01"}]}},
            "NetIncomeLoss": {"units": {"USD": [
                {"start": "2019-01-01", "end": "2019-12-31", "val": -5e6, "form": "S-1", "filed": "2020-03-01"}]}}}}}
        row = edgar.screen_row("X", 1, "Software", edgar.summarize_facts(mixed))
        self.assertNotIn("-5.0m", row)
        self.assertIn("400.0m USD", row)

    def test_row_for_a_company_without_periodic_reports(self):
        fee_only = edgar.summarize_facts({"entityName": "Fresh", "facts": {"ffd": {}}})
        row = edgar.screen_row("NEW", 1, "Biological Products", fee_only)
        self.assertIn("no periodic report yet", row)
        self.assertEqual(row.count("|"), edgar.SCREEN_HEADER.splitlines()[0].count("|"))

    def test_ticker_list_is_validated_and_capped(self):
        self.assertEqual(edgar.parse_ticker_list("wwb, MMED ,lyca"), ["WWB", "MMED", "LYCA"])
        for bad in ("", "W W", "A;B"):
            with self.assertRaises(ValueError):
                edgar.parse_ticker_list(bad)
        with self.assertRaises(ValueError):
            edgar.parse_ticker_list(",".join(f"T{i}" for i in range(100)))


class Form4Test(unittest.TestCase):
    def setUp(self):
        self.form = edgar.parse_form4(FORM4)

    def test_owner_and_roles(self):
        self.assertEqual(self.form["owner"], "Fund A / L.P.")
        self.assertEqual(self.form["roles"], ["director", "10% owner"])

    def test_transactions_carry_code_shares_price_and_value(self):
        buy, sell = self.form["transactions"]
        self.assertEqual((buy["code"], buy["shares"], buy["price"], buy["value"]), ("P", 100000.0, 17.0, 1700000.0))
        self.assertEqual((sell["code"], sell["acquired_disposed"]), ("S", "D"))

    def test_open_market_totals_separate_buys_from_sells(self):
        totals = edgar.open_market_totals([self.form])
        self.assertEqual(totals["bought_value"], 1700000.0)
        self.assertEqual(totals["sold_value"], 51000.0)
        self.assertEqual((totals["buys"], totals["sells"]), (1, 1))

    def test_trade_reported_by_two_joint_filers_is_counted_once(self):
        # A fund and its manager file separate forms for one trade: same trade, same holding afterwards.
        other = edgar.parse_form4(FORM4.replace("Fund A | L.P.", "Fund A GP LLC"))
        totals = edgar.open_market_totals([self.form, other])
        self.assertEqual((totals["buys"], totals["bought_value"]), (1, 1700000.0))
        self.assertEqual((totals["sells"], totals["sold_value"]), (1, 51000.0))
        self.assertEqual(totals["duplicates"], 2)

    def test_equal_trades_by_different_insiders_are_all_counted(self):
        # Same size, price and day, but a different holding afterwards: a different person.
        other = edgar.parse_form4(FORM4.replace("5100000", "777000").replace("Fund A | L.P.", "Jane Doe"))
        totals = edgar.open_market_totals([self.form, other])
        self.assertEqual((totals["buys"], totals["bought_value"]), (2, 3400000.0))

    def test_repeat_without_a_holding_afterwards_is_counted_and_flagged(self):
        holding = ("<postTransactionAmounts><sharesOwnedFollowingTransaction><value>5100000</value>"
                   "</sharesOwnedFollowingTransaction></postTransactionAmounts>")
        self.assertIn(holding, FORM4)
        bare = FORM4.replace(holding, "")
        first, second = edgar.parse_form4(bare), edgar.parse_form4(bare.replace("Fund A | L.P.", "Somebody Else"))
        totals = edgar.open_market_totals([first, second])
        self.assertEqual(totals["buys"], 2)
        self.assertEqual(totals["possible_repeats"], 1)

    def test_holding_after_the_trade_is_read(self):
        self.assertEqual(self.form["transactions"][0]["post_shares"], 5100000.0)

    def test_form_type_is_read_so_amendments_can_be_told_apart(self):
        self.assertEqual(self.form["form"], "4")
        self.assertEqual(edgar.parse_form4(FORM4.replace("<documentType>4<", "<documentType>4/A<"))["form"], "4/A")

    def test_note_on_repeats_says_what_was_dropped_and_what_was_kept(self):
        note = edgar.repeats_note({"duplicates": 2, "possible_repeats": 1}, amendments=1)
        self.assertIn("2 trade(s)", note)
        self.assertIn("counted once", note)
        self.assertIn("1 trade(s)", note)
        self.assertIn("counted as separate", note)
        self.assertIn("1 amended form", note)

    def test_note_on_repeats_is_empty_when_there_is_nothing_to_say(self):
        self.assertEqual(edgar.repeats_note({"duplicates": 0, "possible_repeats": 0}, amendments=0), "")

    def test_forms_with_a_purchase_or_sale_are_listed_as_sources(self):
        form = dict(self.form, filed="2026-11-18", url="https://www.sec.gov/Archives/edgar/data/1/2/ownership.xml")
        grant_only = dict(self.form, filed="2026-11-19", url="https://www.sec.gov/x.xml",
                          transactions=[dict(self.form["transactions"][0], code="A")])
        lines = edgar.trade_sources([form, grant_only])
        self.assertEqual(len(lines), 1)
        self.assertIn("filed 2026-11-18", lines[0])
        self.assertIn("ownership.xml", lines[0])
        self.assertTrue(lines[0].startswith("source: Form 4, Fund A / L.P."))

    def test_equal_trades_inside_one_form_are_both_counted(self):
        doubled = FORM4.replace("</nonDerivativeTable>", "", 1)
        block = FORM4[FORM4.index("<nonDerivativeTransaction>"):FORM4.index("</nonDerivativeTransaction>") + 27]
        form = edgar.parse_form4(doubled.replace("</ownershipDocument>", block + "</nonDerivativeTable></ownershipDocument>"))
        self.assertEqual(edgar.open_market_totals([form])["buys"], 2)

    def test_document_with_entity_declarations_is_refused(self):
        with self.assertRaises(edgar.FetchError):
            edgar.parse_form4('<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "b">]><ownershipDocument/>')


if __name__ == "__main__":
    unittest.main()
