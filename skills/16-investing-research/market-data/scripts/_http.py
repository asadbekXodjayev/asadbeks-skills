"""Shared HTTP helper for the market-data scripts.

Safety properties (covered by tests/test_http.py):
- HTTPS only, hosts on a fixed allowlist, no userinfo, default port; redirects are re-checked,
  and a request to sec.gov is never redirected to another site.
- Timeout, response size cap (also after gzip), bounded retries, pacing per host and across processes.
- The SEC contact string is sent only to sec.gov hosts and must be one line of plain ASCII.
- Nothing is cached until the body has passed the caller's check; cache files stay under the cache root.

Sibling scripts import it after:  sys.path.insert(0, str(Path(__file__).resolve().parent))
Settings: SEC_USER_AGENT (environment) or "sec_user_agent" in ~/.invest-desk/config.json.
INVEST_DESK_HOME moves the settings and cache folder. Standard library only.
"""
import hashlib
import http.client
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ElementTree
import zlib
from datetime import datetime, timezone
from pathlib import Path

ALLOWED_HOSTS = frozenset({
    "www.sec.gov", "data.sec.gov", "efts.sec.gov",
    "api.nasdaq.com", "www.nasdaqtrader.com",
    "query1.finance.yahoo.com", "query2.finance.yahoo.com",
    "fred.stlouisfed.org",
})
SEC_HOSTS = frozenset({"www.sec.gov", "data.sec.gov", "efts.sec.gov"})
# Hosts that refuse Python's TLS client but answer curl sending the same honest User-Agent.
CURL_HOSTS = frozenset({"api.nasdaq.com"})
GENERIC_AGENT = "invest-desk/1.0 (personal research script)"
MAX_URL = 2000
TIMEOUT = 30
DEFAULT_MAX_BYTES = 8_000_000
MIN_INTERVAL = {"sec": 0.2, "other": 0.5}   # seconds between calls to one host, within one process
SHARED_INTERVAL = 0.25                      # seconds between SEC calls across all processes (limit: 10 a second)
LOCK_STALE = 5.0
LOCK_WAIT = 10.0
RETRY_STATUS = frozenset({500, 502, 503, 504})
CURL_TOO_LARGE = 63                         # curl's own exit code for "file size exceeded"
# One line of printable ASCII: a name, one space, an email address. No control characters at all.
IDENTITY_RE = re.compile(r"^[\x20-\x3f\x41-\x7e]{2,80} [\x21-\x3f\x41-\x7e]+@[\x21-\x3f\x41-\x7e]+\.[A-Za-z]{2,}\Z")
HOW_TO_SET_CONTACT = (
    "EDGAR asks automated tools to declare a contact and to stay under 10 requests per second. "
    'Set it yourself: python -I set_contact.py "Your Name you@example.com" '
    "(or the SEC_USER_AGENT environment variable). If a contact is already set, wait ten minutes: "
    "SEC blocks an address that sent too many requests."
)
_last_call = {}


class FetchError(Exception):
    """A request was refused, failed, or returned something unusable."""


class ConfigError(FetchError):
    """A local setting is missing or malformed."""


class _Transient(Exception):
    """A failure worth retrying: server error, timeout, dropped connection."""


def home_dir():
    return Path(os.environ.get("INVEST_DESK_HOME") or Path.home() / ".invest-desk")


def load_config(path=None):
    """Settings file as a dict of string values; {} when missing or unreadable."""
    path = Path(path) if path else home_dir() / "config.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict):
        return {}
    return {key: value for key, value in data.items() if isinstance(key, str) and isinstance(value, str)}


def sec_identity(environ=None, config=None):
    """The contact string SEC asks automated tools to send, or None if not configured."""
    environ = os.environ if environ is None else environ
    config = load_config() if config is None else config
    value = (environ.get("SEC_USER_AGENT") or config.get("sec_user_agent") or "").strip(" ")
    if not value:
        return None
    if not IDENTITY_RE.match(value):
        raise ConfigError("SEC contact must be one line in plain Latin (ASCII) letters, "
                          "like 'Your Name you@example.com'")
    return value


def user_agent(host, identity):
    """The declared SEC contact for sec.gov hosts when one is set; otherwise an honest client name.

    Never a browser disguise. Without a contact SEC may refuse or throttle the request;
    the 403 message then tells the user how to set one.
    """
    if host in SEC_HOSTS and identity:
        return identity
    return GENERIC_AGENT


