"""Tests for _http.py. Run: python -I tests/test_http.py"""
import gzip
import io
import json
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _http  # noqa: E402

IDENTITY = "Example Research someone@example.com"


class FakeResponse:
    def __init__(self, body, headers=None, status=200, error=None):
        self._body, self.headers, self.status, self._error = io.BytesIO(body), headers or {}, status, error

    def read(self, n=-1):
        if self._error is not None:
            raise self._error
        return self._body.read(n)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class FakeOpener:
    """Returns queued responses; an Exception in the queue is raised instead."""

    def __init__(self, *queue):
        self.queue, self.requests = list(queue), []

    def open(self, request, timeout=None):
        self.requests.append(request)
        item = self.queue.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def http_error(url, code):
    return urllib.error.HTTPError(url, code, "error", {}, io.BytesIO(b""))


def quiet(**kwargs):
    """Common fetch arguments for tests: no sleeping, no real environment, no config file, no shared pacing."""
    base = {"sleep": lambda seconds: None, "environ": {"SEC_USER_AGENT": IDENTITY}, "config": {}, "pace_dir": False}
    base.update(kwargs)
    return base


class CheckUrlTest(unittest.TestCase):
    def test_accepts_https_url_on_an_allowlisted_host(self):
        self.assertEqual(_http.check_url("https://data.sec.gov/submissions/CIK0000320193.json").hostname,
                         "data.sec.gov")

    def test_rejects_plain_http(self):
        with self.assertRaises(_http.FetchError):
            _http.check_url("http://data.sec.gov/submissions/CIK0000320193.json")

    def test_rejects_host_that_is_not_allowlisted(self):
        with self.assertRaises(_http.FetchError):
            _http.check_url("https://example.com/data.json")

    def test_rejects_lookalike_host_with_trusted_prefix(self):
        with self.assertRaises(_http.FetchError):
            _http.check_url("https://www.sec.gov.evil.example/Archives/x.htm")

    def test_rejects_userinfo_trick(self):
        with self.assertRaises(_http.FetchError):
            _http.check_url("https://www.sec.gov@evil.example/Archives/x.htm")

    def test_rejects_non_default_port(self):
        with self.assertRaises(_http.FetchError):
            _http.check_url("https://www.sec.gov:8443/Archives/x.htm")

    def test_rejects_overlong_url(self):
        with self.assertRaises(_http.FetchError):
            _http.check_url("https://www.sec.gov/" + "a" * 3000)

    def test_rejects_non_string(self):
        with self.assertRaises(_http.FetchError):
            _http.check_url(None)


class IdentityTest(unittest.TestCase):
    def test_environment_variable_wins_over_config_file(self):
        got = _http.sec_identity({"SEC_USER_AGENT": IDENTITY}, {"sec_user_agent": "Other Person other@example.org"})
        self.assertEqual(got, IDENTITY)

    def test_config_is_used_when_environment_is_empty(self):
        self.assertEqual(_http.sec_identity({}, {"sec_user_agent": IDENTITY}), IDENTITY)

    def test_none_when_neither_is_set(self):
        self.assertIsNone(_http.sec_identity({}, {}))

    def test_identity_with_line_break_is_rejected_as_header_injection(self):
        with self.assertRaises(_http.ConfigError):
            _http.sec_identity({"SEC_USER_AGENT": IDENTITY + "\r\nX-Evil: 1"}, {})

    def test_identity_without_an_email_is_rejected(self):
        with self.assertRaises(_http.ConfigError):
            _http.sec_identity({"SEC_USER_AGENT": "Just A Name"}, {})


class ConfigFileTest(unittest.TestCase):
    def test_missing_config_file_gives_empty_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(_http.load_config(Path(tmp) / "nope.json"), {})

    def test_broken_config_file_gives_empty_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            path.write_text("{not json", encoding="utf-8")
            self.assertEqual(_http.load_config(path), {})

    def test_config_keeps_only_string_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            path.write_text(json.dumps({"sec_user_agent": IDENTITY, "nested": {"a": 1}}), encoding="utf-8")
            self.assertEqual(_http.load_config(path), {"sec_user_agent": IDENTITY})


