"""IPO calendar from Nasdaq's public calendar endpoint: priced, upcoming, filed, withdrawn deals.

Usage:
  python -I ipo_calendar.py --window 12            (last 12 months, this month and the next two)
  python -I ipo_calendar.py --from 2025-12 --to 2026-11
                            [--status priced,upcoming,filed,withdrawn] [--min-deal 50]
                            [--exclude-spac] [--json]

Facts about this source, checked against live responses:
- Unofficial endpoint behind nasdaq.com, fetched through curl. It lists NYSE and Nasdaq deals.
  It can change or break; EDGAR is the authority for any deal you rely on.
- "pricedDate" is the FIRST TRADING DAY. The final prospectus (424B4) is normally dated the
  day before. Lock-up arithmetic starts from the prospectus date, never from this date.
- Priced lists mix operating companies with SPAC units; --exclude-spac drops likely SPACs.
- Upcoming rows were empty when this was written: their date is read from expectedPriceDate
  or another "expected ... date" field, never from the filing date.
- A month the endpoint refuses, or answers in a changed structure, is reported as failed with
  its reason. It is never counted as a month without IPOs.
Company names are untrusted text: they are cleaned and truncated before printing.
Standard library only.
"""
import argparse
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _http  # noqa: E402
from _http import FetchError  # noqa: E402

URL = "https://api.nasdaq.com/api/ipo/calendar?date={month}"
STATUSES = ("priced", "upcoming", "filed", "withdrawn")
# When one deal shows up under several statuses, the later stage wins.
PRECEDENCE = {"filed": 0, "upcoming": 1, "withdrawn": 2, "priced": 3}
DATE_FIELD = {"priced": "pricedDate", "upcoming": "expectedPriceDate",
              "filed": "filedDate", "withdrawn": "withdrawDate"}
EXPECTED_DATE_FIELD = re.compile(r"(expect|pricing).*date$", re.I)
MONTH = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
MAX_MONTHS = 36
MAX_TEXT = 80
SPAC_NAME = re.compile(r"\bspac\b|\bacquisition\s+(corp|corporation|company|co|holdings?|inc)\b|\bblank\s+check\b", re.I)
SPAC_UNIT_PRICE = 10.0


def parse_money(value):
    if value is None:
        return None
    digits = re.sub(r"[^\d.]", "", str(value))
    try:
        return float(digits) if digits else None
    except ValueError:
        return None


def parse_int(value):
    number = parse_money(value)
    return int(number) if number is not None else None


def parse_us_date(value):
    """MM/DD/YYYY as Nasdaq writes it; None when missing or unreadable."""
    if not isinstance(value, str):
        return None
    try:
        return datetime.strptime(value.strip(), "%m/%d/%Y").date()
    except ValueError:
        return None


def parse_price(value):
    """(low, high): equal for a fixed price, a range for an upcoming deal."""
    if value is None:
        return (None, None)
    parts = [parse_money(part) for part in re.split(r"\s*-\s*", str(value).strip())]
    parts = [part for part in parts if part is not None]
    if not parts:
        return (None, None)
    return (parts[0], parts[-1])


def clean(text):
    """Single-line, table-safe, length-capped copy of untrusted text."""
    if text is None:
        return None
    return _http.clean_text(text, MAX_TEXT) or None


def is_spac(name, symbol, price):
    """Heuristic: SPAC-style name, or a $10.00 unit offering (symbol ending in U)."""
    if name and SPAC_NAME.search(name):
        return True
    unit_symbol = bool(symbol) and len(symbol) >= 4 and symbol.upper().endswith("U")
    return unit_symbol and price == SPAC_UNIT_PRICE