def check_url(url):
    """Parsed URL if it is HTTPS on an allowlisted host; FetchError otherwise."""
    if not isinstance(url, str) or not url or len(url) > MAX_URL or re.search(r"[\s\x00-\x1f]", url):
        raise FetchError("URL must be a single-line string of reasonable length")
    split = urllib.parse.urlsplit(url)
    try:
        port = split.port
    except ValueError:
        raise FetchError("URL has an invalid port") from None
    if split.scheme != "https":
        raise FetchError("only https URLs are fetched")
    if split.username is not None or split.password is not None:
        raise FetchError("URLs with credentials are not fetched")
    if split.hostname not in ALLOWED_HOSTS:
        raise FetchError(f"host '{split.hostname}' is not on the allowlist")
    if port not in (None, 443):
        raise FetchError("only the default https port is used")
    return split


class SafeRedirect(urllib.request.HTTPRedirectHandler):
    """Follow a redirect only to an allowlisted host, and never from sec.gov to another site."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = check_url(newurl).hostname
        origin = urllib.parse.urlsplit(req.full_url).hostname
        if origin in SEC_HOSTS and target not in SEC_HOSTS:
            # The redirected request would carry the same headers, including the SEC contact.
            raise FetchError("redirect from sec.gov to another site refused")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def safe_cache_path(root, *parts):
    """Path under root built from sanitised parts; never escapes root."""
    root = Path(root)
    cleaned = []
    for part in parts:
        if not str(part):
            raise ValueError("empty cache path part")
        name = re.sub(r"[^A-Za-z0-9._-]", "_", str(part))
        name = re.sub(r"\.{2,}", ".", name).strip(".") or "_"
        cleaned.append(name[:150])
    path = root.joinpath(*cleaned)
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("cache path escapes the cache root")
    return path


def write_atomic(path, data, replace=os.replace):
    """Write the whole file or nothing, so a reader never meets a half-written cache entry."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f"{path.name}.{os.getpid()}.{os.urandom(4).hex()}.tmp")   # one per writer
    try:
        temp.write_bytes(data)
        replace(temp, path)
    except OSError:
        try:
            temp.unlink()
        except OSError:
            pass
        raise


def bounded_gunzip(data, max_bytes):
    decompressor = zlib.decompressobj(16 + zlib.MAX_WBITS)
    try:
        out = decompressor.decompress(data, max_bytes + 1)
    except zlib.error:
        raise FetchError("response was not valid gzip") from None
    if len(out) > max_bytes or decompressor.unconsumed_tail:
        raise FetchError(f"decompressed response is larger than {max_bytes} bytes")
    if not decompressor.eof:
        raise FetchError("response was cut short (incomplete gzip)")
    return out


def _pace(host, sleep):
    interval = MIN_INTERVAL["sec" if host in SEC_HOSTS else "other"]
    wait = interval - (time.monotonic() - _last_call.get(host, float("-inf")))
    if wait > 0:
        sleep(wait)
    _last_call[host] = time.monotonic()


def shared_pace(folder, group, interval, sleep=time.sleep):
    """Space requests across every process on this machine: a lock file guards a timestamp file.

    Several agents can run these scripts at once, and SEC counts requests per address.
    Pacing is best effort: any file-system problem skips it instead of blocking the request.
    """
    folder = Path(folder)
    lock, stamp = folder / f"{group}.lock", folder / f"{group}.stamp"
    deadline = time.monotonic() + LOCK_WAIT
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError:
        return
    while True:
        try:
            handle = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            try:
                if time.time() - lock.stat().st_mtime > LOCK_STALE:
                    lock.unlink()     # left behind by a process that died
                    continue
            except OSError:
                pass
            if time.monotonic() > deadline:
                return
            sleep(0.05)
        except OSError:
            return
    try:
        try:
            last = float(stamp.read_text(encoding="ascii"))
        except (OSError, ValueError):
            last = 0.0
        wait = interval - (time.time() - last)
        if 0 < wait <= interval:
            sleep(wait)
        stamp.write_text(repr(time.time()), encoding="ascii")
    except OSError:
        pass
    finally:
        os.close(handle)
        try:
            lock.unlink()
        except OSError:
            pass


def _explain(host, code):
    if code == 403 and host in SEC_HOSTS:
        return f"SEC refused the request (HTTP 403). {HOW_TO_SET_CONTACT}"
    if code == 404:
        return f"not found at {host} (HTTP 404)"
    if code == 429:
        return f"rate limited by {host} (HTTP 429); wait a minute before retrying"
    return f"{host} answered HTTP {code}"