class UserAgentTest(unittest.TestCase):
    def test_sec_host_sends_the_declared_identity(self):
        self.assertEqual(_http.user_agent("www.sec.gov", IDENTITY), IDENTITY)

    def test_sec_host_without_identity_falls_back_to_the_generic_client_name(self):
        # No contact configured: stay honest (a named script, no browser disguise) and let SEC decide.
        for host in ("www.sec.gov", "efts.sec.gov", "data.sec.gov"):
            self.assertEqual(_http.user_agent(host, None), _http.GENERIC_AGENT)

    def test_generic_client_name_carries_no_contact_and_no_browser_disguise(self):
        self.assertNotIn("@", _http.GENERIC_AGENT)
        for browser in ("Chrome", "Safari", "Firefox", "Windows NT"):
            self.assertNotIn(browser, _http.GENERIC_AGENT)

    def test_non_sec_host_never_receives_the_identity(self):
        self.assertNotIn("example.com", _http.user_agent("api.nasdaq.com", IDENTITY))


class CachePathTest(unittest.TestCase):
    def test_path_stays_inside_the_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = _http.safe_cache_path(root, "filings", "0001234567", "doc.txt")
            self.assertTrue(str(path.resolve()).startswith(str(root.resolve())))

    def test_traversal_parts_are_neutralised(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = _http.safe_cache_path(root, "..", "..\\..\\windows", "a/b.txt")
            self.assertTrue(str(path.resolve()).startswith(str(root.resolve())))
            self.assertNotIn("..", path.relative_to(root).parts)

    def test_empty_part_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                _http.safe_cache_path(Path(tmp), "filings", "")


class GunzipTest(unittest.TestCase):
    def test_round_trip(self):
        self.assertEqual(_http.bounded_gunzip(gzip.compress(b"hello"), 100), b"hello")

    def test_output_over_the_cap_is_rejected(self):
        with self.assertRaises(_http.FetchError):
            _http.bounded_gunzip(gzip.compress(b"x" * 10_000), 1_000)


class FetchTest(unittest.TestCase):
    URL = "https://data.sec.gov/submissions/CIK0000320193.json"

    def test_returns_body_and_sends_the_identity_to_sec(self):
        opener = FakeOpener(FakeResponse(b'{"ok": true}'))
        self.assertEqual(_http.fetch(self.URL, **quiet(opener=opener)), b'{"ok": true}')
        self.assertEqual(opener.requests[0].get_header("User-agent"), IDENTITY)

    def test_response_over_the_size_cap_raises(self):
        opener = FakeOpener(FakeResponse(b"x" * 2_000))
        with self.assertRaises(_http.FetchError):
            _http.fetch(self.URL, **quiet(opener=opener, max_bytes=1_000))

    def test_sec_403_explains_how_to_set_the_contact(self):
        opener = FakeOpener(http_error(self.URL, 403))
        with self.assertRaises(_http.FetchError) as caught:
            _http.fetch(self.URL, **quiet(opener=opener))
        self.assertIn("SEC_USER_AGENT", str(caught.exception))

    def test_server_error_is_retried_then_succeeds(self):
        opener = FakeOpener(http_error(self.URL, 503), FakeResponse(b"ok"))
        self.assertEqual(_http.fetch(self.URL, **quiet(opener=opener)), b"ok")
        self.assertEqual(len(opener.requests), 2)

    def test_gives_up_after_the_retry_budget(self):
        opener = FakeOpener(*[http_error(self.URL, 503)] * 3)
        with self.assertRaises(_http.FetchError):
            _http.fetch(self.URL, **quiet(opener=opener, retries=2))
        self.assertEqual(len(opener.requests), 3)

    def test_not_found_is_not_retried(self):
        opener = FakeOpener(http_error(self.URL, 404), FakeResponse(b"never"))
        with self.assertRaises(_http.FetchError):
            _http.fetch(self.URL, **quiet(opener=opener))
        self.assertEqual(len(opener.requests), 1)

    def test_timeout_is_retried(self):
        opener = FakeOpener(TimeoutError("slow"), FakeResponse(b"ok"))
        self.assertEqual(_http.fetch(self.URL, **quiet(opener=opener)), b"ok")

    def test_gzip_body_is_decompressed(self):
        opener = FakeOpener(FakeResponse(gzip.compress(b"plain"), {"Content-Encoding": "gzip"}))
        self.assertEqual(_http.fetch(self.URL, **quiet(opener=opener)), b"plain")

    def test_fresh_cache_entry_skips_the_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = FakeOpener(FakeResponse(b"one"))
            _http.fetch(self.URL, **quiet(opener=first, ttl=3600, cache_dir=Path(tmp)))
            second = FakeOpener()
            self.assertEqual(_http.fetch(self.URL, **quiet(opener=second, ttl=3600, cache_dir=Path(tmp))), b"one")
            self.assertEqual(second.requests, [])

    def test_expired_cache_entry_is_refetched(self):
        with tempfile.TemporaryDirectory() as tmp:
            _http.fetch(self.URL, **quiet(opener=FakeOpener(FakeResponse(b"one")), ttl=3600, cache_dir=Path(tmp)))
            again = FakeOpener(FakeResponse(b"two"))
            self.assertEqual(_http.fetch(self.URL, **quiet(opener=again, ttl=0, cache_dir=Path(tmp))), b"two")

    def test_foreign_url_is_refused_before_any_request(self):
        opener = FakeOpener(FakeResponse(b"secret"))
        with self.assertRaises(_http.FetchError):
            _http.fetch("https://example.com/x", **quiet(opener=opener))
        self.assertEqual(opener.requests, [])

    def test_redirect_to_a_foreign_host_is_refused(self):
        handler = _http.SafeRedirect()
        request = _http.urllib.request.Request(self.URL)
        with self.assertRaises(_http.FetchError):
            handler.redirect_request(request, None, 302, "Found", {}, "https://evil.example/steal")

    def test_invalid_json_raises_fetch_error(self):
        opener = FakeOpener(FakeResponse(b"<html>blocked</html>"))
        with self.assertRaises(_http.FetchError):
            _http.fetch_json(self.URL, **quiet(opener=opener))


class SharedPacingTest(unittest.TestCase):
    """Several agents can run these scripts at once; SEC counts requests per address, not per process."""

    def test_second_request_right_after_the_first_waits(self):
        with tempfile.TemporaryDirectory() as tmp:
            waits = []
            _http.shared_pace(Path(tmp), "sec", 0.25, sleep=waits.append)
            _http.shared_pace(Path(tmp), "sec", 0.25, sleep=waits.append)
            self.assertEqual(len(waits), 1)
            self.assertGreater(waits[0], 0)
            self.assertLessEqual(waits[0], 0.25)

    def test_first_request_does_not_wait(self):
        with tempfile.TemporaryDirectory() as tmp:
            waits = []
            _http.shared_pace(Path(tmp), "sec", 0.25, sleep=waits.append)
            self.assertEqual(waits, [])

    def test_groups_are_paced_separately(self):
        with tempfile.TemporaryDirectory() as tmp:
            waits = []
            _http.shared_pace(Path(tmp), "sec", 0.25, sleep=waits.append)
            _http.shared_pace(Path(tmp), "other", 0.25, sleep=waits.append)
            self.assertEqual(waits, [])

    def test_stale_lock_left_by_a_crashed_process_is_cleared(self):
        import os
        import time
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp) / "sec.lock"
            lock.write_text("")
            old = time.time() - 60
            os.utime(lock, (old, old))
            _http.shared_pace(Path(tmp), "sec", 0.25, sleep=lambda seconds: None)
            self.assertFalse(lock.exists())

    def test_fetch_to_sec_uses_the_shared_pacing_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            opener = FakeOpener(FakeResponse(b"ok"))
            _http.fetch(FetchTest.URL, **quiet(opener=opener, pace_dir=Path(tmp)))
            self.assertTrue((Path(tmp) / "sec.stamp").exists())

    def test_fetch_to_other_hosts_does_not_touch_the_shared_pacing_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            opener = FakeOpener(FakeResponse(b"ok"))
            _http.fetch("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10", **quiet(opener=opener, pace_dir=Path(tmp)))
            self.assertEqual(list(Path(tmp).iterdir()), [])