def normalize(status, row):
    low, high = parse_price(row.get("proposedSharePrice"))
    when = parse_us_date(row.get(DATE_FIELD[status]))
    if when is None and status == "upcoming":
        # Another spelling of the expected date is accepted; the filing or withdrawal date never is.
        when = next((d for d in (parse_us_date(v) for k, v in row.items() if EXPECTED_DATE_FIELD.search(k)) if d), None)
    symbol, company = clean(row.get("proposedTickerSymbol")), clean(row.get("companyName"))
    return {
        "status": status,
        "deal_id": clean(row.get("dealID")),
        "symbol": symbol,
        "company": company,
        "exchange": clean(row.get("proposedExchange")),
        "price_low": low,
        "price_high": high,
        "shares": parse_int(row.get("sharesOffered")),
        "deal_value": parse_money(row.get("dollarValueOfSharesOffered")),
        "date": when,
        "likely_spac": is_spac(company, symbol, high),
    }


def months(first, last):
    """Inclusive list of YYYY-MM strings."""
    if not (MONTH.match(str(first)) and MONTH.match(str(last))):
        raise ValueError("months must be YYYY-MM")
    start = int(first[:4]) * 12 + int(first[5:]) - 1
    end = int(last[:4]) * 12 + int(last[5:]) - 1
    if end < start:
        raise ValueError("--to is before --from")
    if end - start + 1 > MAX_MONTHS:
        raise ValueError(f"at most {MAX_MONTHS} months per run")
    return [f"{n // 12:04d}-{n % 12 + 1:02d}" for n in range(start, end + 1)]


def window_months(today, back=12, ahead=2):
    current = today.year * 12 + today.month - 1
    return [f"{n // 12:04d}-{n % 12 + 1:02d}" for n in range(current - back, current + ahead + 1)]


def month_sections(payload):
    """{status: rows} of one month's answer. A refusal or a changed structure raises FetchError:
    read leniently, either would pass for a month without IPOs."""
    try:
        code = payload["status"]["rCode"]
        if code != 200:
            raise FetchError(f"the calendar answered with code {clean(code)}")
        data = payload["data"]
        sections = {}
        for status in STATUSES:
            section = data[status]["upcomingTable"] if status == "upcoming" else data[status]
            rows = section["rows"] or []          # null when the month has no deal of this kind
            if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
                raise TypeError("rows")
            sections[status] = rows
        return sections
    except (KeyError, TypeError, AttributeError, IndexError):
        raise FetchError("the calendar answer has an unexpected structure; the endpoint may have changed") from None


def collect(month_list, fetch_month, statuses=("priced", "upcoming"), min_deal_musd=None, exclude_spac=False):
    """Fetch each month, merge and de-duplicate deals, then filter. Returns (rows, stats)."""
    unknown = set(statuses) - set(STATUSES)
    if unknown:
        raise ValueError(f"unknown status: {', '.join(sorted(unknown))}")
    stats = {"failed_months": [], "failures": {}, "excluded_spac": 0, "excluded_small": 0, "unknown_size": 0,
             "counts": {}}
    deals = {}
    for month in month_list:
        try:
            sections = month_sections(fetch_month(month))
        except FetchError as exc:
            stats["failed_months"].append(month)
            stats["failures"][month] = clean(str(exc)) or "no reason given"
            continue
        for status in STATUSES:
            for raw in sections[status]:
                row = normalize(status, raw)
                key = row["deal_id"] or (row["company"], row["status"], row["date"])
                held = deals.get(key)
                if held is None or PRECEDENCE[status] > PRECEDENCE[held["status"]]:
                    deals[key] = row

    rows = []
    floor = None if min_deal_musd is None else float(min_deal_musd) * 1_000_000
    for row in deals.values():
        if row["status"] not in statuses:
            continue
        if exclude_spac and row["likely_spac"]:
            stats["excluded_spac"] += 1
            continue
        if floor is not None:
            if row["deal_value"] is None:
                stats["unknown_size"] += 1
            elif row["deal_value"] < floor:
                stats["excluded_small"] += 1
                continue
        rows.append(row)
    rows.sort(key=lambda r: (r["date"] is not None, r["date"] or date.min), reverse=True)
    for row in rows:
        stats["counts"][row["status"]] = stats["counts"].get(row["status"], 0) + 1
    return rows, stats


def _price(row):
    low, high = row["price_low"], row["price_high"]
    if high is None:
        return "n/a"
    return f"{high:.2f}" if low == high else f"{low:.2f}-{high:.2f}"