def find_curl(windows=None, system_root=None, path_string=None):
    """Absolute path of curl.

    Never the copy in the working folder: an ordinary search on Windows looks there first,
    and the scripts may be run from a folder that holds downloaded files.
    """
    windows = (os.name == "nt") if windows is None else windows
    name = "curl.exe" if windows else "curl"
    folders = []
    if windows:
        root = system_root or os.environ.get("SystemRoot") or os.environ.get("WINDIR") or r"C:\Windows"
        folders.append(Path(root) / "System32")
    raw = os.environ.get("PATH", "") if path_string is None else path_string
    for entry in raw.split(os.pathsep):
        entry = entry.strip().strip('"')
        if entry and Path(entry).is_absolute():
            folders.append(Path(entry))
    for folder in folders:
        candidate = folder / name
        try:
            if candidate.is_file():
                return str(candidate)
        except OSError:
            continue
    raise FetchError("curl was not found in the system folder or on PATH; it is needed for api.nasdaq.com, "
                     "which refuses Python's built-in client")


def curl_command(curl_path, url, accept, timeout):
    """Argument list for one GET. No shell is involved and the URL is already allowlisted."""
    return [
        curl_path, "-q", "--silent", "--show-error", "--compressed",
        "--proto", "=https", "--max-redirs", "0", "--max-time", str(int(timeout)),
        "--write-out", "\n%{http_code}",
        "-H", f"User-Agent: {GENERIC_AGENT}", "-H", f"Accept: {accept}",
        "--", url,
    ]


def split_curl_output(out):
    """Separate the body from the status code that --write-out appends on a last line."""
    body, newline, status = out.rpartition(b"\n")
    if not newline or not status.strip().isdigit():
        raise FetchError("curl returned no HTTP status")
    return body, int(status)