class FakeRunner:
    """Stands in for the curl subprocess: returns queued (exit_code, stdout) pairs."""

    def __init__(self, *queue):
        self.queue, self.commands = list(queue), []

    def __call__(self, command, max_bytes, timeout):
        self.commands.append(command)
        return self.queue.pop(0)


class CurlTransportTest(unittest.TestCase):
    """api.nasdaq.com refuses Python's TLS client, so that host is fetched through curl."""

    URL = "https://api.nasdaq.com/api/ipo/calendar?date=2026-09"

    def test_command_is_a_fixed_argument_list_ending_with_the_url(self):
        command = _http.curl_command("curl", self.URL, "application/json", 30)
        self.assertEqual(command[0], "curl")
        self.assertEqual(command[-2:], ["--", self.URL])
        self.assertIn("--proto", command)
        self.assertEqual(command[command.index("--proto") + 1], "=https")
        self.assertEqual(command[command.index("--max-redirs") + 1], "0")
        self.assertEqual(command[command.index("--max-time") + 1], "30")

    def test_command_never_carries_the_sec_identity(self):
        command = _http.curl_command("curl", self.URL, "application/json", 30)
        self.assertFalse(any("@" in part for part in command))

    def test_nasdaq_host_goes_through_the_runner(self):
        runner = FakeRunner((0, b'{"ok": true}\n200'))
        body = _http.fetch(self.URL, **quiet(runner=runner, curl_path="curl"))
        self.assertEqual(body, b'{"ok": true}')
        self.assertEqual(runner.commands[0][-1], self.URL)

    def test_http_error_status_from_curl_raises(self):
        runner = FakeRunner((0, b"denied\n403"))
        with self.assertRaises(_http.FetchError):
            _http.fetch(self.URL, **quiet(runner=runner, curl_path="curl"))

    def test_failed_curl_run_is_retried(self):
        runner = FakeRunner((28, b""), (0, b"ok\n200"))
        self.assertEqual(_http.fetch(self.URL, **quiet(runner=runner, curl_path="curl")), b"ok")
        self.assertEqual(len(runner.commands), 2)

    def test_server_error_status_from_curl_is_retried(self):
        runner = FakeRunner((0, b"busy\n503"), (0, b"ok\n200"))
        self.assertEqual(_http.fetch(self.URL, **quiet(runner=runner, curl_path="curl")), b"ok")

    def test_curl_body_over_the_cap_raises(self):
        runner = FakeRunner((0, b"x" * 5_000 + b"\n200"))
        with self.assertRaises(_http.FetchError):
            _http.fetch(self.URL, **quiet(runner=runner, curl_path="curl", max_bytes=1_000))

    def test_missing_curl_binary_gives_a_clear_error(self):
        with self.assertRaises(_http.FetchError) as caught:
            _http.find_curl(windows=False, path_string="")
        self.assertIn("curl", str(caught.exception))

    def test_only_status_200_is_accepted_from_curl(self):
        runner = FakeRunner((0, b"<html>Moved</html>\n302"))
        with self.assertRaises(_http.FetchError):
            _http.fetch(self.URL, **quiet(runner=runner, curl_path="curl"))

    def test_command_tells_curl_to_ignore_its_config_file(self):
        self.assertEqual(_http.curl_command("curl", self.URL, "application/json", 30)[1], "-q")

    def test_oversize_download_is_reported_as_too_large_and_not_retried(self):
        runner = FakeRunner((_http.CURL_TOO_LARGE, b""), (0, b"never\n200"))
        with self.assertRaises(_http.FetchError) as caught:
            _http.fetch(self.URL, **quiet(runner=runner, curl_path="curl"))
        self.assertIn("larger", str(caught.exception))
        self.assertEqual(len(runner.commands), 1)

    def test_body_and_status_are_split_on_the_last_line(self):
        self.assertEqual(_http.split_curl_output(b"line one\nline two\n200"), (b"line one\nline two", 200))

    def test_output_without_a_status_line_is_rejected(self):
        with self.assertRaises(_http.FetchError):
            _http.split_curl_output(b"no status here")

    def test_browser_check_host_is_no_longer_allowlisted(self):
        with self.assertRaises(_http.FetchError):
            _http.check_url("https://stooq.com/q/d/l/?s=aapl.us&i=d")


