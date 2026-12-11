"""IPO key dates: lock-up expiry and research quiet-period end.

Usage:
  python -I lockup.py --anchor 2026-06-10 [--days 180 | --months 6] [--quiet 10,25]
                      [--today 2026-11-29] [--json]

--anchor is the date of the final prospectus (424B4), normally the pricing date,
not the first trading day. Every date printed is an ESTIMATE until the lock-up
wording in the prospectus confirms it: early-release and staggered terms are common.
Calendar: regular NYSE/Nasdaq holidays by rule. One-off closures and non-US
exchanges are not modelled (for those, only weekends are skipped correctly).
No network access. Standard library only.
"""
import argparse
import calendar
import json
import re
import sys
from datetime import date, timedelta

DEFAULT_LOCK_DAYS = 180
MAX_LOCK_DAYS = 3650
MAX_LOCK_MONTHS = 120
FIRST_YEAR, LAST_YEAR = 1990, 2100      # outside this a date is a typing slip, and the holiday rules do not hold
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
JUNETEENTH_FIRST_YEAR = 2022


def easter(year):
    """Easter Sunday, Gregorian calendar (anonymous Gregorian algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    ell = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * ell) // 451
    month, day = divmod(h + ell - 7 * m + 114, 31)
    return date(year, month, day + 1)


def _nth_weekday(year, month, weekday, n):
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))


def _last_weekday(year, month, weekday):
    last = date(year, month, calendar.monthrange(year, month)[1])
    return last - timedelta(days=(last.weekday() - weekday) % 7)


def _observed(day, saturday_moves_to_friday=True):
    """Exchange observance: Sunday -> Monday; Saturday -> Friday (not for New Year's Day)."""
    if day.weekday() == 6:
        return day + timedelta(days=1)
    if day.weekday() == 5:
        return day - timedelta(days=1) if saturday_moves_to_friday else None
    return day


def nyse_holidays(year):
    """Regular full-day closures of NYSE and Nasdaq in the given year."""
    days = [
        _observed(date(year, 1, 1), saturday_moves_to_friday=False),
        _nth_weekday(year, 1, 0, 3),            # Martin Luther King Jr. Day
        _nth_weekday(year, 2, 0, 3),            # Washington's Birthday
        easter(year) - timedelta(days=2),       # Good Friday
        _last_weekday(year, 5, 0),              # Memorial Day
        _observed(date(year, 7, 4)),            # Independence Day
        _nth_weekday(year, 9, 0, 1),            # Labor Day
        _nth_weekday(year, 11, 3, 4),           # Thanksgiving
        _observed(date(year, 12, 25)),          # Christmas
    ]
    if year >= JUNETEENTH_FIRST_YEAR:
        days.append(_observed(date(year, 6, 19)))
    return {d for d in days if d is not None}


def is_trading_day(day):
    return day.weekday() < 5 and day not in nyse_holidays(day.year)


def next_trading_day(day):
    """First trading day on or after `day`."""
    while not is_trading_day(day):
        day += timedelta(days=1)
    return day


def add_months(day, months):
    """Same day-of-month `months` later, clamped to the end of a shorter month."""
    year, month0 = divmod(day.year * 12 + day.month - 1 + months, 12)
    last = calendar.monthrange(year, month0 + 1)[1]
    return date(year, month0 + 1, min(day.day, last))


def parse_date(text):
    """Strict YYYY-MM-DD. Slash dates are rejected because day/month order is ambiguous."""
    if not isinstance(text, str) or not ISO_DATE.match(text):
        raise ValueError(f"date must be YYYY-MM-DD, got {text!r}")
    return date.fromisoformat(text)


def key_dates(anchor, lock_days=None, lock_months=None, quiet_days=(10, 25), today=None):
    """Lock-up and quiet-period dates counted from the final-prospectus date."""
    for name, value in (("anchor", anchor), ("today", today)):
        if value is not None and not FIRST_YEAR <= value.year <= LAST_YEAR:
            raise ValueError(f"{name} date must be between {FIRST_YEAR} and {LAST_YEAR}, got {value.isoformat()}")
    if lock_days is not None and lock_months is not None:
        raise ValueError("give lock_days or lock_months, not both")
    if lock_days is None and lock_months is None:
        lock_days = DEFAULT_LOCK_DAYS
    if lock_days is not None:
        if not 0 < lock_days <= MAX_LOCK_DAYS:
            raise ValueError(f"lock_days must be 1..{MAX_LOCK_DAYS}")
        period_end, basis = anchor + timedelta(days=lock_days), f"{lock_days} days"
    else:
        if not 0 < lock_months <= MAX_LOCK_MONTHS:
            raise ValueError(f"lock_months must be 1..{MAX_LOCK_MONTHS}")
        period_end, basis = add_months(anchor, lock_months), f"{lock_months} months"

    first_sale = next_trading_day(period_end + timedelta(days=1))
    quiet = {}
    for length in quiet_days:
        if not 0 < length <= 365:
            raise ValueError("quiet-period lengths must be 1..365 days")
        end = anchor + timedelta(days=length)
        quiet[length] = {
            "period_end": end,
            "first_research_day": next_trading_day(end + timedelta(days=1)),
        }
    result = {
        "anchor": anchor,
        "lock_basis": basis,
        "lockup_period_end": period_end,
        "lockup_first_sale_day": first_sale,
        "quiet": quiet,
        "estimate": True,
    }
    if today is not None:
        result["today"] = today
        result["days_to_first_sale_day"] = (first_sale - today).days
    return result


def _day(d):
    return f"{d.isoformat()} ({d.strftime('%a')})"


def render_text(k):
    lines = [f"Anchor (final prospectus / pricing date): {_day(k['anchor'])}"]
    lock = (f"Lock-up ({k['lock_basis']}): restricted through {_day(k['lockup_period_end'])}; "
            f"first trading day holders can sell: {_day(k['lockup_first_sale_day'])}")
    if "days_to_first_sale_day" in k:
        n = k["days_to_first_sale_day"]
        lock += f" - {'in ' + str(n) + ' days' if n >= 0 else str(-n) + ' days ago'}"
    lines.append(lock)
    for length, q in k["quiet"].items():
        lines.append(f"Quiet period ({length} days): ends {_day(q['period_end'])}; "
                     f"research can appear from {_day(q['first_research_day'])}")
    lines.append('ESTIMATE: confirm the length, the anchor date and any early-release or staggered '
                 'terms in the prospectus ("Underwriting", "Shares Eligible for Future Sale").')
    lines.append("Calendar: regular NYSE/Nasdaq holidays only; one-off closures and non-US "
                 "exchanges are not modelled.")
    return "\n".join(lines)


def _jsonable(value):
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, dict):
        return {str(key): _jsonable(v) for key, v in value.items()}
    return value


def main(argv=None):
    try:
        return _run(argv)
    except Exception as exc:    # last resort: one line, never a traceback or half a result
        print(f"error: the date script failed ({type(exc).__name__}); no dates were produced", file=sys.stderr)
        return 3


def _run(argv=None):
    parser = argparse.ArgumentParser(description="IPO lock-up and quiet-period dates (estimates).")
    parser.add_argument("--anchor", required=True, help="final prospectus / pricing date, YYYY-MM-DD")
    parser.add_argument("--days", type=int, help="lock-up length in days (default 180)")
    parser.add_argument("--months", type=int, help="lock-up length in calendar months (e.g. 6 for Hong Kong)")
    parser.add_argument("--quiet", default="10,25", help="quiet-period lengths in days, comma separated")
    parser.add_argument("--today", help="reference date, YYYY-MM-DD (default: system date)")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = parser.parse_args(argv)
    try:
        quiet = tuple(int(part) for part in args.quiet.split(",") if part.strip())
        result = key_dates(
            parse_date(args.anchor),
            lock_days=args.days,
            lock_months=args.months,
            quiet_days=quiet,
            today=parse_date(args.today) if args.today else date.today(),
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(_jsonable(result), indent=2) if args.json else render_text(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
