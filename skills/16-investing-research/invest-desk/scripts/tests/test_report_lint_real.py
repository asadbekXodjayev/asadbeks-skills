"""Real-data regression tests for report_lint.py. Run: python -I tests/test_report_lint_real.py

The two fixtures are the company card that the invest-analyst agent returned for one real listing
on 2026-11-29, before (real-card-draft.md) and after (real-card-fixed.md) the thirteen corrections
the lint asked for. They are regression data for the lint, not research: their figures are a
one-day snapshot and are never updated.
"""
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import report_lint  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def read(name):
    return (FIXTURES / name).read_text(encoding="utf-8")


def lint_card(text):
    return report_lint.lint(text, kind="card")


class RealCardTest(unittest.TestCase):
    def test_first_draft_is_stopped_for_the_thirteen_known_reasons(self):
        found = Counter((f.level, f.code) for f in lint_card(read("real-card-draft.md")))
        self.assertEqual(found, Counter({("FAIL", "R6"): 7, ("FAIL", "R7"): 5, ("FAIL", "R10"): 1}))

    def test_every_number_finding_points_at_a_line_that_holds_the_quoted_clause(self):
        lines = read("real-card-draft.md").splitlines()
        checked = 0
        for finding in lint_card(read("real-card-draft.md")):
            if finding.code not in ("R6", "R7"):
                continue
            quoted = finding.message.split(": '", 1)[1].rsplit("'", 1)[0]
            probe = quoted[:25].replace("*", "")
            self.assertIn(probe, lines[finding.line - 1].replace("*", ""), finding)
            checked += 1
        self.assertEqual(checked, 12)

    def test_corrected_card_passes_with_no_finding_at_all(self):
        self.assertEqual(lint_card(read("real-card-fixed.md")), [])

    def test_corrected_card_fails_again_when_a_mark_is_moved_before_its_number(self):
        text = read("real-card-fixed.md")
        old = "revenue $3,102M for the year to 2026-04-24, +14.3% (calc from [S3])"
        self.assertIn(old, text)
        broken = text.replace(old, "revenue [S3] $3,102M for the year to 2026-04-24, +14.3%")
        self.assertIn("R7", {f.code for f in lint_card(broken) if f.level == "FAIL"})

    def test_corrected_card_fails_when_a_source_line_is_dropped(self):
        text = read("real-card-fixed.md")
        broken = re.sub(r"(?m)^- \[S5\].*\n", "", text)
        self.assertNotEqual(broken, text)
        self.assertIn("R5", {f.code for f in lint_card(broken) if f.level == "FAIL"})

    def test_corrected_card_fails_when_a_promise_is_added(self):
        text = read("real-card-fixed.md")
        broken = text.replace("**Bull case:** Sensors", "**Bull case:** A sure thing: sensors", 1)
        self.assertNotEqual(broken, text)
        self.assertIn("R9", {f.code for f in lint_card(broken) if f.level == "FAIL"})

    def test_corrected_card_fails_when_a_red_flag_number_loses_its_mark(self):
        text = read("real-card-fixed.md")
        broken = text.replace("|$560M [S1 L17]|", "|$560M|")
        self.assertNotEqual(broken, text)
        self.assertIn("R6", {f.code for f in lint_card(broken) if f.level == "FAIL"})


if __name__ == "__main__":
    unittest.main()
