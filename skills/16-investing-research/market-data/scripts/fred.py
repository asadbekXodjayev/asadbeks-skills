"""Macro and market-conditions series from FRED (Federal Reserve Bank of St. Louis), no key needed.

Usage:
  python -I fred.py --preset ipo-window
  python -I fred.py DGS10 VIXCLS [--since 2025-01-01]

The preset covers what moves the IPO window: Treasury yields, the yield curve, the policy
rate, equity volatility, the high-yield credit spread and the two main equity indexes.
Each row gives the latest observation with its date and the change over 1, 3 and 12 months
(percentage points for rates and spreads, percent for indexes). A comparison is left n/a
when no observation lies within 10 days before the target date.
It reports levels and changes only. What they mean for an investment is a judgement.
Standard library only.
"""
import argparse
import csv
import io
import math
import re
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _http  # noqa: E402
from _http import FetchError  # noqa: E402

CSV_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}&cosd={since}"
PAGE_URL = "https://fred.stlouisfed.org/series/{series}"
SERIES = re.compile(r"^[A-Z0-9_]{1,30}$")
LOOKBACK = (("1m", 30), ("3m", 91), ("12m", 365))
TOLERANCE_DAYS = 10
# Monthly series run up to two months behind, and the 12-month comparison needs a year before that.
DEFAULT_WINDOW_DAYS = 800
# series id -> (plain label, how a change is shown: "pp" percentage points for rates and
# spreads, "pts" index points for volatility, "percent" for equity index levels)
LABELS = {
    "DGS10": ("10-year US Treasury yield, %", "pp"),
    "DGS2": ("2-year US Treasury yield, %", "pp"),
    "T10Y2Y": ("10-year minus 2-year yield, pp", "pp"),
    "DFF": ("Effective federal funds rate, %", "pp"),
    "VIXCLS": ("VIX equity volatility index", "pts"),
    "BAMLH0A0HYM2": ("US high-yield bond spread, pp", "pp"),
    "NASDAQCOM": ("Nasdaq Composite index", "percent"),
    "SP500": ("S&P 500 index", "percent"),
}
PRESETS = {"ipo-window": ("DGS10", "DGS2", "T10Y2Y", "DFF", "VIXCLS", "BAMLH0A0HYM2", "NASDAQCOM", "SP500")}


def norm_series(text):
    series = str(text).strip().upper()
    if not SERIES.match(series):
        raise ValueError("series id: letters, digits and underscore only, for example DGS10")
    return series


def parse_csv(text):
    """[(date, value)] oldest first; rows with a missing value ('.' or empty) are skipped."""
    if text.lstrip().startswith("<"):
        raise FetchError("FRED returned a web page instead of CSV (unknown series, or the request was blocked)")
    try:
        records = list(csv.reader(io.StringIO(text)))[1:]
    except csv.Error:
        raise FetchError("FRED returned a table that could not be read as CSV") from None
    rows = []
    for record in records:
        if len(record) < 2 or record[1].strip() in ("", "."):
            continue
        try:
            when, value = date.fromisoformat(record[0].strip()), float(record[1])
        except ValueError:
            continue
        if math.isfinite(value):
            rows.append((when, value))
    return sorted(rows)


def check_csv(body):
    """Refuse a body that is a page or holds no observation, before it is cached for hours."""
    text = body.decode("utf-8", errors="replace") if isinstance(body, bytes) else str(body)
    if not parse_csv(text):
        raise FetchError("FRED returned no observations for this series and period")


def default_since(today):
    """First observation date to ask for when none is given."""
    return (today - timedelta(days=DEFAULT_WINDOW_DAYS)).isoformat()


def failure_row(series, reason):
    return f"| {series} | failed to load: {_http.clean_text(reason, 90)} | n/a | n/a | n/a | n/a | n/a | n/a |"


def summarize(rows):
    if not rows:
        raise ValueError("series has no observations")
    latest_date, latest = rows[-1]
    ago = {}
    for label, days in LOOKBACK:
        target = latest_date - timedelta(days=days)
        earlier = [(when, value) for when, value in rows if target - timedelta(days=TOLERANCE_DAYS) <= when <= target]
        ago[label] = earlier[-1][1] if earlier else None
    year = [value for when, value in rows if when >= latest_date - timedelta(days=365)]
    return {"latest": latest, "date": latest_date, "ago": ago, "low_12m": min(year), "high_12m": max(year)}


def _change(now, then, kind):
    if then is None:
        return "n/a"
    if kind == "percent":
        return f"{(now / then - 1) * 100:+.1f}%" if then else "n/a"
    return f"{now - then:+.2f} {kind}"


def render_row(series, summary):
    label, kind = LABELS.get(series, (series, "units"))
    changes = " | ".join(_change(summary["latest"], summary["ago"][name], kind) for name, _ in LOOKBACK)
    return (f"| {series} | {label} | {summary['latest']:,.2f} | {summary['date']} | {changes} "
            f"| {summary['low_12m']:,.2f} to {summary['high_12m']:,.2f} |")


def main(argv=None):
    parser = argparse.ArgumentParser(description="FRED series: latest value and 1/3/12-month change.")
    parser.add_argument("series", nargs="*", help="FRED series ids")
    parser.add_argument("--preset", choices=sorted(PRESETS))
    parser.add_argument("--since", help=f"first observation date, YYYY-MM-DD (default: {DEFAULT_WINDOW_DAYS} days back)")
    args = parser.parse_args(argv)
    _http.setup_stdout()
    try:
        wanted = [norm_series(item) for item in (list(PRESETS[args.preset]) if args.preset else []) + args.series]
        if not wanted:
            parser.error("give series ids or --preset ipo-window")
        since = args.since or default_since(date.today())
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", since):
            raise ValueError("--since must be YYYY-MM-DD")
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print("| Series | What it is | Latest | Observation date | vs 1 month | vs 3 months | vs 12 months | 12-month range |")
    print("|---|---|---|---|---|---|---|---|")
    loaded, sources = 0, []
    for series in dict.fromkeys(wanted):
        try:
            text = _http.fetch_text(CSV_URL.format(series=series, since=since), accept="text/csv,*/*", ttl=6 * 3600,
                                    timeout=45, validate=check_csv)
            print(render_row(series, summarize(parse_csv(text))))
            sources.append(_http.source_line(f"FRED {series}", PAGE_URL.format(series=series)))
            loaded += 1
        except (FetchError, ValueError) as exc:
            print(failure_row(series, exc))
    print("Changes: pp = percentage points (rates, spreads); pts = index points (VIX); % for equity index levels; "
          "units = the series' own unit. Levels and changes only: what they mean for an investment is a judgement.")
    print("\n".join(sources))
    return 0 if loaded else 1


if __name__ == "__main__":
    sys.exit(_http.guarded(main))