def render(rows, stats, month_list, retrieved):
    out = ["| Status | Date | Symbol | Company | Exchange | Price | Shares | Deal value (USD m) | Likely SPAC |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        value = f"{r['deal_value'] / 1e6:,.1f}" if r["deal_value"] is not None else "n/a"
        shares = format(r["shares"], ",") if r["shares"] is not None else "n/a"
        out.append(
            f"| {r['status']} | {r['date'].isoformat() if r['date'] else 'n/a'} | {r['symbol'] or 'n/a'} "
            f"| {r['company'] or 'n/a'} | {r['exchange'] or 'n/a'} | {_price(r)} | {shares} | {value} "
            f"| {'yes' if r['likely_spac'] else 'no'} |"
        )
    counts = ", ".join(f"{name} {stats['counts'][name]}" for name in STATUSES if name in stats["counts"]) or "none"
    out += ["", f"Rows: {len(rows)} ({counts}). Left out: {stats['excluded_spac']} likely SPAC, "
                f"{stats['excluded_small']} under the size floor. Size unknown but kept: {stats['unknown_size']}."]
    if stats["failed_months"]:
        reasons = stats.get("failures") or {}
        failed = "; ".join(f"{month} ({reasons[month]})" if month in reasons else month for month in stats["failed_months"])
        out.append(f"Months that failed to load (results are incomplete): {failed}.")
    out += [
        'For priced deals "Date" is the first trading day; the final prospectus is usually dated one day earlier.',
        "Unofficial endpoint: confirm price, size and date of any shortlisted deal in the final prospectus (424B4).",
        f"source: Nasdaq IPO calendar (unofficial), months {month_list[0]} to {month_list[-1]}, one page per month "
        f"(change the month in the URL to open another) · published n/a · "
        f"retrieved {retrieved} · {URL.format(month=month_list[-1])}",
    ]
    return "\n".join(out)


def _live_fetch(today):
    current = f"{today.year:04d}-{today.month:02d}"

    def fetch_month(month):
        # Past months change rarely; the current and future months change daily.
        ttl = 3600 if month >= current else 12 * 3600
        return _http.fetch_json(URL.format(month=month), ttl=ttl)
    return fetch_month


def main(argv=None):
    parser = argparse.ArgumentParser(description="IPO calendar (Nasdaq, unofficial endpoint).")
    parser.add_argument("--window", type=int, metavar="MONTHS",
                        help="trailing months to cover, plus this month and the next two")
    parser.add_argument("--from", dest="first", help="first month, YYYY-MM")
    parser.add_argument("--to", dest="last", help="last month, YYYY-MM")
    parser.add_argument("--status", default="priced,upcoming", help="comma list of: " + ", ".join(STATUSES))
    parser.add_argument("--min-deal", type=float, help="smallest deal value to keep, in USD millions")
    parser.add_argument("--exclude-spac", action="store_true", help="drop likely SPACs")
    parser.add_argument("--json", action="store_true", help="print JSON instead of a table")
    args = parser.parse_args(argv)
    _http.setup_stdout()
    today = date.today()
    try:
        if args.window is not None:
            if not 0 <= args.window <= MAX_MONTHS - 3:
                raise ValueError(f"--window must be 0..{MAX_MONTHS - 3}")
            month_list = window_months(today, back=args.window)
        elif args.first and args.last:
            month_list = months(args.first, args.last)
        else:
            parser.error("give --window N, or --from and --to")
        statuses = tuple(part.strip() for part in args.status.split(",") if part.strip())
        rows, stats = collect(month_list, _live_fetch(today), statuses=statuses,
                              min_deal_musd=args.min_deal, exclude_spac=args.exclude_spac)
    except (ValueError, FetchError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"rows": [dict(r, date=r["date"].isoformat() if r["date"] else None) for r in rows],
                          "stats": stats, "months": month_list, "retrieved": _http.today_utc()}, indent=1))
    else:
        print(render(rows, stats, month_list, retrieved=_http.today_utc()))
    return 0 if rows or not stats["failed_months"] else 1


if __name__ == "__main__":
    sys.exit(_http.guarded(main))
