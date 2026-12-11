"""Tests for set_contact.py. Run: python -I tests/test_set_contact.py"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _http  # noqa: E402
import set_contact  # noqa: E402

CONTACT = "Example Research someone@example.com"


class SaveContactTest(unittest.TestCase):
    def test_valid_contact_is_written_and_read_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sub" / "config.json"
            set_contact.save_contact(CONTACT, path)
            self.assertEqual(_http.load_config(path)["sec_user_agent"], CONTACT)

    def test_invalid_contact_is_rejected_and_nothing_is_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            with self.assertRaises(_http.ConfigError):
                set_contact.save_contact("no email here", path)
            self.assertFalse(path.exists())

    def test_other_settings_in_the_file_are_kept(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            path.write_text(json.dumps({"other": "kept"}), encoding="utf-8")
            set_contact.save_contact(CONTACT, path)
            self.assertEqual(_http.load_config(path), {"other": "kept", "sec_user_agent": CONTACT})

    def test_settings_that_are_not_text_are_kept_too(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            path.write_text(json.dumps({"other": "kept", "limit": 5, "hosts": ["a", "b"]}), encoding="utf-8")
            set_contact.save_contact(CONTACT, path)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")),
                             {"other": "kept", "limit": 5, "hosts": ["a", "b"], "sec_user_agent": CONTACT})

    def test_settings_file_that_cannot_be_read_is_not_overwritten(self):
        for content in ("not json at all", "[1, 2, 3]"):
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "config.json"
                path.write_text(content, encoding="utf-8")
                with self.assertRaises(_http.ConfigError):
                    set_contact.save_contact(CONTACT, path)
                self.assertEqual(path.read_text(encoding="utf-8"), content)

    def test_no_temporary_file_is_left_behind(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            set_contact.save_contact(CONTACT, path)
            self.assertEqual([p.name for p in Path(tmp).iterdir()], ["config.json"])

    def test_surrounding_spaces_are_trimmed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            set_contact.save_contact(f"  {CONTACT}  ", path)
            self.assertEqual(_http.load_config(path)["sec_user_agent"], CONTACT)


class CommandLineTest(unittest.TestCase):
    def test_exit_code_zero_and_no_echo_of_the_contact(self):
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = set_contact.main([CONTACT, "--config", str(path)])
            self.assertEqual(code, 0)
            self.assertNotIn("someone@example.com", out.getvalue())

    def test_exit_code_two_for_a_bad_contact(self):
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as tmp:
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(set_contact.main(["nope", "--config", str(Path(tmp) / "c.json")]), 2)


if __name__ == "__main__":
    unittest.main()