def _run_curl(command, max_bytes, timeout):
    process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL)
    too_large = False
    try:
        out = process.stdout.read(max_bytes + 65)
        if len(out) > max_bytes + 64:
            too_large = True
            process.kill()
        process.wait(timeout=timeout + 10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()
        return 28, b""
    finally:
        process.stdout.close()
    return (CURL_TOO_LARGE, b"") if too_large else (process.returncode, out)


def _send_urllib(request, opener, max_bytes, timeout, host):
    try:
        with opener.open(request, timeout=timeout) as response:
            body = response.read(max_bytes + 1)
            if len(body) > max_bytes:
                raise FetchError(f"response from {host} is larger than {max_bytes} bytes")
            if (response.headers.get("Content-Encoding") or "").lower() == "gzip":
                body = bounded_gunzip(body, max_bytes)
            return body
    except urllib.error.HTTPError as exc:
        if exc.code in RETRY_STATUS:
            raise _Transient(_explain(host, exc.code)) from None
        raise FetchError(_explain(host, exc.code)) from None
    except (urllib.error.URLError, http.client.HTTPException, OSError) as exc:
        # URLError, timeouts, TLS failures, dropped or half-read connections.
        raise _Transient(f"could not reach {host} ({type(exc).__name__})") from None


def _send_curl(command, runner, max_bytes, timeout, host):
    exit_code, out = runner(command, max_bytes, timeout)
    if exit_code == CURL_TOO_LARGE:
        raise FetchError(f"response from {host} is larger than {max_bytes} bytes")
    if exit_code != 0:
        raise _Transient(f"could not reach {host} (curl exit code {exit_code})")
    body, status = split_curl_output(out)
    if len(body) > max_bytes:
        raise FetchError(f"response from {host} is larger than {max_bytes} bytes")
    if status in RETRY_STATUS:
        raise _Transient(_explain(host, status))
    if status != 200:
        raise FetchError(_explain(host, status))
    return body


def fetch(url, *, accept="application/json", max_bytes=DEFAULT_MAX_BYTES, ttl=None, cache_dir=None,
          retries=2, opener=None, runner=None, curl_path=None, sleep=time.sleep, environ=None,
          config=None, timeout=TIMEOUT, pace_dir=None, validate=None, cache_tag="", lifetime=None):
    """GET an allowlisted URL and return the body. ttl (seconds) turns on the disk cache.

    pace_dir: folder for the cross-process SEC pacing files; False turns that pacing off.
    validate: called with the body before it is cached; raise FetchError to refuse it.
    cache_tag: keeps separate cached copies of one URL (for example a provisional and a final copy).
    lifetime: called with a freshly fetched body; returns for how many seconds the stored copy may be
        served (at most ttl). Zero or less means do not store it. Use it when a page is not final yet.
    """
    host = check_url(url).hostname
    cache_file = None
    if ttl is not None:
        root = Path(cache_dir) if cache_dir else home_dir() / "cache"
        key = hashlib.sha256((url if not cache_tag else f"{url}\n{cache_tag}").encode("utf-8")).hexdigest()
        cache_file = safe_cache_path(root, "http", key[:2], key + ".bin")
        try:
            if ttl > 0 and cache_file.is_file() and time.time() - cache_file.stat().st_mtime < ttl:
                return cache_file.read_bytes()
        except OSError:
            pass    # an unreadable cache entry is a cache miss

    if host in CURL_HOSTS and opener is None:
        command = curl_command(curl_path or find_curl(), url, accept, timeout)
        run = runner or _run_curl

        def send():
            return _send_curl(command, run, max_bytes, timeout, host)
    else:
        identity = sec_identity(environ, config) if host in SEC_HOSTS else None
        request = urllib.request.Request(url, method="GET", headers={
            "User-Agent": user_agent(host, identity),
            "Accept": accept,
            "Accept-Encoding": "gzip",
        })
        client = opener or urllib.request.build_opener(SafeRedirect())

        def send():
            return _send_urllib(request, client, max_bytes, timeout, host)

    for attempt in range(retries + 1):
        _pace(host, sleep)
        if host in SEC_HOSTS and pace_dir is not False:
            shared_pace(Path(pace_dir) if pace_dir else home_dir() / "cache" / "pace", "sec", SHARED_INTERVAL, sleep)
        try:
            body = send()
            break
        except _Transient as exc:
            if attempt == retries:
                raise FetchError(str(exc)) from None
            sleep(1 + 2 * attempt)

    if validate is not None:
        validate(body)      # a refused body is never cached
    if cache_file is not None:
        life = min(ttl, lifetime(body)) if lifetime is not None else ttl
        if life > 0:
            try:            # the cache is a convenience: failing to write it must not lose the answer
                write_atomic(cache_file, body)
                if life < ttl:
                    # A copy is served while its age is under ttl: back-date it so that it expires after `life`.
                    stamp = time.time() - (ttl - life)
                    os.utime(cache_file, (stamp, stamp))
            except OSError:
                pass
    return body


def _parse_json(body, host):
    try:
        return json.loads(body.decode("utf-8", errors="replace"))
    except (ValueError, RecursionError):
        raise FetchError(f"{host} did not return usable JSON; it may be blocking automated requests") from None


def fetch_json(url, **kwargs):
    host = urllib.parse.urlsplit(url).hostname
    parsed = {}

    def check(body):
        parsed["data"] = _parse_json(body, host)

    body = fetch(url, validate=check, **kwargs)
    return parsed["data"] if "data" in parsed else _parse_json(body, host)


def fetch_text(url, **kwargs):
    kwargs.setdefault("accept", "text/html,text/plain,*/*")
    return fetch(url, **kwargs).decode("utf-8", errors="replace")


def safe_xml(text):
    """Parse XML from a feed after refusing entity declarations (defence against entity expansion)."""
    if isinstance(text, bytes):
        text = text.decode("utf-8", errors="replace")
    text = text.lstrip("\ufeff")
    if re.search(r"<!(DOCTYPE|ENTITY)", text, re.I):
        raise FetchError("XML with DOCTYPE or ENTITY declarations is refused")
    text = re.sub(r"^\s*<\?xml[^>]*\?>", "", text)
    try:
        return ElementTree.fromstring(text)
    except ElementTree.ParseError:
        raise FetchError("the feed returned XML that could not be parsed") from None


def clean_text(text, limit=80):
    """Single-line, table-safe, length-capped copy of untrusted text.

    Removes control, format (zero-width, direction-override) and private-use characters,
    which can hide or reorder what a reader sees.
    """
    text = unicodedata.normalize("NFKC", str(text if text is not None else ""))
    text = "".join(" " if unicodedata.category(ch) in ("Cc", "Cf", "Co", "Cs", "Zl", "Zp") else ch for ch in text)
    text = text.replace("|", "/")
    return re.sub(r"\s+", " ", text).strip()[:limit]


def guarded(main, argv=None):
    """Run a script's main. An unexpected error becomes one line and exit code 3, never a traceback."""
    try:
        return main(argv)
    except KeyboardInterrupt:
        return 130
    except Exception as exc:    # last resort: remote data in a shape nobody planned for
        print(f"error: unexpected data or failure ({type(exc).__name__}). Nothing was changed. "
              "If it repeats, the source's format has probably changed.", file=sys.stderr)
        return 3


def today_utc():
    return datetime.now(timezone.utc).date().isoformat()


def source_line(what, url, published="n/a"):
    """One line in the citation format every report uses."""
    return f"source: {what} · published {published} · retrieved {today_utc()} · {url}"


def setup_stdout():
    """Windows consoles default to a legacy code page; filings contain non-ASCII text."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