class RedirectIdentityTest(unittest.TestCase):
    """The SEC contact must never travel to a host outside sec.gov."""

    def request(self, url):
        return _http.urllib.request.Request(url, headers={"User-Agent": IDENTITY})

    def test_redirect_from_sec_to_another_site_is_refused(self):
        with self.assertRaises(_http.FetchError):
            _http.SafeRedirect().redirect_request(self.request("https://data.sec.gov/submissions/CIK0000320193.json"),
                                                  None, 302, "Found", {}, "https://query1.finance.yahoo.com/landing")

    def test_redirect_inside_sec_is_followed(self):
        new = _http.SafeRedirect().redirect_request(self.request("https://data.sec.gov/x.json"), None, 302, "Found", {},
                                                    "https://www.sec.gov/Archives/x.htm")
        self.assertEqual(new.full_url, "https://www.sec.gov/Archives/x.htm")

    def test_redirect_between_other_allowlisted_hosts_is_followed(self):
        new = _http.SafeRedirect().redirect_request(self.request("https://query1.finance.yahoo.com/a"), None, 302, "Found",
                                                    {}, "https://query2.finance.yahoo.com/a")
        self.assertIsNotNone(new)


class StrictIdentityTest(unittest.TestCase):
    def test_line_break_or_tab_inside_the_contact_is_rejected(self):
        for bad in ("Na\nX-Injected:a@b.cc", "Name\r\nX: y someone@example.com", "Name\tTab someone@example.com"):
            with self.assertRaises(_http.ConfigError):
                _http.sec_identity({"SEC_USER_AGENT": bad}, {})

    def test_non_latin_contact_is_rejected_with_a_reason(self):
        with self.assertRaises(_http.ConfigError) as caught:
            _http.sec_identity({"SEC_USER_AGENT": "Иван Иванов ivan@example.com"}, {})
        self.assertIn("Latin", str(caught.exception))

    def test_config_file_with_a_byte_order_mark_is_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            path.write_bytes(b"\xef\xbb\xbf" + json.dumps({"sec_user_agent": IDENTITY}).encode())
            self.assertEqual(_http.load_config(path), {"sec_user_agent": IDENTITY})

    def test_generic_client_name_is_plain_and_names_no_browser(self):
        self.assertFalse(_http.GENERIC_AGENT.startswith("Mozilla"))


class RobustFetchTest(unittest.TestCase):
    URL = "https://data.sec.gov/submissions/CIK0000320193.json"

    def test_connection_cut_mid_body_is_retried(self):
        import http.client
        opener = FakeOpener(FakeResponse(b"", error=http.client.IncompleteRead(b"par")), FakeResponse(b"ok"))
        self.assertEqual(_http.fetch(self.URL, **quiet(opener=opener)), b"ok")

    def test_tls_failure_is_a_fetch_error_not_a_traceback(self):
        import ssl
        opener = FakeOpener(*[ssl.SSLError("handshake")] * 3)
        with self.assertRaises(_http.FetchError):
            _http.fetch(self.URL, **quiet(opener=opener))

    def test_truncated_gzip_is_refused(self):
        cut = gzip.compress(b"x" * 5000)[:-12]
        with self.assertRaises(_http.FetchError):
            _http.bounded_gunzip(cut, 100_000)

    def test_deeply_nested_json_is_a_fetch_error(self):
        opener = FakeOpener(FakeResponse(b"[" * 200_000))
        with self.assertRaises(_http.FetchError):
            _http.fetch_json(self.URL, **quiet(opener=opener))

    def test_body_that_is_not_json_is_not_cached(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(_http.FetchError):
                _http.fetch_json(self.URL, **quiet(opener=FakeOpener(FakeResponse(b"<html>blocked</html>")),
                                                   ttl=3600, cache_dir=Path(tmp)))
            again = FakeOpener(FakeResponse(b'{"ok": 1}'))
            self.assertEqual(_http.fetch_json(self.URL, **quiet(opener=again, ttl=3600, cache_dir=Path(tmp))), {"ok": 1})
            self.assertEqual(len(again.requests), 1)

    def test_body_that_fails_the_callers_check_is_not_cached(self):
        def refuse(body):
            raise _http.FetchError("not the expected feed")
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(_http.FetchError):
                _http.fetch(self.URL, **quiet(opener=FakeOpener(FakeResponse(b"junk")), ttl=3600,
                                              cache_dir=Path(tmp), validate=refuse))
            again = FakeOpener(FakeResponse(b"good"))
            self.assertEqual(_http.fetch(self.URL, **quiet(opener=again, ttl=3600, cache_dir=Path(tmp))), b"good")

    def test_cache_that_cannot_be_written_does_not_lose_the_answer(self):
        with tempfile.TemporaryDirectory() as tmp:
            blocker = Path(tmp) / "not-a-folder"
            blocker.write_text("x")
            body = _http.fetch(self.URL, **quiet(opener=FakeOpener(FakeResponse(b"ok")), ttl=3600, cache_dir=blocker))
            self.assertEqual(body, b"ok")

    def cache_file(self, folder):
        found = list(Path(folder).rglob("*.bin"))
        self.assertEqual(len(found), 1)
        return found[0]

    def test_lifetime_callback_can_shorten_how_long_a_copy_is_served(self):
        import os
        import time
        with tempfile.TemporaryDirectory() as tmp:
            kwargs = quiet(ttl=10_000, cache_dir=Path(tmp), lifetime=lambda body: 100)
            self.assertEqual(_http.fetch(self.URL, opener=FakeOpener(FakeResponse(b"unfinished")), **kwargs), b"unfinished")
            same_minute = FakeOpener()
            self.assertEqual(_http.fetch(self.URL, opener=same_minute, **kwargs), b"unfinished")
            self.assertEqual(same_minute.requests, [])
            path = self.cache_file(tmp)
            older = time.time() - 10_000 + 100 - 200      # 200 seconds past its 100 second life
            os.utime(path, (older, older))
            later = FakeOpener(FakeResponse(b"finished"))
            self.assertEqual(_http.fetch(self.URL, opener=later, **kwargs), b"finished")
            self.assertEqual(len(later.requests), 1)

    def test_lifetime_of_zero_means_the_copy_is_not_stored(self):
        with tempfile.TemporaryDirectory() as tmp:
            kwargs = quiet(ttl=10_000, cache_dir=Path(tmp), lifetime=lambda body: 0)
            self.assertEqual(_http.fetch(self.URL, opener=FakeOpener(FakeResponse(b"x")), **kwargs), b"x")
            self.assertEqual(list(Path(tmp).rglob("*.bin")), [])

    def test_lifetime_longer_than_ttl_is_capped_at_ttl(self):
        import time
        with tempfile.TemporaryDirectory() as tmp:
            kwargs = quiet(ttl=1_000, cache_dir=Path(tmp), lifetime=lambda body: 999_999)
            _http.fetch(self.URL, opener=FakeOpener(FakeResponse(b"x")), **kwargs)
            self.assertLess(abs(time.time() - self.cache_file(tmp).stat().st_mtime), 5)

    def test_cache_tag_keeps_separate_copies_of_one_url(self):
        with tempfile.TemporaryDirectory() as tmp:
            _http.fetch(self.URL, **quiet(opener=FakeOpener(FakeResponse(b"early")), ttl=3600, cache_dir=Path(tmp),
                                          cache_tag="open"))
            final = FakeOpener(FakeResponse(b"final"))
            got = _http.fetch(self.URL, **quiet(opener=final, ttl=3600, cache_dir=Path(tmp), cache_tag="closed"))
            self.assertEqual(got, b"final")
            self.assertEqual(len(final.requests), 1)


class FindCurlTest(unittest.TestCase):
    def test_windows_uses_the_copy_in_the_system_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            system32 = Path(tmp) / "System32"
            system32.mkdir()
            (system32 / "curl.exe").write_bytes(b"")
            self.assertEqual(_http.find_curl(windows=True, system_root=tmp, path_string=""), str(system32 / "curl.exe"))

    def test_relative_path_entries_are_never_searched(self):
        import os
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "curl").write_bytes(b"")
            with self.assertRaises(_http.FetchError):
                _http.find_curl(windows=False, path_string=os.pathsep.join([".", "", "bin"]))
            self.assertEqual(_http.find_curl(windows=False, path_string=os.pathsep.join([".", tmp])),
                             str(Path(tmp) / "curl"))


class CleanTextTest(unittest.TestCase):
    def test_control_format_and_direction_characters_are_removed(self):
        cleaned = _http.clean_text("A‮B​C\x85D|E\x1b[31mF")
        for bad in ("‮", "​", "\x85", "|", "\x1b"):
            self.assertNotIn(bad, cleaned)
        self.assertIn("D/E", cleaned)

    def test_length_is_capped(self):
        self.assertEqual(len(_http.clean_text("x" * 500, 40)), 40)


class AtomicWriteTest(unittest.TestCase):
    """A reader must never meet a half-written cache entry."""

    def test_file_is_written_and_no_temporary_file_is_left(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "deep" / "file.txt"
            _http.write_atomic(target, b"hello")
            self.assertEqual(target.read_bytes(), b"hello")
            self.assertEqual([p.name for p in target.parent.iterdir()], ["file.txt"])

    def test_existing_file_is_replaced_whole(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "file.txt"
            target.write_bytes(b"old content that is longer")
            _http.write_atomic(target, b"new")
            self.assertEqual(target.read_bytes(), b"new")

    def test_failed_write_leaves_the_old_file_and_no_temporary_file(self):
        def broken_replace(source, target):
            raise OSError("disk says no")

        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "file.txt"
            target.write_bytes(b"old")
            with self.assertRaises(OSError):
                _http.write_atomic(target, b"new", replace=broken_replace)
            self.assertEqual(target.read_bytes(), b"old")
            self.assertEqual([p.name for p in Path(tmp).iterdir()], ["file.txt"])


class GuardedTest(unittest.TestCase):
    def test_unexpected_failure_becomes_one_line_and_exit_code_3(self):
        import contextlib
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = _http.guarded(lambda argv=None: 1 / 0)
        self.assertEqual(code, 3)
        self.assertIn("ZeroDivisionError", err.getvalue())
        self.assertNotIn("Traceback", err.getvalue())

    def test_normal_return_code_passes_through(self):
        self.assertEqual(_http.guarded(lambda argv=None: 0), 0)


if __name__ == "__main__":
    unittest.main()
